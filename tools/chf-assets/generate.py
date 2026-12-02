#!/usr/bin/env python3
"""Regenerate the CHF subset of the original cash artwork. SPDX-License-Identifier: CC0-1.0"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'currency-art'))
from generate import generate

if __name__ == '__main__':
    generate('chf')
