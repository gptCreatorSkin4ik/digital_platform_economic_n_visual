"""Smoke test for demo data generation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from data.generate_demo_data import generate_demo_data


def test_demo_data_generation_writes_expected_files(tmp_path: Path) -> None:
    """The synthetic data generator should write all required CSVs and columns."""
    generate_demo_data(tmp_path, seed=11, n_users=50)

    users = pd.read_csv(tmp_path / "users.csv")
    events = pd.read_csv(tmp_path / "events.csv")
    purchases = pd.read_csv(tmp_path / "purchases.csv")
    flows = pd.read_csv(tmp_path / "economy_flows.csv")

    assert {"user_id", "install_date", "segment"}.issubset(users.columns)
    assert {"user_id", "ts", "event_name", "value"}.issubset(events.columns)
    assert {"user_id", "ts", "revenue"}.issubset(purchases.columns)
    assert {"ts", "source", "target", "amount", "resource_type"}.issubset(flows.columns)
    assert not users.empty
    assert not events.empty
    assert not flows.empty
