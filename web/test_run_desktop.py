"""Preparation unit tests only; no real artifact, AWS request or inference."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from web import run_desktop as desktop


class DesktopPreparationTests(unittest.TestCase):
    def test_private_data_cannot_be_stored_in_repository(self):
        with self.assertRaises(ValueError):
            desktop.private_path(desktop.launch.REPO / "private")

    def test_existing_archive_wrong_size_refused_without_download(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "model.tar.gz"
            archive.write_bytes(b"bad")
            with patch.object(desktop.subprocess, "run") as run:
                with self.assertRaises(ValueError):
                    desktop.download_archive(archive.parent)
                run.assert_not_called()

    def test_download_exact_object_and_stage_outside_final_path(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)

            def download(command, **kwargs):
                self.assertEqual(command[:4], ["aws", "s3", "cp", desktop.S3_URI])
                self.assertEqual(command[5:], ["--region", "us-east-1", "--no-progress"])
                self.assertTrue(kwargs["check"])
                staged = Path(command[4])
                self.assertNotEqual(staged, base / "model.tar.gz")
                self.assertEqual(staged.parent.parent, base)
                staged.write_bytes(b"abc")

            with patch.object(desktop, "ARCHIVE_BYTES", 3), \
                    patch.object(desktop.shutil, "which", return_value="aws"), \
                    patch.object(desktop.subprocess, "run", side_effect=download):
                final = desktop.download_archive(base)
            self.assertEqual(final.read_bytes(), b"abc")
            self.assertEqual(list(base.iterdir()), [final])

    def test_partial_download_is_not_promoted(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)

            def download(command, **kwargs):
                Path(command[4]).write_bytes(b"x")

            with patch.object(desktop, "ARCHIVE_BYTES", 3), \
                    patch.object(desktop.shutil, "which", return_value="aws"), \
                    patch.object(desktop.subprocess, "run", side_effect=download):
                with self.assertRaises(ValueError):
                    desktop.download_archive(base)
            self.assertEqual(list(base.iterdir()), [])

    def test_result_file_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.json"
            desktop.write_json(path, {"first": True})
            with self.assertRaises(FileExistsError):
                desktop.write_json(path, {"first": False})
            self.assertIn("true", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
