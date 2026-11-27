from __future__ import annotations

from pathlib import Path

from config_manager import ConfigManager
from core.file_sorter import BatchSortResult, sort_existing_files, sort_file
from core.watcher import FolderWatcher


class SorterController:
    """Coordinates configuration loading, batch sorting, and live folder watching."""

    def __init__(
        self,
        config_manager: ConfigManager,
        watcher: FolderWatcher | None = None,
    ) -> None:
        self.config_manager = config_manager
        self.watcher = watcher if watcher is not None else FolderWatcher()

    @property
    def running(self) -> bool:
        """Return whether live sorting is currently active."""
        return self.watcher.running

    def start(self) -> BatchSortResult:
        """Validate config, sort existing files, and begin watching for new files."""
        config = self.config_manager.load()
        if not config.track_path:
            raise ValueError("No folder configured to monitor. Open Settings to choose a folder.")

        track_dir = Path(config.track_path)
        if not track_dir.exists():
            raise FileNotFoundError(f"Monitored folder does not exist: {track_dir}")
        if not track_dir.is_dir():
            raise NotADirectoryError(f"Monitored path is not a directory: {track_dir}")

        batch_result = sort_existing_files(track_dir, config.mappings)
        mappings = dict(config.mappings)
        self.watcher.start(
            track_dir,
            lambda file_path: sort_file(file_path, track_dir, mappings),
        )
        return batch_result

    def stop(self) -> None:
        """Stop live folder monitoring."""
        self.watcher.stop()
