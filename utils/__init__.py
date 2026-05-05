"""Utility functions."""

from typing import Any
import json


def sanitize_json(text: str) -> str:
    """Strip control chars from AI JSON output."""
    # Remove control characters except newlines and tabs
    return "".join(ch for ch in text if ord(ch) >= 32 or ch in "\n\t")


__all__ = ["sanitize_json"]