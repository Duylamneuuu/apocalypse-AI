"""No-torch tests for standalone model release tooling (no AWS/GPU)."""
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from model.export_adapter import build_parser, run


class ExportAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def archive(self, config=None, include_weights=True, symlink=False):
        config = config or {"peft_type": "LORA", "base_model_name_or_path": "Qwen/Qwen3-0.6B", "r": 8}
        path = self.root / "model.tar.gz"
        with tarfile.open(path, "w:gz") as tar:
            data = json.dumps(config).encode()
            item = tarfile.TarInfo("./adapter_config.json")
            item.size = len(data)
            tar.addfile(item, io.BytesIO(data))
            if include_weights:
                item = tarfile.TarInfo("./adapter_model.safetensors")
                if symlink:
                    item.type = tarfile.SYMTYPE
                    item.linkname = "../bad"
                    tar.addfile(item)
                else:
                    weights = b"FAKE_SAFETENSORS_FOR_METADATA_ONLY"
                    item.size = len(weights)
                    tar.addfile(item, io.BytesIO(weights))
        return path

    def args(self, archive, output=None, *extra):
        return build_parser().parse_args([
            "--adapter-archive", str(archive),
            "--output-dir", str(output or self.root / "out"),
            "--verify-only", *extra,
        ])

    def test_verify_only_no_ml_dependency(self):
        result = run(self.args(self.archive()))
        self.assertEqual(result["base_model"], "Qwen/Qwen3-0.6B")
        self.assertIn("adapter_model.safetensors", result["files"])
        self.assertTrue((self.root / "out" / "manifest.json").is_file())

    def test_bad_base_rejected(self):
        file = self.archive({"peft_type": "LORA", "base_model_name_or_path": "Other/Model"})
        with self.assertRaisesRegex(ValueError, "Qwen"):
            run(self.args(file))

    def test_missing_weights_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            run(self.args(self.archive(include_weights=False)))

    def test_symlink_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            run(self.args(self.archive(symlink=True)))

    def test_reject_existing_target_directory(self):
        path = self.root / "already"
        path.mkdir()
        with self.assertRaisesRegex(ValueError, "already exists"):
            run(self.args(self.archive(), path))

    def test_quantizer_requires_converter(self):
        args = self.args(self.archive(), None, "--quantizer", "/usr/bin/true")
        with self.assertRaisesRegex(ValueError, "needs"):
            run(args)


if __name__ == "__main__":
    unittest.main()
