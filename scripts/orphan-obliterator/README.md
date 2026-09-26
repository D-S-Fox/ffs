# Orphan Obliterator

This script will be used to locate and remove orphaned Plex media. This assumes that Plex and the arr's are all configured for hard linking.

In this case, an orphaned file would be one that exists in downloads that does not have a hard link to the corresponding file in the respective library.

## MVP

- CLI

## Requirements

- Shall parse Plex downloads, movies, tv, and anime directories.
- Shall identify movie files that exist in Downloads that are not in any of the libraries.
- Shall 

### Ideas

- file dataclass
  - inode
  - device
  - library/parent path??
  - links
  - filename
