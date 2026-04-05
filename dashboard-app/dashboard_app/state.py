"""Shared application state for the Dash dashboard."""

from __future__ import annotations

from pathlib import Path

from game_econ_lab.io import DEFAULT_DATA_DIR, DemoBundle, available_filters, load_demo_data

_DATA_FILES = ("users.csv", "events.csv", "purchases.csv", "economy_flows.csv")
_cached_bundle: DemoBundle | None = None
_cached_signature: tuple[int, ...] | None = None


def _file_signature(base_dir: Path = DEFAULT_DATA_DIR) -> tuple[int, ...]:
    """Build a lightweight file signature from mtimes."""
    return tuple(
        (base_dir / filename).stat().st_mtime_ns if (base_dir / filename).exists() else -1
        for filename in _DATA_FILES
    )


def get_bundle(force_reload: bool = False) -> DemoBundle:
    """Return a cached bundle that auto-reloads when demo CSV files change."""
    global _cached_bundle, _cached_signature

    if force_reload:
        _cached_bundle = None
        _cached_signature = None

    current_signature = _file_signature()
    if _cached_bundle is None or _cached_signature != current_signature:
        _cached_bundle = load_demo_data()
        _cached_signature = current_signature
    return _cached_bundle


FILTERS = available_filters(get_bundle())
