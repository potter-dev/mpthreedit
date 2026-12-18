"""Reading and writing ID3 tags on MP3 files."""

from pathlib import Path

from mutagen.id3 import APIC, ID3, TALB, TPE1, TPE2, ID3NoHeaderError

IMAGE_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
}


def find_mp3s(directory: Path, recursive: bool):
    pattern = "**/*" if recursive else "*"
    return sorted(
        p for p in directory.glob(pattern)
        if p.is_file() and p.suffix.lower() == ".mp3" and not p.name.startswith("._")
    )


def load(mp3: Path) -> ID3:
    try:
        return ID3(mp3)
    except ID3NoHeaderError:
        return ID3()


def save(tags: ID3, mp3: Path) -> None:
    # ID3v2.3 is the most widely supported version (Windows, car stereos, older players).
    tags.save(mp3, v2_version=3)


def text_value(tags: ID3, frame_id: str):
    frame = tags.get(frame_id)
    return str(frame.text[0]) if frame and frame.text else None


def set_cover(tags: ID3, image_data: bytes, mime: str) -> str:
    had_cover = bool(tags.getall("APIC"))
    tags.delall("APIC")
    tags.add(APIC(encoding=3, mime=mime, type=3, desc="Cover", data=image_data))
    return "cover replaced" if had_cover else "cover added"


def set_artist(tags: ID3, artist: str) -> str:
    old = text_value(tags, "TPE1")
    tags.setall("TPE1", [TPE1(encoding=3, text=artist)])
    # Keep "Album Artist" in step when the file has one, so players don't split the album.
    if "TPE2" in tags:
        tags.setall("TPE2", [TPE2(encoding=3, text=artist)])
    return f"artist: {old or '(none)'} -> {artist}"


def set_album(tags: ID3, album: str) -> str:
    old = text_value(tags, "TALB")
    tags.setall("TALB", [TALB(encoding=3, text=album)])
    return f"album: {old or '(none)'} -> {album}"
