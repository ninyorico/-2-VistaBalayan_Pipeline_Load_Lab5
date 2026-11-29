"""Controlled local retention checks for pipeline logs and quarantine artifacts."""
from __future__ import annotations

import time
import shutil
from dataclasses import dataclass
from pathlib import Path


RETENTION_DIRECTORIES = (
    Path("documentation/logs"),
    Path("documentation/transformation/logs"),
    Path("documentation/load/logs"),
    Path("pipeline/transformed"),
)


@dataclass(frozen=True)
class RetentionCandidate:
    path: str
    age_days: float
    action: str = "DELETE_AFTER_RETENTION"


def find_expired(root: Path, retention_days: int, now: float | None = None) -> list[RetentionCandidate]:
    if retention_days < 1:
        raise ValueError("retention_days must be greater than zero")
    current = time.time() if now is None else now
    cutoff = current - retention_days * 86400
    candidates: list[RetentionCandidate] = []
    for relative_dir in RETENTION_DIRECTORIES:
        directory = root / relative_dir
        if not directory.exists():
            continue
        for path in directory.iterdir():
            if not path.is_file() or path.name == ".gitkeep":
                continue
            modified = path.stat().st_mtime
            if modified < cutoff:
                candidates.append(RetentionCandidate(str(path), round((current - modified) / 86400, 3)))
    return sorted(candidates, key=lambda item: item.path)


def apply_retention(root: Path, retention_days: int, apply: bool = False, archive_dir: Path | None = None) -> dict[str, object]:
    candidates = find_expired(root, retention_days)
    deleted: list[str] = []
    if apply:
        for candidate in candidates:
            path = Path(candidate.path)
            if path.exists():
                if archive_dir is not None:
                    relative = path.relative_to(root)
                    archive_path = archive_dir / relative
                    archive_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, archive_path)
                path.unlink()
                deleted.append(candidate.path)
    return {
        "status": "SUCCESS",
        "retention_days": retention_days,
        "dry_run": not apply,
        "archive_dir": str(archive_dir) if archive_dir else None,
        "candidates": [candidate.__dict__ for candidate in candidates],
        "deleted": deleted,
    }
