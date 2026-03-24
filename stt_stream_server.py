#!/usr/bin/env python3
"""
faster-whisper 流式语音识别服务器

WebSocket 模式:
- 客户端持续发送 16kHz 16bit mono PCM 音频 chunks
- 服务器用 Silero VAD 检测语音段
- 每个语音段结束后用 faster-whisper 转写
- 返回 partial（中间结果）和 final（最终结果）

启动:
    pip install faster-whisper silero-vad websocket-client aiofiles
    python stt_stream_server.py

WebSocket URL: ws://localhost:12017/stream
"""

import asyncio
import base64
import json
import struct
import threading
import numpy as np
import logging
from collections import deque

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("stt_stream")

# ============ 配置 ============
HOST = "0.0.0.0"
PORT = 12017

# faster-whisper 模型（首次运行自动下载）
WHISPER_MODEL = "base"  # tiny/base/small/medium/large
WHISPER_LANGUAGE = "zh"  # 中文

# Silero VAD 配置
VAD_SAMPLE_RATE = 16000
VAD_THRESHOLD = 0.5      # 语音检测阈值
VAD_MIN_SPEECH_DURATION_MS = 250    # 最小语音长度
VAD_MIN_SILENCE_DURATION_MS = 500    # 触发转写的静音长度

# 音频 buffer 配置
CHUNK_SIZE = 512  # 每个 chunk 约 32ms (512/16000)
# ============ 配置 ============

# 全局变量
_model = None
_vad_model = None
_vad_session = None


def load_models():
    """加载模型（可选择 GPU 或 CPU）"""
    global _model, _vad_model

    try:
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
    except ImportError:
        device = "cpu"
        compute_type = "int8"

    logger.info(f"🔄 加载 faster-whisper ({WHISPER_MODEL}) on {device}...")

    from faster_whisper import WhisperModel
    _model = WhisperModel(
        WHISPER_MODEL,
        device=device,
        compute_type=compute_type,
    )
    logger.info(f"✅ faster-whisper 加载完成")

    logger.info(f"🔄 加载 Silero VAD...")
    from silero_vad import load_silero_vad, get_speech_timestamps
    _vad_model = load_silero_vad()
    if device == "cuda":
        _vad_model = _vad_model.cuda()
    logger.info(f"✅ Silero VAD 加载完成")


def vad_probability(audio_chunk: np.ndarray, sample_rate: int = 16000) -> float:
    """给定一个短音频 chunk，返回 Silero VAD 语音概率"""
    if _vad_model is None:
        return 0.5

    # Silero VAD 需要 float32，范围 [-1, 1]
    audio_float = audio_chunk.astype(np.float32) / 32768.0

    try:
        with torch.no_grad():
            audio_tensor = torch.from_numpy(audio_float).float()
            # VAD model expects exactly 512 samples at 16kHz (32ms)
            if len(audio_tensor) > 512:
                # Take the last 512 samples
                audio_tensor = audio_tensor[-512:]
            elif len(audio_tensor) < 512:
                # Pad to 512 if shorter
                audio_tensor = torch.nn.functional.pad(audio_tensor, (512 - len(audio_tensor), 0))
            audio_tensor = audio_tensor.unsqueeze(0)
            # VAD model expects [batch, samples]
            speech_prob = _vad_model(audio_tensor, VAD_SAMPLE_RATE).item()
            return speech_prob
    except Exception as e:
        logger.debug(f"VAD 推理失败: {e}")
        return 0.5


def transcribe_audio(audio_np: np.ndarray) -> str:
    """用 faster-whisper 转写完整音频"""
    if _model is None:
        return ""
    if len(audio_np) < 1600:  # 少于 100ms 不转写
        return ""

    try:
        # 转写
        segments, info = _model.transcribe(
            audio_np,
            language=WHISPER_LANGUAGE,
            vad_filter=False,  # 我们自己用 Silero VAD
            beam_size=5,
        )

        text = " ".join([s.text for s in segments]).strip()
        logger.info(f"🎤 转写结果: {text}")
        return text

    except Exception as e:
        logger.error(f"❌ 转写失败: {e}")
        return ""


