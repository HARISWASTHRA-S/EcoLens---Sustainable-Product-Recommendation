"""Shared barcode normalization helpers for EcoLens."""

from __future__ import annotations

import re
from typing import Any


BARCODE_PATTERN = re.compile(r"\d{8,14}")


def normalize_barcode(barcode: Any) -> str:
    """Normalize barcode input without changing digit order or leading zeroes."""
    if barcode is None:
        return ""

    value = str(barcode)
    value = re.sub(r"\s+", "", value)
    return value.strip()


def _calculate_check_digit(barcode: str) -> int:
    """Calculate the expected check digit for EAN/UPC-style numeric barcodes."""
    digits = barcode.strip()
    if len(digits) < 2:
        return 0

    body = digits[:-1]
    total = 0
    for index, digit in enumerate(reversed(body)):
        weight = 3 if index % 2 == 0 else 1
        total += int(digit) * weight

    return (10 - (total % 10)) % 10


def has_valid_barcode_checksum(barcode: Any) -> bool:
    """Validate the standard numeric barcode checksum while preserving leading zeroes."""
    value = normalize_barcode(barcode)
    if not value or not BARCODE_PATTERN.fullmatch(value):
        return False
    if len(value) < 2:
        return False

    try:
        actual = int(value[-1])
    except ValueError:
        return False

    return actual == _calculate_check_digit(value)


def is_valid_barcode(barcode: Any) -> bool:
    """Validate barcode format and checksum after normalization."""
    value = normalize_barcode(barcode)
    if not value or not BARCODE_PATTERN.fullmatch(value):
        return False
    return has_valid_barcode_checksum(value)