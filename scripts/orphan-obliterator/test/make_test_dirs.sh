#!/usr/bin/env bash

set -euo pipefail

BASE_DIR="${1:-./test/orphan-test}"

DOWNLOADS="$BASE_DIR/downloads"
MOVIES="$BASE_DIR/movies"
TV="$BASE_DIR/tv"

# Start clean. This script recreates BASE_DIR from scratch.
rm -rf "$BASE_DIR"

mkdir -p "$DOWNLOADS" "$MOVIES" "$TV"

echo "Creating test environment at: $BASE_DIR"

# --------------------------------------------------
# Normal hardlink pairs
# --------------------------------------------------

echo "Movie 1" > "$DOWNLOADS/movie-1.mkv"
ln "$DOWNLOADS/movie-1.mkv" "$MOVIES/movie-1.mkv"

echo "Movie 2" > "$DOWNLOADS/movie-2.mkv"
ln "$DOWNLOADS/movie-2.mkv" "$MOVIES/movie-2.mkv"

# --------------------------------------------------
# Nested TV directories
# --------------------------------------------------

mkdir -p "$DOWNLOADS/show-a"
mkdir -p "$TV/show-a"

echo "Episode 1" > "$DOWNLOADS/show-a/episode-1.mkv"
ln "$DOWNLOADS/show-a/episode-1.mkv" \
   "$TV/show-a/episode-1.mkv"

echo "Episode 2" > "$DOWNLOADS/show-a/episode-2.mkv"
ln "$DOWNLOADS/show-a/episode-2.mkv" \
   "$TV/show-a/episode-2.mkv"

# More nested levels
mkdir -p "$DOWNLOADS/show-b/season-01" "$TV/show-b/season-01"
echo "Nested episode" > "$DOWNLOADS/show-b/season-01/episode-01.mkv"
ln "$DOWNLOADS/show-b/season-01/episode-01.mkv" \
   "$TV/show-b/season-01/episode-01.mkv"

# --------------------------------------------------
# Orphan - exists only in downloads
# --------------------------------------------------

echo "This should be detected as an orphan" \
    > "$DOWNLOADS/orphan.mkv"

# This file has multiple hard links, but both names are in downloads.
# It should still be an orphan because neither link is in a library.
mkdir -p "$DOWNLOADS/unmatched-links"
echo "Both links are downloads-only" > "$DOWNLOADS/unmatched-links/orphan-with-extra-link.mkv"
ln "$DOWNLOADS/unmatched-links/orphan-with-extra-link.mkv" \
   "$DOWNLOADS/unmatched-links/orphan-with-extra-link-copy.mkv"

# --------------------------------------------------
# Library-only file
# --------------------------------------------------

echo "This exists only in the library" \
    > "$MOVIES/library-only.mkv"

# --------------------------------------------------
# Multiple hardlinks
# --------------------------------------------------

echo "Multiple hardlinks" > "$DOWNLOADS/multi-link.mkv"

ln "$DOWNLOADS/multi-link.mkv" "$MOVIES/multi-link.mkv"
ln "$DOWNLOADS/multi-link.mkv" "$MOVIES/multi-link-copy.mkv"

# The same inode appears in two library directories. It is not an orphan.
echo "Linked into two libraries" > "$DOWNLOADS/shared-library-link.mkv"
ln "$DOWNLOADS/shared-library-link.mkv" "$MOVIES/shared-library-link.mkv"
ln "$DOWNLOADS/shared-library-link.mkv" "$TV/shared-library-link.mkv"

# --------------------------------------------------
# Files with spaces
# --------------------------------------------------

echo "Spaces test" > "$DOWNLOADS/Movie With Spaces.mkv"
ln "$DOWNLOADS/Movie With Spaces.mkv" \
   "$MOVIES/Movie With Spaces.mkv"

# Same filename, different contents and inode: the downloads copy is orphaned.
echo "Downloads copy" > "$DOWNLOADS/same-name.mkv"
echo "Library copy, not a hard link" > "$MOVIES/same-name.mkv"

# Empty files should also be scanned and matched by inode.
: > "$DOWNLOADS/empty-file.mkv"
ln "$DOWNLOADS/empty-file.mkv" "$MOVIES/empty-file.mkv"

# --------------------------------------------------
# Summary
# --------------------------------------------------

echo
echo "Test environment created."
echo
echo "Downloads:"
find "$DOWNLOADS" -type f -print
echo
echo "Library:"
find "$MOVIES" -type f -print
find "$TV" -type f -print
echo
echo "Expected orphan candidates in downloads:"
echo "  orphan.mkv"
echo "  unmatched-links/orphan-with-extra-link.mkv"
echo "  unmatched-links/orphan-with-extra-link-copy.mkv"
echo "  same-name.mkv"
echo
echo "Inode information:"
echo

find "$BASE_DIR" -type f -printf '%i %p\n' | sort -n
