"""Run on macOS with a supported official copy. No installation or signing."""
import pathlib
import plistlib
import subprocess
import sys
import tempfile

scripts = pathlib.Path(__file__).resolve().parents[1] / "scripts"


def check(source):
    with tempfile.TemporaryDirectory() as root:
        work = pathlib.Path(root)
        config = work / "cli.plist"
        config.write_bytes(plistlib.dumps(dict(officialBundle="missing", identity="keep")))
        cmd = ["bash", scripts / "sync_official.sh", source, work, config]
        subprocess.run(cmd, check=True)
        saved = config.read_bytes()
        settings = plistlib.loads(saved)
        bundle = pathlib.Path(settings["officialBundle"])
        assert bundle.parent == work and settings["identity"] == "keep"
        subprocess.run(cmd, check=True)
        assert plistlib.loads(config.read_bytes()) == settings
        before = config.read_bytes()
        assets = bundle / "Contents/Resources/Assets.car"
        with assets.open("r+b") as stream:
            value = stream.read(1)[0]
            stream.seek(0)
            stream.write(bytes([value ^ 1]))
        assert subprocess.run(cmd).returncode != 0
        assert config.read_bytes() == before
        assert assets.read_bytes()[0] == value ^ 1
        assert not list(work.glob(".import.*"))


if __name__ == "__main__":
    check(pathlib.Path(sys.argv[1]).resolve())
