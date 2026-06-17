"""Generate static JSON payloads for the Vite mini-site."""

from __future__ import annotations

import json
from pathlib import Path

from .io import (
    DEFAULT_DATA_DIR,
    REPO_ROOT,
    available_filters,
    conversion_report,
    flow_report,
    inequality_report,
    load_demo_data,
    ltv_report,
    overview_report,
    retention_report,
)


def build_payloads() -> dict[str, object]:
    """Build all payloads consumed by the static site."""
    bundle = load_demo_data(DEFAULT_DATA_DIR)
    filters = available_filters(bundle)
    segments = filters["segments"]
    base_kwargs = {"cohort": "all", "lookback_days": 120}

    return {
        "meta": {
            "segments": segments,
            "cohorts": filters["cohorts"],
            "resource_types": filters["resource_types"],
        },
        "overview": {
            segment: overview_report(bundle, segment=segment, **base_kwargs) for segment in segments
        },
        "conversions": {
            segment: conversion_report(bundle, segment=segment, **base_kwargs)
            for segment in segments
        },
        "retention": {
            segment: retention_report(bundle, segment=segment, **base_kwargs)
            for segment in segments
        },
        "ltv": {
            segment: ltv_report(bundle, segment=segment, **base_kwargs) for segment in segments
        },
        "inequality": {
            segment: inequality_report(bundle, segment=segment, **base_kwargs)
            for segment in segments
        },
        "flows": {
            segment: flow_report(bundle, segment=segment, **base_kwargs) for segment in segments
        },
    }


def write_payloads(output_dir: Path) -> None:
    """Write the site payloads to JSON files."""
    payloads = build_payloads()
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, value in payloads.items():
        target = output_dir / f"{key}.json"
        target.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    """CLI entrypoint."""
    output_dir = REPO_ROOT / "lab-site" / "public" / "generated"
    write_payloads(output_dir)
    print(f"Static payloads written to {output_dir}")


if __name__ == "__main__":
    main()
