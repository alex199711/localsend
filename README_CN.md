# EZ LocalSend integration — development branch

本分支把现有 EZ Local Bridge 接入 ChatGPT Desktop 的本地 MCP 插件，不修改 LocalSend 上游核心协议实现。

- `integrations/ez-local-bridge/`：安装说明、测试计划和安装脚本。
- `plugins/ez-local-send/`：ChatGPT Desktop 插件清单、本地 MCP 适配器与传输工作流。
- `.agents/plugins/marketplace.json`：仓库级本地插件 marketplace。

先阅读 `integrations/ez-local-bridge/README_CN.md`。真实设备端到端验收仍需在 Windows + Android 环境执行。
