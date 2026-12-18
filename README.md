# mp3-cover

Add or replace the album cover on every MP3 file in a folder.

## Usage

```sh
./run.sh
```

It asks for:

1. The folder with the MP3 files (you can drag the folder into the terminal)
2. The cover image (`.jpg` or `.png`)
3. Whether to include subfolders

Then it shows how many files it found and asks for confirmation before changing anything.

Any existing cover art is removed and replaced with the new image (saved as the "Front cover", ID3v2.3 for wide player compatibility). Other tags (title, artist, album, ...) are kept.

### Non-interactive

```sh
./run.sh ~/Music/Album ~/Pictures/cover.jpg --recursive --yes
```

## Requirements

Python 3.8+. `run.sh` creates a `.venv` and installs [mutagen](https://mutagen.readthedocs.io/) on first run.
