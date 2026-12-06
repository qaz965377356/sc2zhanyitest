"""运行期数据目录管理（兼容弥音启动器 .miyin-data 覆写保档契约）。"""
from __future__ import annotations

import os
from pathlib import Path

_override: Path | None = None


def set_override(path: str | Path | None) -> None:
    global _override
    _override = Path(path).resolve() if path else None


def _is_writable(directory: Path) -> bool:
    try:
        directory.mkdir(parents=True, exist_ok=True)
        probe = directory / ".write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def data_root(package_root: Path) -> Path:
    if _override is not None:
        _override.mkdir(parents=True, exist_ok=True)
        return _override

    env = os.environ.get("ELITE_DATA_DIR", "").strip()
    if env:
        p = Path(env).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p

    miyin_dir = package_root / ".miyin-data"
    if _is_writable(miyin_dir):
        return miyin_dir

    local_app = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
    fallback = local_app / "EliteEpoch"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def save_dir(package_root: Path) -> Path:
    p = data_root(package_root) / "Save"
    p.mkdir(parents=True, exist_ok=True)
    return p


def config_dir(package_root: Path) -> Path:
    p = data_root(package_root) / "Config"
    p.mkdir(parents=True, exist_ok=True)
    return p


def logs_dir(package_root: Path) -> Path:
    p = data_root(package_root) / "Logs"
    p.mkdir(parents=True, exist_ok=True)
    return p
