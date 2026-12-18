# mpthreedit

Edit the **album cover**, **artist** or **album** of every MP3 file in a folder at once.

## Install

```sh
git clone https://github.com/potter-dev/mpthreedit.git
cd mpthreedit
./install.sh
```

This creates a private virtualenv in the project and links the `mpthreedit` command into `~/.local/bin`. Requires Python 3.8+.

## Uninstall

From the project folder:

```sh
rm ~/.local/bin/mpthreedit
rm -rf .venv
```

Then delete the project folder if you no longer need it.

## Usage

### Interactive

```sh
mpthreedit
```

```
What do you want to change?
  1) Album cover
  2) Artist name
  3) Album name
Choose one or more (e.g. 1 or 1,3):
```

It then asks for the new value(s), the folder with the MP3 files (you can drag it into the terminal) and whether to include subfolders. It shows a summary and asks for confirmation before changing any file.

### Options

```sh
mpthreedit ~/Music/Album --cover ~/Pictures/cover.jpg
mpthreedit ~/Music/Album --artist "Artist" --album "Album" --recursive --yes
```

| Option | Description |
| --- | --- |
| `--cover IMAGE` | Set the album cover (`.jpg` / `.png`) |
| `--artist NAME` | Set the artist |
| `--album NAME` | Set the album |
| `-r, --recursive` | Include subfolders |
| `-y, --yes` | Skip the confirmation |
| `-V, --version` | Show the version |

## Details

- **Cover:** any existing artwork is removed and the image is saved as the front cover.
- **Artist:** sets the Artist tag. If a file also has an Album Artist tag, it is updated too, so players don't split the album.
- **Album:** sets the Album tag.
- All other tags are left untouched. Tags are written as ID3v2.3 for the widest player compatibility.

## License

[MIT](LICENSE)
