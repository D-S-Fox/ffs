"""CLI and script entry point for orphan-obliterator."""

import pathlib
from typing import Annotated

import typer

from orphan_obliterator import constants, helpers, scanner

app = typer.Typer()
scan = typer.Typer()

app.add_typer(scan, name="scan", help="Scan directories")


@scan.command()
def all_dirs(
    directories: Annotated[
        list[pathlib.Path] | None,
        typer.Option(help="Run scan on all default library paths"),
    ] = None,
    delete: Annotated[
        bool,
        typer.Option("--delete", help="Delete safe orphan files after scanning"),
    ] = False,
    test_mode: Annotated[
        bool,
        typer.Option("--test", help="Use the generated test/orphan-test directories"),
    ] = False,
):
    """Scan all the default library paths"""
    if test_mode:
        directories = [
            constants.TEST_DOWNLOAD_DIR,
            constants.TEST_MOVIE_DIR,
            constants.TEST_TV_DIR,
            constants.TEST_ANIME_DIR,
        ]
        download_directory = constants.TEST_DOWNLOAD_DIR
    elif directories is None:
        directories = [
            constants.DEFAULT_DOWNLOAD_DIR,
            constants.DEFAULT_MOVIE_DIR,
            constants.DEFAULT_TV_DIR,
            constants.DEFAULT_ANIME_DIR,
        ]
        download_directory = constants.DEFAULT_DOWNLOAD_DIR
    else:
        download_directory = constants.DEFAULT_DOWNLOAD_DIR

    download_files = scanner.scan_dir(download_directory, library="downloads")
    library_files = []
    for directory in directories:
        if directory == download_directory:
            continue
        library_name = directory.name
        library_files.extend(scanner.scan_dir(directory, library=library_name))

    orphans = scanner.find_orphans(download_files, library_files)
    if not orphans:
        return

    if not delete:
        for file in orphans:
            print(f"Orphan candidate: {file.path}")
        total_size = helpers.format_bytes(sum(file.size for file in orphans))
        print(f"Found {len(orphans)} orphaned files totaling {total_size}.")
        print("Dry run only. Re-run with --delete to remove safe candidates.")
        return

    deleted, skipped = helpers.delete_orphans(orphans)
    print(f"Deleted {deleted} files; skipped {skipped} files.")


# TODO: Flesh out logic to scan individual libraries and handle deletion of orphans in each library.
# Will probably want some kind of generic so Im not violating lots of DRY.
@scan.command()
def anime(
    directory: Annotated[
        pathlib.Path,
        typer.Option(
            "-d",
            "--directory",
            help="Directory path to scan",
            exists=True,
            readable=True,
        ),
    ] = constants.DEFAULT_ANIME_DIR,
):
    """Scan the anime library"""
    scanner.scan_dir(directory, library="anime")


@scan.command()
def downloads(
    directory: Annotated[
        pathlib.Path,
        typer.Option(
            "-d",
            "--directory",
            help="Directory path to scan",
            exists=True,
            readable=True,
        ),
    ] = constants.DEFAULT_DOWNLOAD_DIR,
):
    """scan the downloads directory"""
    scanner.scan_dir(directory, library="downloads")


@scan.command()
def movie(
    directory: Annotated[
        pathlib.Path,
        typer.Option(
            "-d",
            "--directory",
            help="Directory path to scan",
            exists=True,
            readable=True,
        ),
    ] = constants.DEFAULT_MOVIE_DIR,
):
    """Scan the movie library"""
    scanner.scan_dir(directory, library="movie")


@scan.command()
def tv(
    directory: Annotated[
        pathlib.Path,
        typer.Option(
            "-d",
            "--directory",
            help="Directory path to scan",
            exists=True,
            readable=True,
        ),
    ] = constants.DEFAULT_TV_DIR,
):
    """Scan the TV library"""
    scanner.scan_dir(directory, library="tv")


if __name__ == "__main__":
    app()
