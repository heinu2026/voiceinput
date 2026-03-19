# VoiceInput - 本地化语音输入程序
# 主入口文件

import sys
import os
import threading
import json
from pathlib import Path

# 添加项目根目录到路径
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from gui import VoiceInputGUI
from stt_engine import STTEngine
from audio_recorder import AudioRecorder
from hotkey_manager import HotkeyManager
from tray import SystemTray
from config import Config


class VoiceInputApp:
    """语音输入主程序"""
    
    def __init__(self):
        self.config = Config()
        self.stt_engine = STTEngine(
            model_size=self.config.get("model_size", "base"),
            language=self.config.get("language", "auto")
        )
        self.audio_recorder = AudioRecorder()
        self.hotkey_manager = HotkeyManager()
        self.tray = None
        self.gui = None
        self.is_recording = False
        self.is_enabled = True
        
    def start(self):
        """启动程序"""
        print("🎙️ VoiceInput 启动中...")
        
        # 初始化GUI (隐藏窗口)
        self.gui = VoiceInputGUI(self)
        self.gui.hide()
        
        # 初始化系统托盘
        self.tray = SystemTray(self)
        self.tray.start()
        
        # 注册全局热键
        self._register_hotkeys()
        
        print("✅ VoiceInput 已启动，最小化到托盘")
        print("📝 按住 Alt 键开始语音输入")
        
        # 启动GUI主循环
        self.gui.run()
        
    def _register_hotkey(self):
        """注册热键"""
        hotkey = self.config.get("hotkey", "alt")
        
        def on_hotkey_pressed():
            if self.is_enabled:
                self.start_recording()
                
        def on_hotkey_released():
            if self.is_enabled:
                self.stop_recording()
        
        # 使用 keyboard 库监听 Alt 键
        import keyboard
        
        # 监听 Alt down
        keyboard.on_press_key("alt", lambda e: self.start_recording() if e.event_type == "down" else None)
        keyboard.on_release_key("alt", lambda e: self.stop_recording() if e.event_type == "release" else None)
        
    def _register_hotkeys(self):
        """注册全局热键"""
        import keyboard
        
        # Alt键按下开始录音
        def handle_key(event):
            if event.name == "alt" and event.event_type == "key_down":
                if not self.is_recording and self.is_enabled:
                    self.start_recording()
            elif event.name == "alt" and event.event_type == "key_up":
                if self.is_recording:
                    self.stop_recording()
        
        keyboard.hook(handle_key)
        
    def start_recording(self):
        """开始录音"""
        if self.is_recording:
            return
            
        print("🎙️ 开始录音...")
        self.is_recording = True
        self.audio_recorder.start()
        
        # 更新托盘状态
        if self.tray:
            self.tray.set_recording(True)
            
    def stop_recording(self):
        """停止录音并识别"""
        if not self.is_recording:
            return
            
        print("🛑 停止录音")
        self.is_recording = False
        
        # 获取录音数据
        audio_data = self.audio_recorder.stop()
        
        if audio_data is None or len(audio_data) == 0:
            print("⚠️ 无音频数据")
            if self.tray:
                self.tray.set_recording(False)
            return
            
        # 更新托盘状态
        if self.tray:
            self.tray.set_recording(False)
        
        # 识别语音
        print("🔄 识别中...")
        try:
            text = self.stt_engine.transcribe(audio_data)
            print(f"📝 识别结果: {text}")
            
            if text:
                # 自动输入到光标位置
                self._type_text(text)
            else:
                print("⚠️ 未识别到文字")
                
        except Exception as e:
            print(f"❌ 识别失败: {e}")
            
    def _type_text(self, text):
        """模拟键盘输入文字"""
        try:
            import pyautogui
            import time
            
            # 等待一小段时间确保目标应用获得焦点
            time.sleep(0.1)
            
            # 输入文字
            pyautogui.write(text, interval=0.02)
            print("✅ 文字已输入")
            
        except Exception as e:
            print(f"❌ 输入失败: {e}")
            
    def toggle_enabled(self):
        """切换启用/禁用状态"""
        self.is_enabled = not self.is_enabled
        status = "启用" if self.is_enabled else "禁用"
        print(f"🔔 热键已{status}")
        return self.is_enabled
        
    def set_auto_start(self, enabled):
        """设置开机自启"""
        self.config.set("auto_start", enabled)
        
        if sys.platform == "win32":
            import winreg
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            
            try:
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
                if enabled:
                    exe_path = sys.executable
                    winreg.SetValueEx(key, "VoiceInput", 0, winreg.REG_SZ, f'"{exe_path}" "{os.path.abspath(__file__)}"')
                    print("✅ 已开启开机自启")
                else:
                    try:
                        winreg.DeleteValue(key, "VoiceInput")
                        print("✅ 已关闭开机自启")
                    except:
                        pass
                winreg.CloseKey(key)
            except Exception as e:
                print(f"❌ 设置开机自启失败: {e}")
                
    def show_settings(self):
        """显示设置窗口"""
        if self.gui:
            self.gui.show()
            self.gui.show_settings()
            
    def exit(self):
        """退出程序"""
        print("👋 退出程序")
        if self.tray:
            self.tray.stop()
        sys.exit(0)


def main():
    """主函数"""
    app = VoiceInputApp()
    app.start()


if __name__ == "__main__":
    main()
