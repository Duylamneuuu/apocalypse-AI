"""W1.1 desktop launcher structural tests; never start cloud resources."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from argparse import Namespace

from web.launch import is_port_free, parser, run, sha256_file


class LocalWebLauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.model = self.root / "tiny.gguf"
        self.model.write_bytes(b"fixture-only-not-a-model")
        self.binary = self.root / "llama-server"
        self.binary.write_bytes(b"fake-binary")

    def args(self, expected=None):
        return Namespace(
            model=self.model,
            llama_server=self.binary,
            expected_sha256=expected or hashlib.sha256(self.model.read_bytes()).hexdigest(),
            ctx_size=2048,
            startup_timeout=10,
            log_dir=self.root / "logs",
        )

    def test_hash_stream_matches(self):
        self.assertEqual(sha256_file(self.model), hashlib.sha256(self.model.read_bytes()).hexdigest())

    def test_missing_model_fails_before_services(self):
        opts = self.args()
        opts.model = self.root / "missing.gguf"
        with self.assertRaises(FileNotFoundError):
            run(opts)

    def test_mismatch_hash_fails_before_services(self):
        with self.assertRaisesRegex(ValueError, "MODEL HASH MISMATCH"):
            run(self.args(expected="0" * 64))

    def test_invalid_context_fails(self):
        opts = self.args()
        opts.ctx_size = 99999
        with self.assertRaisesRegex(ValueError, "Context size"):
            run(opts)

    def test_fixed_loopback_port_check_is_valid(self):
        self.assertIsInstance(is_port_free(0), bool)

    def test_parser_requires_explicit_paths(self):
        with self.assertRaises(SystemExit):
            parser().parse_args([])


if __name__ == "__main__":
    unittest.main()
