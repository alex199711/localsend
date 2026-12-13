from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path
from typing import Iterable

_INVALID_WINDOWS_CHARS = set('<>:"/\\|?*')
_RESERVED_WINDOWS_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def allowed_source_roots(home: Path | None = None) -> list[Path]:
    """Default user-selected import roots; custom roots can be added via env var."""
    home = (home or Path.home()).expanduser()
    roots = [home / "Downloads", home / "Desktop", home / "Documents"]
    custom = os.environ.get("EZLB_ALLOWED_SOURCE_DIRS", "")
    if custom:
        roots.extend(Path(item).expanduser() for item in custom.split(os.pathsep) if item.strip())
    result: list[Path] = []
    seen: set[str] = set()
    for root in roots:
        try:
            resolved = root.resolve(strict=False)
        except OSError:
            continue
        key = os.path.normcase(str(resolved))
        if key not in seen:
            result.append(resolved)
            seen.add(key)
    return result


def resolve_allowed_source(source_path: str, roots: Iterable[Path]) -> Path:
    if not isinstance(source_path, str) or not source_path.strip() or "\x00" in source_path:
        raise ValueError("源文件路径为空或包含非法字符")

    supplied = Path(source_path).expanduser()
    candidates: list[Path]
    if supplied.is_absolute():
        candidates = [supplied]
    else:
        candidates = [root / supplied for root in roots]

    existing: list[Path] = []
    for candidate in candidates:
        try:
            resolved = candidate.resolve(strict=True)
        except (FileNotFoundError, OSError):
            continue
        if resolved.is_file():
            existing.append(resolved)

    unique = {os.path.normcase(str(path)): path for path in existing}
    if not unique:
        raise ValueError("找不到源文件。相对路径仅在 Downloads、Desktop、Documents 或已配置目录中查找。")
    if len(unique) > 1:
        raise ValueError("多个允许目录中存在同名文件，请提供完整路径。")

    source = next(iter(unique.values()))
    resolved_roots = []
    for root in roots:
        try:
            resolved_roots.append(root.resolve(strict=False))
        except OSError:
            pass
    if not any(source.is_relative_to(root) for root in resolved_roots):
        raise ValueError("源文件必须位于允许的导入目录中；也可以使用系统文件选择器。")
    return source


def validate_target_name(name: str) -> str:
    if not isinstance(name, str) or not name or "\x00" in name:
        raise ValueError("目标文件名不能为空")
    if name in {".", ".."} or name.endswith((".", " ")):
        raise ValueError("目标文件名不合法")
    if any(ch in _INVALID_WINDOWS_CHARS or ord(ch) < 32 for ch in name):
        raise ValueError("目标文件名包含 Windows 不允许的字符")
    if Path(name).name != name or "/" in name or "\\" in name:
        raise ValueError("目标文件名只能是文件名，不能包含目录路径")
    stem = name.split(".", 1)[0].upper()
    if stem in _RESERVED_WINDOWS_NAMES:
        raise ValueError("目标文件名使用了 Windows 保留设备名")
    return name


def _unique_destination(outbox: Path, name: str) -> Path:
    candidate = outbox / name
    if not candidate.exists():
        return candidate
    original = Path(name)
    stem, suffix = original.stem, original.suffix
    index = 1
    while True:
        candidate = outbox / f"{stem} ({index}){suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def stage_file(
    source: Path,
    outbox: Path,
    max_file_size_mb: int = 2048,
    target_name: str | None = None,
) -> dict:
    """Copy one user-selected file into outbox atomically without overwriting."""
    source = source.resolve(strict=True)
    if not source.is_file():
        raise ValueError("源路径不是普通文件")
    max_bytes = max(1, int(max_file_size_mb)) * 1024 * 1024
    before = source.stat()
    if before.st_size > max_bytes:
        raise ValueError(f"文件超过单文件限制 {max_file_size_mb} MB")

    name = validate_target_name(target_name or source.name)
    outbox = outbox.resolve(strict=True)
    destination = _unique_destination(outbox, name)
    fd, temp_name = tempfile.mkstemp(prefix=".ezlb-stage-", suffix=".part", dir=outbox)
    digest = hashlib.sha256()
    copied = 0
    try:
        with os.fdopen(fd, "wb") as target, source.open("rb") as origin:
            while True:
                chunk = origin.read(1024 * 1024)
                if not chunk:
                    break
                target.write(chunk)
                digest.update(chunk)
                copied += len(chunk)
                if copied > max_bytes:
                    raise ValueError(f"文件复制过程中超过单文件限制 {max_file_size_mb} MB")
            target.flush()
            os.fsync(target.fileno())
        after = source.stat()
        if before.st_size != copied or before.st_mtime_ns != after.st_mtime_ns:
            raise ValueError("源文件在复制期间发生变化，请重新选择文件")
        # On Windows os.rename fails if the destination already exists.
        os.rename(temp_name, destination)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise

    return {
        "name": destination.relative_to(outbox).as_posix(),
        "size_bytes": copied,
        "sha256": digest.hexdigest(),
        "source_name": source.name,
    }
