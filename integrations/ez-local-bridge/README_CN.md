# EZ LocalSend ChatGPT Desktop Integration

本目录提供本地 MCP 插件的说明、安装和验收材料。适配器源码位于 \`plugins/ez-local-send/\`，复用现有 Windows \`EZ_Local_Bridge_V1.0\` 安装，不修改 LocalSend 核心协议或接收端应用。

## 架构

\`\`\`text
ChatGPT Desktop local plugin
        │ MCP stdio
        ▼
plugin_server.py
        │ imports existing EZ Local Bridge package
        ▼
EZ Local Bridge (Windows)
        │ LocalSend HTTP API v2 / HTTPS / multicast
        ▼
LocalSend Android / Windows / other devices
\`\`\`

## 前置条件

- Windows 10/11。
- 已安装 \`C:\Tools\EZ_Local_Bridge_V1.0\`。
- 该安装中的 \`.venv\Scripts\python.exe\` 可导入 \`mcp\`、\`ez_local_bridge\` 和其依赖。
- Windows 和接收设备处于互通局域网。
- LocalSend 的 UDP 53317、TCP 53317，以及 Bridge callback TCP 53318 防火墙规则已按需配置。
- 使用支持本地 MCP 插件的 ChatGPT Desktop；本地 stdio 插件不能在 ChatGPT 网页或手机端运行。

## 工具

- \`bridge_status\`
- \`discover_devices\`
- \`list_staged_files\`
- \`stage_local_file\` — 仅从 Downloads、Desktop、Documents 或 \`EZLB_ALLOWED_SOURCE_DIRS\` 指定目录导入。
- \`pick_and_stage_files\` — 弹出 Windows 文件选择器，由用户亲自选择一个或多个文件。
- \`preview_transfer\`
- \`send_files\` — 校验预览 SHA-256，使用临时不可变快照发送，并保留 Windows 本机确认框。
- \`get_transfer_history\`

## 安装到 ChatGPT Desktop

1. 将本仓库克隆到本机并切换 \`ez-integration\` 分支。
2. 检查 \`C:\Tools\EZ_Local_Bridge_V1.0\.venv\Scripts\python.exe\` 存在。
3. 停止任何已单独运行的 EZ Local Bridge MCP 实例，避免 TCP 53318 被占用；ChatGPT 插件会自行启动 Bridge 进程。
4. 在仓库根目录运行 PowerShell：\`.\integrations\ez-local-bridge\install_local_plugin.ps1\`。
5. 重启 ChatGPT Desktop，打开 Plugins > Personal，安装 \`EZ LocalSend\` 插件。
6. 在新的本地桌面线程测试 \`bridge_status\`、\`discover_devices\`。
7. 首次发送使用无敏感内容的小文件，确认 Android/Windows 接收端实际出现文件。

如果 Bridge 不在默认路径，可在启动 MCP server 前设置 \`EZLB_ROOT\` 环境变量，指向实际安装根目录。若用户资料目录重定向，可设置 \`EZLB_ALLOWED_SOURCE_DIRS\`，多个目录以系统路径分隔符连接。

## 当前边界

- ChatGPT 网页和手机端无法直接运行本地 stdio MCP server；此集成面向 ChatGPT Desktop 本地执行。
- ChatGPT 对话附件不会自动变成 Windows 文件路径。若附件尚未保存在本机，先将其下载到 Windows，再通过 \`pick_and_stage_files\` 选择；后续再评估受支持的自动附件交接机制。
- LocalSend 上传 API 成功不等于接收端文件已最终落盘。本阶段会报告上传响应，最终接收仍需在手机/电脑端核对。
- 这是一项个人本地插件，不是 OpenAI 官方审核或发布的公共插件。

## 安全边界

- ChatGPT 侧先展示预览并取得明确批准。
- Windows 原生确认框作为第二道门禁。
- 默认只允许 HTTPS 且进行证书指纹校验；不自动启用明文 HTTP。
- 发送前核验预览文件 SHA-256，并从临时快照发送，防止预览后文件被替换。
- 文件选择器由用户操作；路径导入仅允许配置的导入目录。
- 不保存、不上传本机客户端私钥、SQLite 数据库、日志或用户文件。
