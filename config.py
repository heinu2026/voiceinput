"""
配置管理模块
"""

import os
import json
from pathlib import Path


class Config:
    """配置管理类"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".voiceinput"
        self.config_file = self.config_dir / "config.json"
        self._config = {}
        self._load()
        
    def _load(self):
        """加载配置"""
        # 创建配置目录
        self.config_dir.mkdir(exist_ok=True)
        
        # 加载配置文件
        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    self._config = json.load(f)
            except Exception as e:
                print(f"⚠️ 配置加载失败: {e}")
                self._config = self._default_config()
        else:
            self._config = self._default_config()
            self._save()
            
    def _default_config(self):
        """默认配置"""
        return {
            "hotkey": "alt",
            "model_size": "base",
            "language": "auto",
            "auto_start": False,
            "volume_threshold": 500,
            "min_recording_duration": 0.5,
            "max_recording_duration": 30,
        }
        
    def _save(self):
        """保存配置"""
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ 配置保存失败: {e}")
            
    def get(self, key, default=None):
        """获取配置"""
        return self._config.get(key, default)
        
    def set(self, key, value):
        """设置配置"""
        self._config[key] = value
        self._save()
        
    def get_all(self):
        """获取所有配置"""
        return self._config.copy()
        
    def reset(self):
        """重置为默认配置"""
        self._config = self._default_config()
        self._save()
