"""
GUI界面模块 (tkinter)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import threading


class VoiceInputGUI:
    """语音输入 GUI"""
    
    def __init__(self, app):
        self.app = app
        self.root = None
        self.settings_window = None
        self._init_window()
        
    def _init_window(self):
        """初始化窗口"""
        self.root = tk.Tk()
        self.root.title("VoiceInput")
        self.root.geometry("400x300")
        
        # 窗口置顶
        self.root.attributes("-topmost", True)
        
        # 隐藏窗口 (启动时最小化)
        self.root.withdraw()
        
        # 创建界面
        self._create_widgets()
        
        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.hide)
        
    def _create_widgets(self):
        """创建控件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(
            main_frame, 
            text="🎙️ VoiceInput",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=10)
        
        # 状态显示
        self.status_label = ttk.Label(
            main_frame,
            text="状态: 就绪",
            font=("Arial", 12)
        )
        self.status_label.pack(pady=10)
        
        # 说明
        info_text = """
使用说明:
1. 按住 Alt 键开始录音
2. 松开 Alt 键结束录音
3. 识别结果自动输入到光标位置
        """
        info_label = ttk.Label(
            main_frame,
            text=info_text,
            font=("Arial", 10),
            justify=tk.LEFT
        )
        info_label.pack(pady=10)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        # 设置按钮
        settings_btn = ttk.Button(
            button_frame,
            text="⚙️ 设置",
            command=self.show_settings
        )
        settings_btn.pack(side=tk.LEFT, padx=5)
        
        # 启用/禁用按钮
        self.toggle_btn = ttk.Button(
            button_frame,
            text="🔴 禁用",
            command=self.toggle_enabled
        )
        self.toggle_btn.pack(side=tk.LEFT, padx=5)
        
        # 退出按钮
        exit_btn = ttk.Button(
            button_frame,
            text="❌ 退出",
            command=self.app.exit
        )
        exit_btn.pack(side=tk.LEFT, padx=5)
        
    def show_settings(self):
        """显示设置窗口"""
        if self.settings_window and self.settings_window.winfo_exists():
            self.settings_window.focus()
            return
            
        self.settings_window = tk.Toplevel(self.root)
        self.settings_window.title("设置")
        self.settings_window.geometry("350x400")
        self.settings_window.transient(self.root)
        
        # 设置框架
        settings_frame = ttk.Frame(self.settings_window, padding="20")
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # 模型选择
        ttk.Label(settings_frame, text="语音模型:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.model_var = tk.StringVar(value=self.app.config.get("model_size", "base"))
        model_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.model_var,
            values=["tiny", "base", "small", "medium", "large"],
            state="readonly",
            width=15
        )
        model_combo.grid(row=0, column=1, pady=5)
        
        # 语言选择
        ttk.Label(settings_frame, text="识别语言:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.lang_var = tk.StringVar(value=self.app.config.get("language", "auto"))
        lang_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.lang_var,
            values=["auto", "zh", "en", "ja", "ko"],
            state="readonly",
            width=15
        )
        lang_combo.grid(row=1, column=1, pady=5)
        
        # 开机自启
        self.auto_start_var = tk.BooleanVar(value=self.app.config.get("auto_start", False))
        auto_start_check = ttk.Checkbutton(
            settings_frame,
            text="开机自启",
            variable=self.auto_start_var,
            command=self._toggle_auto_start
        )
        auto_start_check.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        # 模型大小说明
        model_info = """
模型说明:
- tiny: 75MB, 最快, 准确度一般
- base: 140MB, 较快, 准确度较好
- small: 500MB, 中等, 准确度好
- medium: 1.5GB, 较慢, 准确度很好
- large: 3GB, 最慢, 准确度最好
        """
        ttk.Label(settings_frame, text=model_info, justify=tk.LEFT, font=("Arial", 8)).grid(
            row=3, column=0, columnspan=2, sticky=tk.W, pady=10
        )
        
        # 保存按钮
        save_btn = ttk.Button(
            settings_frame,
            text="💾 保存并重启",
            command=self._save_settings
        )
        save_btn.grid(row=4, column=0, columnspan=2, pady=20)
        
    def _save_settings(self):
        """保存设置"""
        # 保存配置
        self.app.config.set("model_size", self.model_var.get())
        self.app.config.set("language", self.lang_var.get())
        
        messagebox.showinfo("提示", "设置已保存，请重启程序以应用新设置")
        self.settings_window.destroy()
        
    def _toggle_auto_start(self):
        """切换开机自启"""
        enabled = self.auto_start_var.get()
        self.app.set_auto_start(enabled)
        
    def toggle_enabled(self):
        """切换启用/禁用"""
        enabled = self.app.toggle_enabled()
        if enabled:
            self.toggle_btn.config(text="🔴 禁用")
            self.status_label.config(text="状态: 已启用")
        else:
            self.toggle_btn.config(text="🟢 启用")
            self.status_label.config(text="状态: 已禁用")
            
    def set_status(self, status):
        """设置状态显示"""
        if self.status_label:
            self.status_label.config(text=f"状态: {status}")
            
    def show(self):
        """显示窗口"""
        if self.root:
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
            
    def hide(self):
        """隐藏窗口"""
        if self.root:
            self.root.withdraw()
            
    def run(self):
        """运行主循环"""
        if self.root:
            self.root.mainloop()
