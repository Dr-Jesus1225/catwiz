"""Regression tests for settings operations that can affect user files."""

import contextlib
import io
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from catwiz import settings


class ClearCacheTests(unittest.TestCase):
    def test_clear_cache_uses_the_running_python_interpreter(self):
        result = SimpleNamespace(returncode=0, stdout="", stderr="")
        with patch("catwiz.settings.ask_yes_no", return_value=True), patch(
            "catwiz.settings.subprocess.run", return_value=result
        ) as run, contextlib.redirect_stdout(io.StringIO()):
            settings.clear_cache()

        self.assertEqual(run.call_args.args[0][0], settings.sys.executable)
        self.assertEqual(
            run.call_args.args[0][1:],
            ["-m", "yt_dlp", "--rm-cache-dir"],
        )


class DownloadMigrationTests(unittest.TestCase):
    def test_migration_moves_only_catwiz_owned_downloads(self):
        with tempfile.TemporaryDirectory() as temporary:
            downloads = os.path.join(temporary, "Downloads")
            old_catwiz = os.path.join(downloads, "CatWiz")
            old_videos = os.path.join(old_catwiz, "Videos")
            unrelated_music = os.path.join(downloads, "Music")
            os.makedirs(old_videos)
            os.makedirs(unrelated_music)

            managed_file = os.path.join(old_videos, "managed.mp4")
            unrelated_file = os.path.join(downloads, "personal.mp4")
            music_file = os.path.join(unrelated_music, "personal.mp3")
            for path in (managed_file, unrelated_file, music_file):
                with open(path, "wb") as stream:
                    stream.write(b"test")

            destination = os.path.join(temporary, "NewDownloads")
            with patch(
                "catwiz.settings.get_default_download_dir",
                return_value=downloads,
            ):
                moved, failed = settings.move_downloaded_files(destination)

            self.assertEqual((moved, failed), (1, 0))
            self.assertTrue(
                os.path.isfile(
                    os.path.join(destination, "CatWiz", "Videos", "managed.mp4")
                )
            )
            self.assertTrue(os.path.isfile(unrelated_file))
            self.assertTrue(os.path.isfile(music_file))
            self.assertFalse(os.path.exists(managed_file))


if __name__ == "__main__":
    unittest.main()
