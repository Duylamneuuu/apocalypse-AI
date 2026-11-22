#!/usr/bin/env python3
"""M2.4-LITE English ordinary-only follow-up. Not a translation-system test."""
from __future__ import annotations

from pathlib import Path
import os
import sys

EN_SHA = "3f228699ebffd27d7d66b59843189a7a49aa9001f601d3fcbde47ebca10a4b42"


def main() -> int:
    import lite_cpu
    import controlled_eval
    from paired_cpu import validate_input

    path=Path("/opt/ml/input/data/code/ordinary_english.jsonl")
    if os.environ.get("LASTSIGNAL_ORDINARY_SHA256") != EN_SHA:
        raise ValueError("English scope not authorized by frozen manifest")
    validate_input(path.read_bytes(), EN_SHA)
    # Reuse the exact paired harness, substituting only frozen English inputs
    # and one output-language word. Same CPU, model hashes and decoding.
    if controlled_eval.BASE_SYSTEM.count("Vietnamese") != 1:
        raise ValueError("Unexpected research prompt")
    controlled_eval.BASE_SYSTEM = controlled_eval.BASE_SYSTEM.replace("Vietnamese", "English")
    lite_cpu.INPUT = path
    lite_cpu.FROZEN_SHA = EN_SHA
    return lite_cpu.main()


if __name__=="__main__":
    sys.exit(main())
