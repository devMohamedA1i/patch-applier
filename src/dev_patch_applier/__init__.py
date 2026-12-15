"""Unified diff parsing and application."""

from .core import apply_hunks, apply_patch_text, dry_run, parse_patch

__version__ = "0.1.0"
__all__ = ["apply_hunks", "apply_patch_text", "dry_run", "parse_patch"]
