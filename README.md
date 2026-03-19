# VoiceInput - 本地化语音输入程序

语音转文字输入工具 - 按住Alt键语音输入，实时识别并自动打字

## 功能特性

- 🎙️ **语音输入**: 按住Alt键开始录音，松开结束
- 🔄 **实时识别**: 使用 Faster Whisper 本地语音识别
- ⌨️ **自动打字**: 识别结果自动输入到光标位置
- 🖥️ **系统托盘**: 最小化到托盘运行
- 🚀 **开机自启**: 可配置开机启动
- 🔒 **完全本地**: 所有处理在本地完成，保护隐私

## 环境要求

- Python 3.10+
- Windows/macOS/Linux

## 安装

```bash
# 1. 克隆或下载项目
cd voiceinput

# 2. 创建虚拟环境 (推荐)
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 下载语音模型 (首次运行自动下载)
# 默认使用 tiny 模型 (~75MB)
```

## 使用方法

```bash
# 运行程序
python main.py
```

### 操作说明

1. **双击运行**: 启动程序，最小化到系统托盘
2. **按住 Alt 键**: 开始语音录音
3. **松开 Alt 键**: 结束录音，识别并自动输入
4. **托盘右键菜单**: 
   - 设置 - 打开设置界面
   - 启动/关闭 - 启用/禁用热键
   - 退出 - 关闭程序

### 设置选项

- **热键设置**: 可自定义激活键 (默认Alt)
- **语音模型**: 选择识别模型 (tiny/base/small/medium/large)
- **开机自启**: 开机自动运行程序
- **语言**: 识别语言 (中文/英文/自动检测)

## 模型选择

| 模型 | 大小 | 准确度 | 速度 |
|------|------|--------|------|
| tiny | ~75MB | ⭐⭐⭐ | 最快 |
| base | ~140MB | ⭐⭐⭐⭐ | 快 |
| small | ~500MB | ⭐⭐⭐⭐ | 中 |
| medium | ~1.5GB | ⭐⭐⭐⭐⭐ | 较慢 |

推荐: **base** 或 **small** (平衡准确度和速度)

## 配置说明

配置文件位于: `~/.voiceinput/config.json`

```json
{
    "hotkey": "alt",
    "model_size": "base",
    "language": "auto",
    "auto_start": false,
    "volume_threshold": 500
}
```

## 常见问题

### Q: 识别结果不准确
A: 尝试更换更大的模型 (small/medium)，或确保麦克风正常

### Q: 热键不生效
A: 确保以管理员权限运行 (Windows)

### Q: 录音时间太短
A: 调整 `min_recording_duration` 参数

### Q: 想输入到特定应用
A: 确保目标应用获得焦点，程序会自动在光标处输入

## 技术栈

- **GUI**: tkinter (内置)
- **语音识别**: Faster Whisper
- **音频录制**: SoundDevice
- **键盘模拟**: pyautogui / keyboard
- **全局热键**: keyboard (跨平台)
- **系统托盘**: pystray + PIL

## 许可证

MIT License
