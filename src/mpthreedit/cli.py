"""mpthreedit: edit the album cover, artist or album of every MP3 in a folder."""

import argparse
import shlex
import sys
from pathlib import Path

from . import __version__, tags as id3

FIELDS = {
    "1": ("cover", "Album cover"),
    "2": ("artist", "Artist name"),
    "3": ("album", "Album name"),
}


# ---------- input helpers ----------

def prompt(text: str) -> str:
    try:
        return input(text)
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(130)


def clean_path(raw: str) -> Path:
    """Accept paths typed, pasted, or drag-and-dropped into the terminal."""
    raw = raw.strip()
    try:
        parts = shlex.split(raw)  # handles quotes and backslash-escaped spaces
        if len(parts) == 1:
            raw = parts[0]
    except ValueError:
        pass
    return Path(raw).expanduser()


def check_dir(path: Path):
    if not str(path) or str(path) == ".":
        return "Please enter a directory."
    if not path.is_dir():
        return f"Not a directory: {path}"
    return None


def check_image(path: Path):
    if not str(path) or str(path) == ".":
        return "Please enter an image file."
    if not path.is_file():
        return f"File not found: {path}"
    if path.suffix.lower() not in id3.IMAGE_MIME:
        return "Image must be .jpg, .jpeg or .png"
    return None


def ask_path(text: str, validate) -> Path:
    while True:
        path = clean_path(prompt(text))
        error = validate(path)
        if error is None:
            return path.resolve()
        print(f"  {error}")


def ask_text(text: str) -> str:
    while True:
        value = prompt(text).strip()
        if value:
            return value
        print("  Please enter a value.")


def ask_yes(text: str) -> bool:
    return prompt(f"{text} [y/N]: ").strip().lower() in ("y", "yes")


def ask_fields():
    print("What do you want to change?")
    for key, (_, label) in FIELDS.items():
        print(f"  {key}) {label}")
    while True:
        raw = prompt("Choose one or more (e.g. 1 or 1,3): ")
        keys = [k.strip() for k in raw.replace(" ", ",").split(",") if k.strip()]
        if keys and all(k in FIELDS for k in keys):
            # keep menu order, drop duplicates
            return [FIELDS[k][0] for k in FIELDS if k in keys]
        print("  Please enter numbers from the list.")


def resolve_arg(value: str, validate) -> Path:
    path = clean_path(value)
    error = validate(path)
    if error:
        sys.exit(f"mpthreedit: {error}")
    return path.resolve()


# ---------- main ----------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="mpthreedit",
        description="Edit the album cover, artist or album of every MP3 in a folder. "
                    "Run with no options for interactive mode.",
    )
    parser.add_argument("directory", nargs="?", help="folder containing the MP3 files")
    parser.add_argument("--cover", metavar="IMAGE", help="set this image (.jpg/.png) as the album cover")
    parser.add_argument("--artist", help="set the artist name")
    parser.add_argument("--album", help="set the album name")
    parser.add_argument("-r", "--recursive", action="store_true", help="include subfolders")
    parser.add_argument("-y", "--yes", action="store_true", help="don't ask for confirmation")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    interactive = not (args.cover or args.artist or args.album)

    changes = {}
    if interactive:
        print(f"mpthreedit {__version__}\n")
        for field in ask_fields():
            if field == "cover":
                changes["cover"] = ask_path("Cover image (.jpg/.png): ", check_image)
            elif field == "artist":
                changes["artist"] = ask_text("New artist name: ")
            elif field == "album":
                changes["album"] = ask_text("New album name: ")
    else:
        if args.cover:
            changes["cover"] = resolve_arg(args.cover, check_image)
        if args.artist:
            changes["artist"] = args.artist
        if args.album:
            changes["album"] = args.album

    if args.directory:
        directory = resolve_arg(args.directory, check_dir)
    elif interactive:
        directory = ask_path("Folder with the MP3 files: ", check_dir)
    else:
        sys.exit("mpthreedit: a directory is required when using --cover/--artist/--album")

    recursive = args.recursive
    if interactive and not recursive:
        recursive = ask_yes("Include subfolders?")

    mp3s = id3.find_mp3s(directory, recursive)
    if not mp3s:
        sys.exit(f"mpthreedit: no MP3 files found in {directory}")

    image_data = mime = None
    if "cover" in changes:
        image = changes["cover"]
        image_data = image.read_bytes()
        mime = id3.IMAGE_MIME[image.suffix.lower()]

    print(f"\nFound {len(mp3s)} MP3 file(s) in {directory}")
    print("Changes:")
    if "cover" in changes:
        size_kb = len(image_data) / 1024
        print(f"  Album cover -> {changes['cover'].name} ({size_kb:.0f} KB)")
        if size_kb > 1024:
            print("    Note: large image; some players/devices ignore covers over ~500 KB.")
    if "artist" in changes:
        print(f"  Artist      -> {changes['artist']}")
    if "album" in changes:
        print(f"  Album       -> {changes['album']}")

    if not args.yes and not ask_yes("\nApply to all files?"):
        sys.exit("Cancelled. No files were changed.")

    print()
    ok = failed = 0
    for mp3 in mp3s:
        name = mp3.relative_to(directory)
        try:
            tags = id3.load(mp3)
            notes = []
            if "cover" in changes:
                notes.append(id3.set_cover(tags, image_data, mime))
            if "artist" in changes:
                notes.append(id3.set_artist(tags, changes["artist"]))
            if "album" in changes:
                notes.append(id3.set_album(tags, changes["album"]))
            id3.save(tags, mp3)
            ok += 1
            print(f"  ok      {name}  ({'; '.join(notes)})")
        except Exception as e:  # keep going on bad files
            failed += 1
            print(f"  FAILED  {name}: {e}")

    print(f"\nDone: {ok} updated, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
