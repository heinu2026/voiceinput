"""
系统托盘模块
"""

import os
import sys
import threading
from pathlib import Path

# 尝试导入 pystray
try:
    from pystray import MenuItem as Item
    from pystray import Icon as TrayIcon
    from PIL import Image, ImageDraw
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False
    print("⚠️ 未安装 pystray，请运行: pip install pystray Pillow")


class SystemTray:
    """系统托盘管理器"""
    
    def __init__(self, app):
        self.app = app
        self.icon = None
        self.is_recording = False
        
    def _create_icon_image(self):
        """创建托盘图标图像"""
        # 创建简单的麦克风图标
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), color=(0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # 画圆形背景
        draw.ellipse([8, 8, 56, 56], fill='#4A90D9', outline='#2E5C8A', width=2)
        
        # 画麦克风形状
        draw.rectangle([26, 16, 38, 36], fill='white')
        draw.arc([22, 20, 42, 40], start=0, end=180, fill='white', width=2)
        draw.line([32, 36, 32, 50], fill='white', width=2)
        draw.line([26, 50, 38, 50], fill='white', width=2)
        
        return image
        
    def _create_menu(self):
        """创建托盘菜单"""
        return (
            Item('🎙️ VoiceInput', self._show_window),
            Item('─' * 10, None),  # 分隔线
            Item('⚙️ 设置', self._show_settings),
            Item('🔄 启用/禁用', self._toggle_enabled),
            Item('─' * 10, None),
            Item('❌ 退出', self._exit),
        )
        
    def _show_window(self, icon=None, item=None):
        """显示主窗口"""
        if self.app.gui:
            self.app.gui.show()
            
    def _show_settings(self, icon=None, item=None):
        """显示设置"""
        self._show_window()
        if self.app.gui:
            self.app.gui.show_settings()
            
    def _toggle_enabled(self, icon=None, item=None):
        """切换启用/禁用"""
        enabled = self.app.toggle_enabled()
        self.update_menu()
        
    def _exit(self, icon=None, item=None):
        """退出程序"""
        self.app.exit()
        
    def start(self):
        """启动托盘图标"""
        if not PYSTRAY_AVAILABLE:
            print("⚠️ 无法创建系统托盘")
            return
            
        try:
            # 创建图标
            image = self._create_icon_image()
            
            # 创建托盘图标
            self.icon = TrayIcon(
                "VoiceInput",
                image,
                "VoiceInput - 语音输入",
                menu=self._create_menu()
            )
            
            # 在新线程中运行
            thread = threading.Thread(target=self._run, daemon=True)
            thread.start()
            
            print("✅ 系统托盘已创建")
            
        except Exception as e:
            print(f"❌ 托盘创建失败: {e}")
            
    def _run(self):
        """运行托盘图标"""
        if self.icon:
            self.icon.run()
            
    def stop(self):
        """停止托盘图标"""
        if self.icon:
            self.icon.stop()
            
    def update_menu(self):
        """更新菜单"""
        # 重新创建图标以更新菜单
        if self.icon:
            self.icon.menu = self._create_menu()
            
    def set_recording(self, is_recording):
        """设置录音状态"""
        self.is_recording = is_recording
        
        # 可以在这里更新托盘图标显示录音状态
        if self.icon:
            # 简单起见，修改提示文本
            status = "录音中..." if is_recording else "VoiceInput - 语音输入"
            # 注意: pystray 不支持动态更新 tooltip，需要重新创建
            # 这里只更新内存状态
            pass
            
    def notify(self, title, message):
        """显示通知 (可选)"""
        # Windows 可以使用 win10toast 或 plyer
        # macOS 可以使用 osascript
        # 这里留空，由GUI处理
        pass
