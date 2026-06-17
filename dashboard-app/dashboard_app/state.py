"""Shared application state for the Dash dashboard."""

from __future__ import annotations

from game_econ_lab.io import available_filters, load_demo_data

BUNDLE = load_demo_data()
FILTERS = available_filters(BUNDLE)
