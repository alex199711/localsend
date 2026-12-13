# EZ LocalSend integration acceptance tests

## Static tests

- [ ] Python syntax compilation for `plugins/ez-local-send/plugin_server.py` and `plugins/ez-local-send/stage_utils.py`.
- [ ] `test_stage_utils.py`: staging, SHA-256, collision handling, allowlist rejection, Windows filename rejection.
- [ ] Plugin and marketplace JSON parse successfully.
- [ ] MCP server starts over stdio and advertises all eight tools.

## Windows integration tests

- [ ] ChatGPT Desktop starts the local MCP server using the configured Python interpreter.
- [ ] `bridge_status` returns the expected callback port and LocalSend TCP state.
- [ ] `discover_devices` finds the Android device and the Windows peer where applicable.
- [ ] An explicitly selected test file is copied to outbox and its SHA-256 matches the source.
- [ ] Duplicate file names do not overwrite an existing staged file.
- [ ] `preview_transfer` shows exact device identity, file list, total bytes and confirmation code.
- [ ] A modified file after preview is rejected and the preview code is invalidated.
- [ ] `send_files` displays the Windows native confirmation dialog; choosing No sends nothing.
- [ ] Choosing Yes sends the exact preview snapshot to Android.
- [ ] Receiver-side file presence and SHA-256 are checked manually.
- [ ] Transfer history records completed, cancelled and failed outcomes correctly.

## Negative / security tests

- [ ] Absolute paths outside allowed import roots are rejected by `stage_local_file`.
- [ ] Symlinks resolving outside allowed roots are rejected.
- [ ] Path traversal and Windows device names are rejected.
- [ ] Expired, reused or mismatched confirmation codes are rejected.
- [ ] HTTP-only devices remain blocked unless the user deliberately changes the existing Bridge security setting; the plugin itself never changes it.
- [ ] Two Bridge instances are not run concurrently on callback port 53318.

## Acceptance status

Code-level tests can be run in CI. Device discovery, native file picker, Windows confirmation, LocalSend transfer and final receiver-side hash checks require the user's actual Windows + Android environment and remain pending until executed there.
