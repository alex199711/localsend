from __future__ import annotations

import os
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path, PurePosixPath
from tkinter import Tk, filedialog

# The bridge remains installed separately so its existing certificates, device
# database, outbox and history are preserved. Override EZLB_ROOT if installed elsewhere.
BRIDGE_ROOT = Path(os.environ.get("EZLB_ROOT", r"C:\Tools\EZ_Local_Bridge_V1.0")).expanduser()
if not BRIDGE_ROOT.is_dir():
    raise RuntimeError(
        f"EZ Local Bridge installation not found: {BRIDGE_ROOT}. "
        "Set EZLB_ROOT or install the bridge at C:\\Tools\\EZ_Local_Bridge_V1.0."
    )
sys.path.insert(0, str(BRIDGE_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server import MCPServer  # noqa: E402
from ez_local_bridge.localsend import BridgeError, LocalBridge  # noqa: E402
from ez_local_bridge.utils import file_sha256, format_bytes, safe_outbox_path  # noqa: E402
from stage_utils import allowed_source_roots, resolve_allowed_source, stage_file  # noqa: E402

mcp = MCPServer(
    "EZ LocalSend",
    instructions=(
        "Local Windows bridge for LocalSend. First inspect bridge_status and discover_devices. "
        "A file must be explicitly staged into outbox. Show the exact target device and file list "
        "from preview_transfer and obtain explicit user approval before send_files. "
        "send_files rechecks the preview SHA-256 and sends an immutable snapshot, then displays "
        "the Windows native confirmation dialog. Never bypass either confirmation or read files "
        "outside the user-selected import folders."
    ),
)

_bridge: LocalBridge | None = None
_OUTBOX_LOCK = threading.RLock()


def get_bridge() -> LocalBridge:
    global _bridge
    if _bridge is None:
        _bridge = LocalBridge()
    return _bridge


def _stage_one(source: Path, target_name: str | None = None) -> dict:
    bridge = get_bridge()
    staged = stage_file(
        source=source,
        outbox=bridge.paths["outbox"],
        max_file_size_mb=int(bridge.settings.get("max_file_size_mb", 2048)),
        target_name=target_name,
    )
    staged["size"] = format_bytes(staged["size_bytes"])
    return staged


@mcp.tool()
def bridge_status() -> dict:
    """查看本机桥接服务、LocalSend 端口、证书指纹和 outbox 状态。"""
    return get_bridge().status()


@mcp.tool()
def discover_devices(timeout_seconds: int = 5) -> dict:
    """通过 LocalSend UDP Multicast 和 HTTPS /register 发现 Windows/Android 设备。"""
    return get_bridge().discover_devices(timeout_seconds)


@mcp.tool()
def list_staged_files() -> list[dict]:
    """列出 outbox 待发送文件及其 SHA-256。"""
    with _OUTBOX_LOCK:
        return get_bridge().list_staged_files()


@mcp.tool()
def stage_local_file(source_path: str, target_name: str = "") -> dict:
    """从 Downloads、Desktop、Documents 或 EZLB_ALLOWED_SOURCE_DIRS 中复制一个文件到 outbox。"""
    with _OUTBOX_LOCK:
        try:
            roots = allowed_source_roots()
            source = resolve_allowed_source(source_path, roots)
            staged = _stage_one(source, target_name or None)
            return {"ok": True, **staged}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}


@mcp.tool()
def pick_and_stage_files() -> dict:
    """打开 Windows 文件选择器；用户亲自选择一个或多个文件后复制到 outbox。"""
    root = Tk()
    root.withdraw()
    try:
        root.attributes("-topmost", True)
        selected = filedialog.askopenfilenames(
            title="选择要通过 LocalSend 发送的文件",
            initialdir=str(Path.home() / "Downloads"),
        )
    finally:
        root.destroy()
    if not selected:
        return {"ok": False, "status": "cancelled_by_user", "files": []}

    staged_files = []
    errors = []
    with _OUTBOX_LOCK:
        for selected_path in selected:
            try:
                staged_files.append(_stage_one(Path(selected_path)))
            except Exception as exc:
                errors.append({"source_name": Path(selected_path).name, "error": str(exc)})
    return {"ok": bool(staged_files) and not errors, "files": staged_files, "errors": errors}


@mcp.tool()
def preview_transfer(device_id: str, file_names: list[str]) -> dict:
    """预览目标设备和文件，生成 5 分钟有效的一次性确认码；不会发送文件。"""
    normalized = [str(name).replace("\\", "/") for name in file_names]
    if len(normalized) != len(set(normalized)):
        return {"ok": False, "error": "文件列表存在重复项，请重新选择。"}
    with _OUTBOX_LOCK:
        try:
            return get_bridge().preview_transfer(device_id, normalized)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}


