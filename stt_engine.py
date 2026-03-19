"""
语音识别引擎模块 (使用 Faster Whisper)
"""

import numpy as np
from pathlib import Path


class STTEngine:
    """语音识别引擎"""
    
    def __init__(self, model_size="base", language="auto", device="auto"):
        """
        初始化语音识别引擎
        
        Args:
            model_size: 模型大小 (tiny/base/small/medium/large)
            language: 识别语言 (auto/ja/en/zh 等)
            device: 设备 (auto/cpu/cuda)
        """
        self.model_size = model_size
        self.language = language
        self.device = device
        self.model = None
        self._load_model()
        
    def _load_model(self):
        """加载模型"""
        try:
            from faster_whisper import WhisperModel
            
            print(f"🔄 加载语音模型: {self.model_size}...")
            
            # 自动选择设备
            if self.device == "auto":
                import torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
                
            # 选择计算类型
            compute_type = "float16" if self.device == "cuda" else "int8"
            
            # 加载模型
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=compute_type
            )
            
            print(f"✅ 模型加载完成 (设备: {self.device})")
            
        except ImportError:
            print("❌ 未安装 faster-whisper，请运行: pip install faster-whisper")
            raise
            
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            raise
            
    def transcribe(self, audio_data, beam_size=5, vad_filter=True):
        """
        识别语音
        
        Args:
            audio_data: 音频数据 (numpy array)
            beam_size: beam size
            vad_filter: 是否使用VAD过滤
            
        Returns:
            识别结果文本
        """
        if self.model is None:
            raise RuntimeError("模型未加载")
            
        try:
            # 转换为 float32
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32) / 32768.0
                
            # 识别
            segments, info = self.model.transcribe(
                audio_data,
                beam_size=beam_size,
                language=self.language if self.language != "auto" else None,
                vad_filter=vad_filter,
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            # 打印识别信息
            print(f"🔍 检测语言: {info.language} (概率: {info.language_probability:.2f})")
            
            # 合并所有片段
            text = " ".join([segment.text for segment in segments])
            
            # 清理文本
            text = text.strip()
            
            return text
            
        except Exception as e:
            print(f"❌ 识别失败: {e}")
            raise
            
    def change_model(self, model_size):
        """更换模型"""
        if model_size != self.model_size:
            self.model_size = model_size
            self._load_model()
            
    def get_available_models(self):
        """获取可用模型列表"""
        return ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"]
        
    def get_model_size_info(self):
        """获取模型大小信息"""
        return {
            "tiny": "~75MB",
            "base": "~140MB", 
            "small": "~500MB",
            "medium": "~1.5GB",
            "large": "~3GB",
            "large-v2": "~3GB",
            "large-v3": "~3GB"
        }
