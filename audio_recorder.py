"""
音频录制模块
"""

import numpy as np
import sounddevice as sd
import threading
import time


class AudioRecorder:
    """音频录制器"""
    
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.audio_data = []
        self.is_recording = False
        self.stream = None
        self.lock = threading.Lock()
        
    def start(self):
        """开始录音"""
        if self.is_recording:
            return
            
        self.audio_data = []
        self.is_recording = True
        
        def callback(indata, frames, time_info, status):
            if status:
                print(f"⚠️ 录音状态: {status}")
            # 复制音频数据
            with self.lock:
                self.audio_data.append(indata.copy())
                
        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=np.int16,
                callback=callback,
                blocksize=1024
            )
            self.stream.start()
            print("🎙️ 录音已开始")
            
        except Exception as e:
            print(f"❌ 录音启动失败: {e}")
            self.is_recording = False
            
    def stop(self):
        """停止录音"""
        if not self.is_recording:
            return None
            
        self.is_recording = False
        
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
                self.stream = None
            except Exception as e:
                print(f"⚠️ 关闭录音流失败: {e}")
                
        # 合并音频数据
        with self.lock:
            if not self.audio_data:
                return None
                
            audio_array = np.concatenate(self.audio_data)
            
        print(f"📊 录音数据: {len(audio_array)} 采样点")
        return audio_array
        
    def get_volume(self):
        """获取当前音量"""
        with self.lock:
            if not self.audio_data:
                return 0
                
            latest = self.audio_data[-1]
            return np.abs(latest).mean()
            
    def is_active(self):
        """是否正在录音"""
        return self.is_recording
