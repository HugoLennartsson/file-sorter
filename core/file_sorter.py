from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import logging
from pathlib import Path
import shutil
from typing import Mapping

logger = logging.getLogger(__name__)


class SortStatus(str, Enum):
    """Outcome of attempting to sort a single filesystem path."""

    SORTED = "sorted"
    SKIPPED_NOT_FILE = "skipped_not_file"
    SKIPPED_UNMAPPED = "skipped_unmapped"
    SKIPPED_EXISTS = "skipped_exists"


@dataclass(frozen=True)
class SortResult:
    """Result record returned after sorting a single file."""

    status: SortStatus
    source: Path
    destination: Path | None = None


@dataclass(frozen=True)
class BatchSortResult:
    """Summary counts produced by sorting an entire directory."""

    sorted_count: int
    skipped_count: int


def sort_file(
    file_path: str | Path,
    target_root: str | Path,
    mappings: Mapping[str, str],
) -> SortResult:
    """Move a single file into its mapped subfolder under target_root if applicable."""
    source = Path(file_path)
    if not source.is_file():
        return SortResult(status=SortStatus.SKIPPED_NOT_FILE, source=source)

    extension = source.suffix.lower()
    target_subdir = mappings.get(extension)
    if not target_subdir:
        logger.debug("No mapping for extension '%s', skipping: %s", extension, source.name)
        return SortResult(status=SortStatus.SKIPPED_UNMAPPED, source=source)

    destination_dir = Path(target_root) / target_subdir
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / source.name

    if destination.exists():
        logger.info("Skipped (already exists): %s", source.name)
        return SortResult(
            status=SortStatus.SKIPPED_EXISTS,
            source=source,
            destination=destination,
        )

    shutil.move(str(source), str(destination))
    logger.info("Sorted: %s -> %s", source.name, target_subdir)
    return SortResult(
        status=SortStatus.SORTED,
        source=source,
        destination=destination,
    )


def sort_existing_files(
    folder_path: str | Path,
    mappings: Mapping[str, str],
) -> BatchSortResult:
    """Sort all top-level files in folder_path using the provided extension mappings."""
    root = Path(folder_path)
    if not root.exists():
        logger.warning("Folder does not exist: %s", root)
        return BatchSortResult(sorted_count=0, skipped_count=0)

    sorted_count = 0
    skipped_count = 0

    for item in root.iterdir():
        result = sort_file(item, root, mappings)
        if result.status == SortStatus.SORTED:
            sorted_count += 1
        elif result.status != SortStatus.SKIPPED_NOT_FILE:
            skipped_count += 1

    logger.info("Sorting complete: %d files sorted, %d files skipped", sorted_count, skipped_count)
    return BatchSortResult(sorted_count=sorted_count, skipped_count=skipped_count)