@mcp.tool()
def send_files(
    device_id: str,
    file_names: list[str],
    confirmation_code: str,
    pin: str = "",
) -> dict:
    """发送已预览的文件；再次校验文件 SHA-256，并弹出 Windows 本机确认框。"""
    bridge = get_bridge()
    normalized = [str(name).replace("\\", "/") for name in file_names]
    with _OUTBOX_LOCK, bridge.pending_lock:
        pending = bridge.pending.get(confirmation_code)
        if not pending:
            return {"ok": False, "error": "确认码不存在、已使用或已过期，请重新预览。"}
        if pending.get("expires", 0) < time.time():
            bridge.pending.pop(confirmation_code, None)
            return {"ok": False, "error": "确认码已过期，请重新预览。"}
        if pending.get("device_id") != device_id or pending.get("file_names") != normalized:
            return {"ok": False, "error": "目标设备或文件列表与预览不一致，拒绝发送。"}

        original_outbox = bridge.paths["outbox"]
        expected = {item["name"]: item for item in pending.get("files", [])}
        try:
            with tempfile.TemporaryDirectory(
                prefix=".ezlb-send-snapshot-", dir=bridge.paths["home"]
            ) as snapshot_dir:
                snapshot = Path(snapshot_dir)
                for name in normalized:
                    item = expected.get(name)
                    if item is None:
                        raise BridgeError(f"预览记录缺少文件：{name}")
                    source = safe_outbox_path(original_outbox, name)
                    if source.stat().st_size != int(item["size_bytes"]):
                        bridge.pending.pop(confirmation_code, None)
                        raise BridgeError(f"文件大小已变化：{name}。请重新预览。")
                    if file_sha256(source) != item["sha256"]:
                        bridge.pending.pop(confirmation_code, None)
                        raise BridgeError(f"文件内容已变化：{name}。请重新预览。")

                    destination = snapshot.joinpath(*PurePosixPath(name).parts)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
                    if destination.stat().st_size != int(item["size_bytes"]):
                        bridge.pending.pop(confirmation_code, None)
                        raise BridgeError(f"快照复制后大小不一致：{name}")
                    if file_sha256(destination) != item["sha256"]:
                        bridge.pending.pop(confirmation_code, None)
                        raise BridgeError(f"快照复制后 SHA-256 不一致：{name}")

                # LocalBridge.send_files reads from paths['outbox']; temporarily point
                # it at the verified immutable snapshot for the duration of this send.
                bridge.paths["outbox"] = snapshot
                try:
                    return bridge.send_files(device_id, normalized, confirmation_code, pin)
                finally:
                    bridge.paths["outbox"] = original_outbox
        except Exception as exc:
            bridge.paths["outbox"] = original_outbox
            bridge.pending.pop(confirmation_code, None)
            return {"ok": False, "error": str(exc)}


@mcp.tool()
def get_transfer_history(limit: int = 20) -> list[dict]:
    """查看最近的文件发送记录。"""
    return get_bridge().transfer_history(limit)


def main() -> None:
    # stdout is reserved for MCP JSON-RPC; logs remain in the bridge log file.
    mcp.run()


if __name__ == "__main__":
    main()
