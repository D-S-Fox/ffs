"""Directory scanning & Metadata generation"""

import logging
import pathlib
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ScannedFile:
    """dataclass for found file objects

    Attributes:
        - inode: st_ino
        - dev: st_dev
        - links: st_nlink
        - size: st_size
        - modify_time: st_mtime
        - library: library short name being scanned
        - file_name: self.name
        - path: pathlib.Path
    """

    inode: int
    device: int
    links: int
    size: int
    modify_time: float
    library: str
    file_name: str
    path: pathlib.Path

    def print(self):
        """Prints ScannedFile object"""
        print(
            f"{self.inode=:<7}, {self.device=:<2}, {self.links=:<1}, {self.size=:<8}, {self.modify_time=:<8}, {self.library=:<8}, {self.file_name=}"  # noqa: E501
        )


def scan_dir(directory: pathlib.Path, library: str) -> list[ScannedFile]:
    """Recursively scan directory to get:
    - inode
    - device
    - links
    - modify time
    - library (2nd parameter)
    - file name

    Args:
        directory: directory to scan
        library: specified library short name being scanned
    """
    files: list[ScannedFile] = []
    for path in directory.rglob("*"):
        if path.is_file() and not path.is_symlink():
            metadata = path.stat()
            files.append(
                ScannedFile(
                    inode=metadata.st_ino,
                    device=metadata.st_dev,
                    links=metadata.st_nlink,
                    size=metadata.st_size,
                    modify_time=metadata.st_mtime,
                    library=library,
                    file_name=path.name,
                    path=path,
                )
            )
    return files


# TODO: Found many .parts files which appear to be stuck/orphaned.
# Should mark them a deletable after a certain age. Maybe add a flag to delete them
# if they are older than X days. Could be a separate function or integrated into find_orphans.
def find_orphans(
    download_files: list[ScannedFile], library_files: list[ScannedFile]
) -> list[ScannedFile]:
    """Return download files with no matching hard link in the libraries."""
    library_ids = {(file.device, file.inode) for file in library_files}
    orphans = []
    for file in download_files:
        if (file.device, file.inode) in library_ids:
            continue

        if file.links > 1:
            logger.warning(
                "%s has %d hard links, but no matching file was found in the "
                "scanned libraries",
                file.library + "/" + file.file_name,
                file.links,
            )
        orphans.append(file)

    return orphans
