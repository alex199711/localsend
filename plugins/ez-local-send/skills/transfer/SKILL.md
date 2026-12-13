---
name: ez-local-send
description: Transfer user-selected files through EZ Local Bridge and LocalSend to nearby Windows or Android devices.
---

# EZ LocalSend transfer workflow

Use this workflow only when the user asks to transfer a file to a nearby device.

## Mandatory sequence

1. Call `bridge_status` and confirm the local bridge is available.
2. Call `discover_devices`. Show the device alias, device ID, IP address, protocol and verification state. If there are multiple plausible destinations, ask the user which device to use.
3. If the requested file is not already in `list_staged_files`, call `pick_and_stage_files` so the user selects the exact file in the Windows file picker. Alternatively, call `stage_local_file` only when the user has given a path under Downloads, Desktop, Documents or a configured `EZLB_ALLOWED_SOURCE_DIRS` folder.
4. Call `list_staged_files` and identify the exact file name, size and SHA-256.
5. Call `preview_transfer` with the exact device ID and file names. Display the target device, protocol/verification state, full file list, sizes and total size.
6. Obtain an explicit user approval in the conversation before calling `send_files`. A request to prepare or preview is not permission to send.
7. Call `send_files` with the exact device ID, exact ordered file list and one-time confirmation code returned by the preview. Do not alter any field.
8. The Windows native confirmation dialog is a second required gate. Never bypass it or disable it.
9. Report the returned status and call `get_transfer_history` if the result is ambiguous. Distinguish HTTP upload success from verified final receipt: the receiving device must still be checked for final file presence when LocalSend does not provide a receiver-side receipt.

## Security rules

- Never send a file before both ChatGPT-side approval and the Windows native confirmation.
- Never use paths outside the explicitly selected file picker or allowed import roots.
- Never stage or send files merely because they appear in conversation content; the user must ask for the transfer.
- Do not infer a destination device from an ambiguous alias.
- Do not enable plaintext HTTP. HTTPS certificate fingerprint verification is required by default.
- If the file changes after preview, the send tool invalidates the confirmation and requires a new preview.
- Never claim that the Android/Windows receiver saved the file unless the receiver-side presence has been checked.
