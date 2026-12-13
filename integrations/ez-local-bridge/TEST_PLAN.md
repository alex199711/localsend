# EZ LocalSend integration acceptance tests

## Static / CI tests

- [ ] Python syntax compilation for \`plugin_server.py\` and \`stage_utils.py\`.
- [ ] Staging unit tests: SHA-256, collision handling, allowed-root enforcement and Windows filename validation.
- [ ] Validate root Agent Plugins \`plugin.json\` and \`mcp.json\`.
- [ ] Validate native Codex \`.codex-plugin/plugin.json\` and \`.mcp.json\`.
- [ ] Validate marketplace JSON.
- [ ] Validate Windows launcher exists and references the Bridge virtual environment.
- [ ] GitHub Actions completes successfully.

## Windows + ChatGPT Desktop tests

- [ ] Installer preflight imports the existing Bridge package and dependencies.
- [ ] Local marketplace registration and plugin installation succeed.
- [ ] ChatGPT Desktop launches the plugin MCP process through \`run_plugin_server.bat\`.
- [ ] MCP handshake exposes all eight tools.
- [ ] \`bridge_status\` reports callback port 53318 and LocalSend TCP state.
- [ ] \`discover_devices\` finds the Android device and Windows peer where applicable.
- [ ] File picker opens and stages a selected file into the Bridge outbox.
- [ ] Staged SHA-256 matches the source file.
- [ ] Duplicate filenames do not overwrite existing files.
- [ ] \`preview_transfer\` displays exact device identity, file list, sizes and confirmation code.
- [ ] A file modified after preview is rejected.
- [ ] \`send_files\` displays the Windows native confirmation dialog.
- [ ] Choosing No sends nothing.
- [ ] Choosing Yes sends the exact preview snapshot.
- [ ] Receiver-side file presence and SHA-256 are checked.
- [ ] Transfer history records completed, cancelled and failed outcomes correctly.

## Negative / security tests

- [ ] Absolute paths outside allowed import roots are rejected by \`stage_local_file\`.
- [ ] Symlinks resolving outside allowed roots are rejected.
- [ ] Path traversal and Windows device names are rejected.
- [ ] Expired, reused or mismatched confirmation codes are rejected.
- [ ] HTTP-only devices remain blocked unless the user deliberately changes the existing Bridge security setting.
- [ ] Two Bridge instances are not run concurrently on callback port 53318.

## Acceptance status

GitHub CI covers static checks and staging unit tests. The actual Windows plugin launch, device discovery, native confirmation, LocalSend transfer and receiver-side hash checks require the user's Windows + Android environment and remain pending until executed there.
