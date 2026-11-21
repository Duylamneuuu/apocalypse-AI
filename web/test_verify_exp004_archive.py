"""M1.4 offline verifier tests: synthetic tar bytes only, no AWS/model download."""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

from web.verify_exp004_archive import (
    GGUF_NAME, REPORT_NAME, BASE_REV, LLAMA_CPP_REV,
    verify_archive,
)


class VerifiedArtifactTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name)
        self.out = self.root / "out"
        self.out.mkdir()
        self.archive = self.root / "model.tar.gz"
        self.payload = b"GGUF" + b"THIS IS A FAKE MODEL ARTIFACT" * 13
        self.digest = hashlib.sha256(self.payload).hexdigest()

    def report(self, **override):
        fields = {
            "experiment": "EXP-004",
            "training_performed": False,
            "base_model": "Qwen/Qwen3-0.6B",
            "base_revision": BASE_REV,
            "llama_cpp_git_revision": LLAMA_CPP_REV,
            "input_adapter_sha256": "8f5e639ee98a56f6d56e271d1eab5ca3c416e477215bd659b8aafa3de79bc9f4",
            "hf_probe_match_count": 3,
            "result": "GGUF_Q4_K_M_EXPORTED_AND_LOADED",
            "llama_cli_smoke": {"exit_code": 0},
            "gguf": {
                "filename": GGUF_NAME,
                "bytes": len(self.payload),
                "sha256": self.digest,
                "quantization": "Q4_K_M",
            },
        }
        fields.update(override)
        return fields

    def write_tar(self, report=None, extra=None, add_gguf=True, add_report=True):
        if report is None:
            report = self.report()
        with tarfile.open(self.archive, "w:gz") as tar:
            if add_gguf:
                item = tarfile.TarInfo("./" + GGUF_NAME)
                item.size = len(self.payload)
                tar.addfile(item, io.BytesIO(self.payload))
            if add_report:
                data = json.dumps(report, ensure_ascii=False).encode()
                item = tarfile.TarInfo("./" + REPORT_NAME)
                item.size = len(data)
                tar.addfile(item, io.BytesIO(data))
            if extra is not None:
                tar.addfile(extra, io.BytesIO(b"X") if extra.isfile() else None)

    def verify(self, sha=None):
        return verify_archive(self.archive, self.out, sha or self.digest, len(self.payload))

    def test_verified_synthetic_archive_extracts_and_writes_provenance(self):
        self.write_tar()
        summary = self.verify()
        self.assertEqual(summary["model_sha256"], self.digest)
        self.assertEqual(summary["model_size_bytes"], len(self.payload))
        self.assertTrue(summary["research_only"])
        self.assertEqual((self.out / GGUF_NAME).read_bytes(), self.payload)
        self.assertEqual(json.loads((self.out / "exp004_verification_summary.json").read_text())["status"],
                         "INDEPENDENT_ARTIFACT_BYTES_VERIFIED")

    def test_expected_digest_mismatch_rejected_and_no_model_written(self):
        self.write_tar()
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            self.verify(sha="0" * 64)
        self.assertFalse((self.out / GGUF_NAME).exists())

    def test_corrupted_manifest_digest_rejected(self):
        report = self.report()
        report["gguf"]["sha256"] = "0" * 64
        self.write_tar(report=report)
        with self.assertRaisesRegex(ValueError, "manifest fields disagree"):
            self.verify()

    def test_unpinned_base_rejected(self):
        self.write_tar(report=self.report(base_revision="a" * 40))
        with self.assertRaisesRegex(ValueError, "Wrong Qwen3 base"):
            self.verify()

    def test_report_without_successful_llama_smoke_rejected(self):
        self.write_tar(report=self.report(llama_cli_smoke={"exit_code": 1}))
        with self.assertRaisesRegex(ValueError, "smoke"):
            self.verify()

    def test_tar_path_traversal_rejected(self):
        item = tarfile.TarInfo("../file.txt")
        item.size = 1
        self.write_tar(extra=item)
        with self.assertRaisesRegex(ValueError, "Unexpected TAR member"):
            self.verify()

    def test_tar_symlink_rejected(self):
        item = tarfile.TarInfo("./" + GGUF_NAME)
        item.type = tarfile.SYMTYPE
        item.linkname = "/etc/passwd"
        self.write_tar(add_gguf=False, extra=item)
        with self.assertRaisesRegex(ValueError, "Nonregular"):
            self.verify()

    def test_missing_export_report_rejected(self):
        self.write_tar(add_report=False)
        with self.assertRaisesRegex(ValueError, "must contain"):
            self.verify()

    def test_existing_verified_model_is_not_overwritten(self):
        self.write_tar()
        (self.out / GGUF_NAME).write_bytes(b"KEEP")
        with self.assertRaises(FileExistsError):
            self.verify()
        self.assertEqual((self.out / GGUF_NAME).read_bytes(), b"KEEP")

    def test_wrong_expected_size_rejected(self):
        self.write_tar()
        with self.assertRaisesRegex(ValueError, "GGUF size mismatch"):
            verify_archive(self.archive, self.out, self.digest, len(self.payload) + 1)

    def test_absent_archive_rejected(self):
        with self.assertRaises(FileNotFoundError):
            self.verify()

    def test_bad_hash_argument_rejected(self):
        self.write_tar()
        with self.assertRaisesRegex(ValueError, "64 hex"):
            self.verify(sha="bad")


if __name__ == "__main__":
    unittest.main()
