"""Economy flow helpers."""

from __future__ import annotations

import pandas as pd


def prepare_sankey_links(
    flows: pd.DataFrame,
    resource_type: str | None = None,
    segment: str | None = None,
) -> dict[str, list]:
    """Aggregate flow records into a Sankey-friendly structure."""
    frame = flows.copy()
    if resource_type and resource_type != "all":
        frame = frame[frame["resource_type"] == resource_type]
    if segment and segment != "all" and "segment" in frame.columns:
        frame = frame[frame["segment"] == segment]

    grouped = (
        frame.groupby(["source", "target"], as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )

    if grouped.empty:
        return {"nodes": [], "source": [], "target": [], "value": [], "label": []}

    nodes = pd.Index(pd.concat([grouped["source"], grouped["target"]]).unique())
    node_map = {node: index for index, node in enumerate(nodes)}

    return {
        "nodes": nodes.tolist(),
        "source": grouped["source"].map(node_map).astype(int).tolist(),
        "target": grouped["target"].map(node_map).astype(int).tolist(),
        "value": grouped["amount"].astype(float).tolist(),
        "label": [
            f"{src} -> {dst}" for src, dst in zip(grouped["source"], grouped["target"], strict=True)
        ],
    }
