# UniVPN-Connect

一个用于在 Windows 上自动点击 UniVPN 客户端“连接”按钮的轻量脚本。此项目会在运行时记录日志到 `logs/univpn.log`，并可通过 PyInstaller 打包成单个可执行文件。

**主要文件**
- `univpn-connect.py`: 项目主脚本，查找 UniVPN 窗口并触发“连接”按钮。
- `logger_config.py`: 日志配置（控制台 + 滚动文件），默认文件 `logs/univpn-connect.log`。

**用法**

直接运行：

```powershell
uv run .\univpn-connect.py
```

运行后，脚本会尝试查找标题包含 "UniVPN" 的窗口，恢复并置顶该窗口，然后查找文本为 “连接” 的按钮并点击。日志会同时输出到控制台并写入 `logs/univpn.log`。

注意：将窗口置顶与模拟点击可能需要合适的权限，某些系统策略或目标程序的窗口样式会阻止脚本操作。

**使用 PyInstaller 打包为 exe**

```bash
pyinstaller --onefile --name UniVPN-Connect univpn-connect.py
```

生成的可执行文件位于 `dist\UniVPN-Connect.exe`。
