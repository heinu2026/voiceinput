"""
全局热键管理模块
"""

import threading
import time


class HotkeyManager:
    """全局热键管理器"""
    
    def __init__(self):
        self.hotkeys = {}
        self.is_listening = False
        self.keyboard = None
        self._load_keyboard()
        
    def _load_keyboard(self):
        """加载 keyboard 库"""
        try:
            import keyboard
            self.keyboard = keyboard
        except ImportError:
            print("❌ 未安装 keyboard，请运行: pip install keyboard")
            
    def register(self, key, callback, event_type="press"):
        """
        注册热键
        
        Args:
            key: 热键 (如 "alt", "ctrl+a")
            callback: 回调函数
            event_type: 事件类型 (press/down/up)
        """
        if not self.keyboard:
            return False
            
        try:
            if event_type == "press":
                self.keyboard.add_hotkey(key, callback)
            elif event_type == "down":
                self.keyboard.on_press_key(key, lambda e: callback() if e.event_type == "down" else None)
            elif event_type == "up":
                self.keyboard.on_release_key(key, lambda e: callback() if e.event_type == "up" else None)
                
            self.hotkeys[key] = callback
            print(f"✅ 热键已注册: {key}")
            return True
            
        except Exception as e:
            print(f"❌ 热键注册失败: {e}")
            return False
            
    def unregister(self, key):
        """注销热键"""
        if not self.keyboard:
            return
            
        try:
            self.keyboard.remove_hotkey(key)
            self.hotkeys.pop(key, None)
            print(f"✅ 热键已注销: {key}")
        except Exception as e:
            print(f"⚠️ 热键注销失败: {e}")
            
    def unregister_all(self):
        """注销所有热键"""
        for key in list(self.hotkeys.keys()):
            self.unregister(key)
            
    def is_available(self):
        """检查 keyboard 库是否可用"""
        return self.keyboard is not None
