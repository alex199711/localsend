# EZ LocalSend ChatGPT Desktop Integration

本目录提供本地插件安装说明和验收材料。插件复用 Windows 上现有的 \`EZ_Local_Bridge_V1.0\`，不修改 LocalSend 核心协议、接收端应用、证书或设备数据库。

## 架构

\`\`\`text
ChatGPT Desktop local plugin
        │ MCP stdio
        ▼
plugin_server.py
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
- 现有 Bridge 的 \`.venv\\Scripts\\python.exe\` 可导入 \`mcp\`、\`MCPServer\` 和 \`ez_local_bridge\`。
- Windows 和接收设备处于互通局域网。
- LocalSend UDP 53317、TCP 53317，以及 Bridge callback TCP 53318 防火墙规则已按需配置。
- 使用支持本地 MCP 插件的 ChatGPT Desktop；插件中的 stdio 服务在本机启动，不适用于网页或移动端。

## 安装

在仓库根目录运行：

\`\`\`powershell
git pull --ff-only origin ez-integration
.\\integrations\\ez-local-bridge\\install_local_plugin.ps1
\`\`\`

安装脚本仅执行依赖导入检查、Python 语法检查和本地 marketplace 注册，不修改 Bridge、证书、数据库、防火墙或 LocalSend 安装，也不发送文件。

重启 ChatGPT Desktop，打开 Plugins > Personal / 本地 marketplace，找到并安装 EZ LocalSend。官方说明：本地 marketplace 由仓库内 \`.agents/plugins/marketplace.json\` 管理，安装后插件会复制到本地缓存；更新仓库文件后需要刷新/重启以重新加载。

## MCP 工具

- \`bridge_status\`
- \`discover_devices\`
- \`list_staged_files\`
- \`stage_local_file\` — 仅允许 Downloads、Desktop、Documents 或 \`EZLB_ALLOWED_SOURCE_DIRS\` 中的路径。
- \`pick_and_stage_files\` — 打开 Windows 文件选择器，由用户亲自选择文件。
- \`preview_transfer\`
- \`send_files\` — 再次核验预览 SHA-256，使用临时快照发送，并保留 Windows 原生确认框。
- \`get_transfer_history\`

## 实机验收顺序

1. 在 ChatGPT Desktop 的本地线程中启动 EZ LocalSend 插件。
2. 调用 \`bridge_status\`，验证 MCP 握手和 Bridge 状态。
3. 调用 \`discover_devices\`，检查 Android 设备 alias、device_id、IP、protocol、verified。
4. 只有目标设备 \`protocol=https\` 且 \`verified=true\` 时才进入发送测试；HTTP 或未验证设备保持拒绝。
5. 在 Windows Downloads 创建无敏感内容的测试文件。
6. 调用 \`stage_local_file\`，确认文件名、大小、SHA-256。
7. 调用 \`preview_transfer\`，确认目标设备和文件清单。
8. 用户在对话中明确批准后调用 \`send_files\`。
9. 用户在 Windows 原生确认框再次确认。
10. 在 Android 接收端确认文件已出现，并比较 SHA-256。

## 注意事项

- LocalBridge 在 MCP 进程首次调用工具时启动本地注册回调 HTTP listener。不要同时运行另一份 EZ Local Bridge MCP server，否则可能出现重复设备广播或回调端口冲突。
- LocalSend TCP/UDP 使用 53317；Bridge callback 默认 53318。Bridge 若因端口占用自动改用其他端口，需按 \`bridge_status\` 输出诊断，不要盲目开放额外端口。
- ChatGPT 对话附件不会自动变成 Windows 路径。先下载到本机，再用文件选择器或允许目录导入。
- LocalSend 上传 API 成功不等于接收端最终落盘。最终验收必须检查 Android 接收端。
- 默认拒绝明文 HTTP；不自动修改 \`allow_insecure_http\`。
