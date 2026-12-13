# EZ LocalSend integration acceptance tests

## CI / static

- [ ] Python syntax compile.
- [ ] Staging SHA-256, collision, allowlist and filename tests.
- [ ] Validate marketplace and plugin JSON.
- [ ] Validate MCP manifest declares stdio, local Python command and plugin-root script.
- [ ] GitHub Actions success.

## Windows / ChatGPT Desktop

- [ ] Installer confirms MCP SDK and Bridge imports.
- [ ] ChatGPT Desktop discovers and installs repo marketplace plugin.
- [ ] Plugin starts the local MCP process.
- [ ] MCP initialize/list_tools succeeds and exposes eight tools.
- [ ] bridge_status returns Bridge version, callback port, LocalSend TCP status and certificate fingerprint.
- [ ] discover_devices finds Android device; record alias, device ID, IP, protocol and verified state.
- [ ] File staging returns SHA-256 matching source.
- [ ] Preview displays exact target and files.
- [ ] ChatGPT approval and Windows native confirmation are both required.
- [ ] Android receives file; receiver-side SHA-256 matches source.
- [ ] Transfer history records outcome.

## Security / negative

- [ ] Outside-allowlist paths rejected.
- [ ] Symlink escaping allowed roots rejected.
- [ ] Duplicate names never overwrite.
- [ ] Modified file after preview rejected.
- [ ] Expired, reused or mismatched confirmation code rejected.
- [ ] HTTP-only or unverified HTTPS target rejected by default.
- [ ] No duplicate Bridge MCP process on callback port.

CI covers static/unit tests only. Device discovery, ChatGPT MCP handshake, native confirmation, LocalSend transmission and receiver-side hash check require Windows + Android hardware and remain pending until executed.
