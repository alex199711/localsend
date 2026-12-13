# EZ LocalSend ChatGPT Desktop Integration

本目录提供本地插件安装说明和验收材料。插件复用 Windows 上现有的 \`EZ_Local_Bridge_V1.0\`，不修改 LocalSend 核心协议、接收端应用、证书或设备数据库。

## 架构

\`\`\`text
ChatGPT Desktop / Codex local plugin
        │ MCP stdio
        ▼
EZ LocalSend plugin_server.py
        │ imports existing Bridge package
        ▼
EZ Local Bridge (Windows)
        │ LocalSend Protocol v2.2 / HTTPS / multicast
        ▼
LocalSend Android / Windows / other devices
\`\`\`

## 前置条件

- Windows 10/11。
- 已安装 \`C:\\Tools\\EZ_Local_Bridge_V1.0\`。
- 现有 Bridge 的 \`.venv\\Scripts\\python.exe\` 可导入 \`mcp\`、\`ez_local_bridge\` 和依赖。
- Windows 和接收设备处于互通局域网。
- LocalSend UDP 53317、TCP 53317，以及 Bridge callback TCP 53318 防火墙规则已按需配置。
- 使用支持本地 MCP / 插件的 ChatGPT Desktop。Web 和手机端不能直接启动本机 stdio MCP 进程。

## 安装

在仓库根目录运行 PowerShell：

\`\`\`powershell
.\\integrations\\ez-local-bridge\\install_local_plugin.ps1
\`\`\`

脚本先检查 Bridge 解释器、依赖和插件文件，不会修改 Bridge 安装、证书、数据库或 LocalSend。若检测到 Codex CLI，会注册本地 marketplace 并安装插件；否则会通过 \`codex://\` 深链接打开本地插件详情页，由用户在 ChatGPT Desktop 中确认安装。

也可以手动注册本地 marketplace：

\`\`\`powershell
codex plugin marketplace add C:\\Tools\\localsend-ez-integration
codex plugin add ez-local-send@alex-ez-maker
codex plugin list --json
\`\`\`

## MCP 工具

- \`bridge_status\`
- \`discover_devices\`
- \`list_staged_files\`
- \`stage_local_file\` — 仅允许 Downloads、Desktop、Documents 或 \`EZLB_ALLOWED_SOURCE_DIRS\` 中的路径。
- \`pick_and_stage_files\` — 打开 Windows 文件选择器，由用户亲自选择文件。
- \`preview_transfer\`
- \`send_files\` — 再次核验预览 SHA-256，使用临时快照发送，并保留 Windows 原生确认框。
- \`get_transfer_history\`

## 测试顺序

1. 重启 ChatGPT Desktop，启用 EZ LocalSend 插件。
2. 在新线程调用 \`bridge_status\`。
3. 调用 \`discover_devices\`，确认设备别名、ID、IP、协议及验证状态。
4. 使用无敏感内容的小文件，通过 \`pick_and_stage_files\` 导入。
5. 预览目标设备和文件清单。
6. 用户明确批准后再调用发送工具。
7. 在 Windows 原生确认框选择确认。
8. 在 Android/Windows 接收端核对文件存在及 SHA-256。

## 当前边界

- ChatGPT Desktop 本地插件适用于本机 stdio MCP；它不会自动把 ChatGPT 会话附件转换成 Windows 文件路径。附件仍需先保存到电脑，再用文件选择器导入。
- LocalSend 上传 API 成功不等于接收端最终落盘。接收端核对仍是必要验收步骤。
- 插件通过 \`run_plugin_server.bat\` 调用既有 Bridge Python 虚拟环境。默认 Bridge 路径是 \`C:\\Tools\\EZ_Local_Bridge_V1.0\`；如安装在其他位置，修改插件 MCP 配置中的 \`EZLB_ROOT\`。
- 不要同时运行另一个 EZ Local Bridge MCP 实例，否则可能占用 TCP 53318 回调端口。LocalSend 自身使用 TCP/UDP 53317。
- 默认仅允许 HTTPS 且校验设备证书指纹；不自动开启明文 HTTP。
- 本插件是个人本地集成，不代表 OpenAI 官方审核或发布。

## 安全边界

- ChatGPT 侧先预览，取得明确批准。
- Windows 原生确认框作为第二道门禁。
- 导入路径限制、文件大小限制、文件名检查和 SHA-256 校验。
- 预览后文件发生变化则拒绝发送。
- 不保存或上传本机客户端私钥、SQLite 数据库、日志或用户文件。
