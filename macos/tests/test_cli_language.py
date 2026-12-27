"""Exercise CLI presentation without installing or changing input sources."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parents[1] / "scripts"


class LanguageTests(unittest.TestCase):
    def test_defaults_and_invalid_input(self):
        def cli(*args):
            return subprocess.run([SCRIPTS / "wetype-theme", *args], capture_output=True, text=True)

        self.assertIn("Usage:", cli("--help").stdout)
        self.assertIn("微信输入法主题工具", cli("--lang=zh", "--help").stdout)
        for lang in ("zh", "en"):
            result = cli("apply", "invalid", "--lang", lang)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("未知主题" if lang == "zh" else "unknown theme", result.stderr)
        self.assertNotEqual(cli("apply", "invalid", "--lang").returncode, 0)

    def test_noninteractive_tis_failure_keeps_status(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for name in ("wetype-theme", "zh_output.pl", "assist_tis_check.sh"):
                shutil.copy2(SCRIPTS / name, root)
            (root / "check_input_source_state.sh").write_text(
                "echo 'Control-Space previous input source: enabled'\n"
                "echo 'Control-Option-Space next input source: enabled'\n"
                "echo 'WeType Pinyin selection did not remain stable for 5 seconds'\n"
                "exit 23\n"
            )
            result = subprocess.run(
                [root / "wetype-theme", "tis-check", "--lang", "zh"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 23)
            self.assertIn("未保持选中", result.stdout)
            self.assertIn("交互式终端", result.stderr)