async def handle_websocket(websocket, path=None):
    """处理 WebSocket 连接"""
    client_id = id(websocket)
    logger.info(f"🔌 客户端 {client_id} 连接 (path={path})")

    # 音频 buffer（收集的 PCM 数据）
    audio_buffer = bytearray()
    # 是否正在说话
    is_speaking = False
    # 语音开始的 buffer 位置
    speech_start_pos = 0
    # 连续静音帧计数
    silent_frames = 0
    # 强制结束标志（客户端发送 "stop"）
    stop_event = asyncio.Event()

    # 收集所有已发送的 PCM，用于最终转写
    all_audio = bytearray()
    last_partial_text = ""

    try:
        async for message in websocket:
            if isinstance(message, str):
                # 文本消息：控制命令
                data = json.loads(message)
                cmd = data.get("type", "")

                if cmd == "stop":
                    logger.info(f"🛑 客户端 {client_id} 请求停止")
                    stop_event.set()
                    # 强制触发当前语音段的转写
                    if len(audio_buffer) > 0:
                        audio_np = np.frombuffer(audio_buffer, dtype=np.int16)
                        text = transcribe_audio(audio_np)
                        if text:
                            await websocket.send(json.dumps({
                                "type": "final",
                                "text": text,
                            }))
                    await websocket.send(json.dumps({"type": "done"}))
                    break

                elif cmd == "ping":
                    await websocket.send(json.dumps({"type": "pong"}))

            elif isinstance(message, bytes):
                # 二进制消息：PCM 音频数据
                all_audio.extend(message)
                audio_buffer.extend(message)

                # 当前 chunk 的 PCM 样本数
                chunk_samples = len(message) // 2  # 16bit = 2 bytes per sample

                # ===== VAD 检测 =====
                # 将最新 chunk 转为 numpy
                latest_chunk = bytearray(message)
                audio_np_latest = np.frombuffer(latest_chunk, dtype=np.int16)

                # 获取 VAD 概率
                speech_prob = vad_probability(audio_np_latest)
                logger.debug(f"  VAD 概率: {speech_prob:.3f} | buffer: {len(audio_buffer)//2} 样本 | is_speaking={is_speaking}")

                if speech_prob > VAD_THRESHOLD:
                    # 语音检测到
                    if not is_speaking:
                        # 语音开始
                        is_speaking = True
                        speech_start_pos = len(all_audio) - len(message)
                        logger.info(f"🗣️  语音开始 (pos={speech_start_pos})")
                    silent_frames = 0

                    # 发送 partial 结果（如果音频足够长）
                    if is_speaking and len(audio_buffer) > VAD_SAMPLE_RATE // 2:
                        # 已经收集了至少 0.5 秒，转写一下看看
                        current_audio = np.frombuffer(audio_buffer, dtype=np.int16)
                        partial_text = transcribe_audio(current_audio)
                        if partial_text and partial_text != last_partial_text:
                            last_partial_text = partial_text
                            await websocket.send(json.dumps({
                                "type": "partial",
                                "text": partial_text,
                            }))

                else:
                    # 静音
                    if is_speaking:
                        silent_frames += 1
                        # 静音超过阈值 → 语音段结束
                        silence_duration_ms = (silent_frames * chunk_samples * 1000) // VAD_SAMPLE_RATE
                        if silence_duration_ms >= VAD_MIN_SILENCE_DURATION_MS:
                            logger.info(f"🔇  语音段结束 (静音 {silence_duration_ms}ms)")

                            # 转写完整语音段
                            speech_audio = np.frombuffer(audio_buffer, dtype=np.int16)
                            text = transcribe_audio(speech_audio)

                            if text:
                                await websocket.send(json.dumps({
                                    "type": "final",
                                    "text": text,
                                }))

                            # 重置
                            audio_buffer.clear()
                            is_speaking = False
                            silent_frames = 0
                            last_partial_text = ""

    except Exception as e:
        logger.error(f"❌ WebSocket 错误: {e}")
    finally:
        logger.info(f"👋 客户端 {client_id} 断开")
        # 如果还有未转写的音频
        if len(audio_buffer) > VAD_SAMPLE_RATE // 10:  # 至少 100ms
            try:
                audio_np = np.frombuffer(audio_buffer, dtype=np.int16)
                text = transcribe_audio(audio_np)
                if text:
                    await websocket.send(json.dumps({
                        "type": "final",
                        "text": text,
                    }))
            except Exception as e:
                logger.error(f"  结束时转写失败: {e}")


async def main():
    """启动 WebSocket 服务器"""
    # 先加载模型（同步）
    import asyncio
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, load_models)

    async with websockets.serve(handle_websocket, HOST, PORT):
        logger.info(f"🚀 流式 STT 服务器启动 ws://{HOST}:{PORT}")
        logger.info(f"   模型: {WHISPER_MODEL} | 语言: {WHISPER_LANGUAGE}")
        logger.info(f"   VAD 阈值: {VAD_THRESHOLD} | 静音触发: {VAD_MIN_SILENCE_DURATION_MS}ms")
        await asyncio.Future()  # 永久运行


if __name__ == "__main__":
    try:
        import websockets
    except ImportError:
        print("❌ 需要安装 websockets:")
        print("   pip install websockets aiofiles")
        exit(1)

    try:
        import silero_vad
    except ImportError:
        print("❌ 需要安装 silero-vad:")
        print("   pip install silero-vad")
        exit(1)

    try:
        import faster_whisper
    except ImportError:
        print("❌ 需要安装 faster-whisper:")
        print("   pip install faster-whisper")
        exit(1)

    asyncio.run(main())
