"""Helper functions"""

import logging
from collections.abc import Iterable

from orphan_obliterator.scanner import ScannedFile

logger = logging.getLogger(__name__)


def format_bytes(size_in_bytes: float) -> str:
    """Converts a byte count into a human-readable string with higher units.

    Args:
        size_in_bytes: The size in bytes to format.
    """
    for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.2f} EB"


def delete_orphans(orphans: Iterable[ScannedFile]) -> tuple[int, int]:
    """Delete safe orphan paths; skip files with extra links or changed identity.

    Returns:
        A pair of (deleted count, skipped count).
    """
    deleted = 0
    skipped = 0

    for file in orphans:
        try:
            current = file.path.stat()
            if (current.st_dev, current.st_ino) != (file.device, file.inode):
                logger.warning("Skipping changed file: %s", file.path)
                skipped += 1
                continue
            if current.st_nlink > 1:
                logger.warning(
                    "Skipping %s: it currently has %d hard links",
                    file.path,
                    current.st_nlink,
                )
                skipped += 1
                continue

            file.path.unlink()
            deleted += 1
            print(f"Deleted: {file.path}")
        except FileNotFoundError:
            logger.warning("Skipping missing file: %s", file.path)
            skipped += 1
        except OSError as error:
            logger.error("Could not delete %s: %s", file.path, error)
            skipped += 1

    return deleted, skipped
