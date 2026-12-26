"""Read-only Windows build inventory. Run against a clean program directory."""
import argparse
import hashlib
import json
import mmap
import os
from pathlib import Path
import re
import struct

PALETTE = Path(__file__).resolve().parents[1] / "references/theme-palettes.js"
EXTENSIONS = {".exe", ".dll", ".ime", ".svg", ".css", ".xml", ".json", ".pak", ".dat"}
MAX_SIZE = 512 * 1024 * 1024


def patterns():
    source = PALETTE.read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";")
    green = json.loads(source)["wechatGreen"]
    colors = set(re.findall(r"#[a-fA-F0-9]{6}\b", json.dumps(green)))
    colors.update({"#07C160", "#00C800"})
    for color in sorted(colors):
        rgb = bytes.fromhex(color[1:])
        yield color, "BGRA", rgb[::-1] + b"\xff"
        yield color, "RGBA", rgb + b"\xff"
        yield color, "ARGB", b"\xff" + rgb
        for case in {color.upper(), color.lower()}:
            for encoding in ("ascii", "utf-16le"):
                yield color, encoding + ":" + case, case.encode(encoding)


def architecture(data):
    if len(data) >= 64 and data[:2] == b"MZ":
        offset = struct.unpack_from("<I", data, 60)[0]
        if offset + 6 <= len(data) and data[offset:offset+4] == b"PE\0\0":
            machine = struct.unpack_from("<H", data, offset + 4)[0]
            return {332: "x86", 34404: "x64", 43620: "arm64"}.get(machine, hex(machine))
    return None


def inspect_file(path, probes):
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        if not 0 < size <= MAX_SIZE:
            return {"skipped_bytes": size}
        with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
            hits = []
            for color, encoding, needle in probes:
                start = 0
                offsets = []
                while len(offsets) < 17:
                    pos = data.find(needle, start)
                    if pos < 0:
                        break
                    offsets.append(hex(pos))
                    start = pos + 1
                if offsets:
                    hits.append(dict(color=color, encoding=encoding,
                                     offsets=offsets[:16], truncated=len(offsets) > 16))
            return dict(sha256=hashlib.sha256(data).hexdigest(),
                        architecture=architecture(data), hits=hits)


def linked(path):
    return path.is_symlink() or path.is_junction()


def inventory(root):
    if linked(root) or not root.is_dir():
        raise ValueError("Choose a real program directory")
    probes = sorted(patterns())
    files = {}
    errors = []

    def failed(error):
        errors.append(type(error).__name__)

    for directory, dirs, names in os.walk(root, onerror=failed):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if not linked(base / d))
        for name in sorted(names):
            path = base / name
            if path.suffix.lower() not in EXTENSIONS or linked(path) or not path.is_file():
                continue
            key = path.relative_to(root).as_posix()
            try:
                files[key] = inspect_file(path, probes)
            except OSError as error:
                files[key] = {"error": type(error).__name__}
                failed(error)
    return {"files": files, "errors": errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        report = inventory(args.directory)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if report["errors"] or not any(f.get("architecture") for f in report["files"].values()):
        parser.exit(1, "Incomplete scan or no Windows program found\n")
