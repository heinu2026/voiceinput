"""
键盘模拟输入模块
"""

import time
import pyperclip


class KeyboardSimulator:
    """键盘模拟器"""
    
    def __init__(self):
        self.pyautogui = None
        self._load_pyautogui()
        
    def _load_pyautogui(self):
        """加载 pyautogui"""
        try:
            import pyautogui
            self.pyautogui = pyautogui
            # 设置安全区域
            self.pyautogui.FAILSAFE = True
            self.pyautogui.PAUSE = 0.01
        except ImportError:
            print("❌ 未安装 pyautogui，请运行: pip install pyautogui")
            
    def type_text(self, text, interval=0.02):
        """
        输入文字
        
        Args:
            text: 要输入的文字
            interval: 每个字符间隔时间
        """
        if not self.pyautogui:
            print("⚠️ pyautogui 不可用")
            return False
            
        try:
            # 使用剪贴板方式输入 (支持更多字符)
            self._type_via_clipboard(text)
            return True
            
        except Exception as e:
            print(f"❌ 输入失败: {e}")
            # 降级为直接输入
            try:
                self.pyautogui.write(text, interval=interval)
                return True
            except:
                return False
                
    def _type_via_clipboard(self, text):
        """通过剪贴板方式输入 (支持中文等)"""
        try:
            # 保存原剪贴板内容
            original_clipboard = pyperclip.paste()
            
            # 设置新内容到剪贴板
            pyperclip.copy(text)
            
            # 模拟 Ctrl+V 粘贴
            time.sleep(0.05)
            self.pyautogui.hotkey("ctrl", "v")
            
            # 可选: 恢复原剪贴板内容
            # time.sleep(0.05)
            # pyperclip.copy(original_clipboard)
            
            return True
            
        except Exception as e:
            print(f"⚠️ 剪贴板输入失败: {e}")
            raise
            
    def type_chinese(self, text):
        """输入中文 (专门方法)"""
        return self.type_text(text)
        
    def press_key(self, key):
        """按下单个键"""
        if self.pyautogui:
            self.pyautogui.press(key)
            
    def press_keys(self, *keys):
        """按下组合键"""
        if self.pyautogui:
            self.pyautogui.hotkey(*keys)
