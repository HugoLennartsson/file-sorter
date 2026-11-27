from __future__ import annotations

import logging
from pathlib import Path
import time
from typing import Callable

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

logger = logging.getLogger(__name__)


class FileCreatedHandler(FileSystemEventHandler):
    """Watchdog event handler that invokes a callback when a new file settles."""

    def __init__(
        self,
        on_file_created: Callable[[Path], None],
        settle_delay: float = 1.0,
    ) -> None:
        super().__init__()
        self._on_file_created = on_file_created
        self._settle_delay = settle_delay

    def on_created(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        if self._settle_delay > 0:
            time.sleep(self._settle_delay)
        try:
            self._on_file_created(Path(event.src_path))
        except Exception:
            logger.exception("Failed handling created file: %s", event.src_path)


class FolderWatcher:
    """Manages a non-recursive watchdog Observer for a single folder."""

    def __init__(self, settle_delay: float = 1.0) -> None:
        self._settle_delay = settle_delay
        self._observer: Observer | None = None

    @property
    def running(self) -> bool:
        """Return whether the directory observer is currently active."""
        return self._observer is not None and self._observer.is_alive()

    def start(
        self,
        folder_path: str | Path,
        on_file_created: Callable[[Path], None],
    ) -> None:
        """Start watching folder_path and forward new files to on_file_created."""
        target = Path(folder_path)
        if not target.exists():
            raise FileNotFoundError(f"Monitored folder does not exist: {target}")
        if not target.is_dir():
            raise NotADirectoryError(f"Monitored path is not a directory: {target}")

        if self.running:
            self.stop()

        handler = FileCreatedHandler(on_file_created, settle_delay=self._settle_delay)
        observer = Observer()
        observer.schedule(handler, str(target), recursive=False)
        observer.start()
        self._observer = observer

    def stop(self) -> None:
        """Stop the active observer and wait for its thread to terminate."""
        if self._observer is not None:
            self._observer.stop()
            self._observer.join()
            self._observer = None
