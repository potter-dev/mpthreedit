#!/usr/bin/env python3
"""Set (add or replace) the album cover on every MP3 in a directory.

Run it and answer the prompts, or pass the paths directly:
    python mp3cover.py [MP3_DIR] [IMAGE] [--recursive]
"""

import argparse
import shlex
import sys
from pathlib import Path

try:
    from mutagen.id3 import APIC, ID3, ID3NoHeaderError
except ImportError:
    sys.exit("Missing dependency 'mutagen'. Run ./run.sh, or: pip install -r requirements.txt")

IMAGE_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
}


def clean_path(raw: str) -> Path:
    """Accept paths typed, pasted, or drag-and-dropped into the terminal."""
    raw = raw.strip()
    if not raw:
        return Path("")
    try:
        parts = shlex.split(raw)  # handles quotes and backslash-escaped spaces
        if len(parts) == 1:
            raw = parts[0]
    except ValueError:
        pass
    return Path(raw).expanduser()


def ask(prompt: str, validate) -> Path:
    while True:
        try:
            path = clean_path(input(prompt))
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(1)
        error = validate(path)
        if error is None:
            return path.resolve()
        print(f"  {error}")


def check_dir(path: Path):
    if not str(path):
        return "Please enter a directory."
    if not path.is_dir():
        return f"Not a directory: {path}"
    return None


def check_image(path: Path):
    if not str(path):
        return "Please enter an image file."
    if not path.is_file():
        return f"File not found: {path}"
    if path.suffix.lower() not in IMAGE_MIME:
        return "Image must be .jpg, .jpeg or .png"
    return None


def find_mp3s(directory: Path, recursive: bool):
    pattern = "**/*" if recursive else "*"
    return sorted(
        p for p in directory.glob(pattern)
        if p.is_file() and p.suffix.lower() == ".mp3" and not p.name.startswith("._")
    )


def set_cover(mp3: Path, image_data: bytes, mime: str) -> bool:
    """Returns True if an existing cover was replaced, False if one was added."""
    try:
        tags = ID3(mp3)
    except ID3NoHeaderError:
        tags = ID3()
    had_cover = bool(tags.getall("APIC"))
    tags.delall("APIC")
    tags.add(APIC(encoding=3, mime=mime, type=3, desc="Cover", data=image_data))
    # ID3v2.3 is the most widely supported version (Windows, car stereos, older players).
    tags.save(mp3, v2_version=3)
    return had_cover


def main():
    parser = argparse.ArgumentParser(description="Add or replace the album cover on MP3 files.")
    parser.add_argument("directory", nargs="?", help="folder containing the MP3 files")
    parser.add_argument("image", nargs="?", help="cover image (.jpg or .png)")
    parser.add_argument("-r", "--recursive", action="store_true", help="include subfolders")
    parser.add_argument("-y", "--yes", action="store_true", help="don't ask for confirmation")
    args = parser.parse_args()

    if args.directory:
        directory = clean_path(args.directory)
        if (err := check_dir(directory)):
            sys.exit(err)
        directory = directory.resolve()
    else:
        directory = ask("Directory with the MP3 files: ", check_dir)

    if args.image:
        image = clean_path(args.image)
        if (err := check_image(image)):
            sys.exit(err)
        image = image.resolve()
    else:
        image = ask("Cover image (.jpg/.png): ", check_image)

    recursive = args.recursive
    if not args.directory and not recursive:
        recursive = input("Include subfolders? [y/N]: ").strip().lower() in ("y", "yes")

    mp3s = find_mp3s(directory, recursive)
    if not mp3s:
        sys.exit(f"No MP3 files found in {directory}")

    image_data = image.read_bytes()
    mime = IMAGE_MIME[image.suffix.lower()]
    size_kb = len(image_data) / 1024

    print(f"\nFound {len(mp3s)} MP3 file(s) in {directory}")
    print(f"Cover: {image.name} ({size_kb:.0f} KB)")
    if size_kb > 1024:
        print("  Note: large image; some players/devices ignore covers over ~500 KB.")

    if not args.yes:
        answer = input("Apply this cover to all of them? [y/N]: ").strip().lower()
        if answer not in ("y", "yes"):
            sys.exit("Cancelled. No files were changed.")

    added = replaced = failed = 0
    for mp3 in mp3s:
        name = mp3.relative_to(directory)
        try:
            if set_cover(mp3, image_data, mime):
                replaced += 1
                print(f"  replaced  {name}")
            else:
                added += 1
                print(f"  added     {name}")
        except Exception as e:  # keep going on bad files
            failed += 1
            print(f"  FAILED    {name}: {e}")

    print(f"\nDone: {added} added, {replaced} replaced, {failed} failed.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
