#!/usr/bin/env python3
"""Compatibility entry point for the Arabic narration source validator."""

import subprocess
import sys
from pathlib import Path


def main():
    compiler = Path(__file__).with_name("compile-arabic-narration.py")
    return subprocess.call([sys.executable, str(compiler), "--check", *sys.argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
