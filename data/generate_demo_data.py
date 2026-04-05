"""Synthetic demo dataset generator for the Game Economy Lab."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEGMENT_WEIGHTS = {
    "casual": 0.58,
    "midcore": 0.30,
    "whale": 0.12,
}

SESSION_CONFIG = {
    "casual": {"base": 0.64, "decay": 0.17},
    "midcore": {"base": 0.74, "decay": 0.11},
    "whale": {"base": 0.82, "decay": 0.07},
}

CONVERSION_CONFIG = {
    "casual": {"A": 0.06, "B": 0.08},
    "midcore": {"A": 0.11, "B": 0.14},
    "whale": {"A": 0.20, "B": 0.24},
}

PURCHASE_CONFIG = {
    "casual": {"mean": 0.7, "sigma": 0.55, "extra_buys": 0.12},
    "midcore": {"mean": 1.15, "sigma": 0.65, "extra_buys": 0.22},
    "whale": {"mean": 1.8, "sigma": 0.9, "extra_buys": 0.48},
}

REWARD_SCHEMES = {
    "gold": [("Quest Tap", "Wallet"), ("Battle Tap", "Wallet"), ("Wallet", "Upgrade Sink")],
    "gems": [("Daily Bonus Tap", "Wallet"), ("Offer Tap", "Wallet"), ("Wallet", "Gacha Sink")],
    "energy": [("Regen Tap", "Wallet"), ("Wallet", "Raid Sink")],
}


def bounded_probability(probability: float) -> float:
    """Clamp a floating probability to a safe range."""
    return float(min(max(probability, 0.0), 0.98))


def random_timestamp(
    base_date: pd.Timestamp, rng: np.random.Generator, hour_offset: int
) -> pd.Timestamp:
    """Create a timestamp with some intra-day variation."""
    return (
        base_date + pd.Timedelta(hours=hour_offset) + pd.Timedelta(minutes=int(rng.integers(0, 60)))
    )


def build_user_table(
    rng: np.random.Generator, n_users: int, analysis_end: pd.Timestamp
) -> pd.DataFrame:
    """Create the users dimension table."""
    install_start = analysis_end - pd.Timedelta(days=120)
    install_end = analysis_end - pd.Timedelta(days=35)
    install_span = (install_end - install_start).days
    segments = rng.choice(
        list(SEGMENT_WEIGHTS.keys()), size=n_users, p=list(SEGMENT_WEIGHTS.values())
    )
    install_offsets = rng.integers(0, install_span + 1, size=n_users)
    install_dates = install_start + pd.to_timedelta(install_offsets, unit="D")
    return pd.DataFrame(
        {
            "user_id": np.arange(1, n_users + 1, dtype=int),
            "install_date": install_dates.normalize(),
            "segment": segments,
        }
    ).sort_values("install_date")


def generate_demo_data(
    output_dir: Path,
    seed: int = 42,
    n_users: int = 2400,
) -> dict[str, pd.DataFrame]:
    """Generate the full synthetic dataset."""
    rng = np.random.default_rng(seed)
    analysis_end = pd.Timestamp("2026-03-31")
    users = build_user_table(rng, n_users=n_users, analysis_end=analysis_end)

    events_rows: list[dict[str, object]] = []
    purchases_rows: list[dict[str, object]] = []
    flows_rows: list[dict[str, object]] = []

    for user in users.itertuples(index=False):
        variant = "B" if rng.random() < 0.5 else "A"
        install_date = pd.Timestamp(user.install_date)
        segment = str(user.segment)
        horizon_days = int((analysis_end - install_date).days)

        events_rows.append(
            {
                "user_id": user.user_id,
                "ts": random_timestamp(install_date, rng, 9),
                "event_name": f"exp_assignment_{variant}",
                "value": 1.0,
            }
        )
        events_rows.append(
            {
                "user_id": user.user_id,
                "ts": random_timestamp(install_date, rng, 10),
                "event_name": "session_start",
                "value": 1.0,
            }
        )

        if rng.random() < 0.9:
            events_rows.append(
                {
                    "user_id": user.user_id,
                    "ts": random_timestamp(install_date, rng, 11),
                    "event_name": "tutorial_complete",
                    "value": 1.0,
                }
            )

        active_days = [0]
        for day in range(1, horizon_days + 1):
            config = SESSION_CONFIG[segment]
            day_probability = config["base"] * np.exp(-config["decay"] * day)
            day_probability += 0.06 if day in (1, 7, 30) else 0.0
            if rng.random() < bounded_probability(day_probability):
                active_days.append(day)
            elif day > 14 and rng.random() < 0.55:
                break

        converted = False
        purchase_days: list[int] = []
        for day in active_days:
            day_date = install_date + pd.Timedelta(days=int(day))
            if day > 0:
                events_rows.append(
                    {
                        "user_id": user.user_id,
                        "ts": random_timestamp(day_date, rng, 18),
                        "event_name": "session_start",
                        "value": 1.0,
                    }
                )

            battle_wins = int(rng.integers(0, 4 if segment == "casual" else 6))
            for _ in range(battle_wins):
                events_rows.append(
                    {
                        "user_id": user.user_id,
                        "ts": random_timestamp(day_date, rng, 19),
                        "event_name": "battle_win",
                        "value": float(rng.integers(1, 4)),
                    }
                )

            if rng.random() < 0.4 + 0.1 * (variant == "B"):
                events_rows.append(
                    {
                        "user_id": user.user_id,
                        "ts": random_timestamp(day_date, rng, 20),
                        "event_name": "offer_view",
                        "value": 1.0,
                    }
                )

            if (not converted) and day <= 10:
                conversion_probability = CONVERSION_CONFIG[segment][variant] * np.exp(-0.12 * day)
                if rng.random() < bounded_probability(conversion_probability):
                    converted = True
                    events_rows.append(
                        {
                            "user_id": user.user_id,
                            "ts": random_timestamp(day_date, rng, 21),
                            "event_name": "conversion_event",
                            "value": 1.0,
                        }
                    )
                    purchase_days.append(day)

            if converted and rng.random() < PURCHASE_CONFIG[segment]["extra_buys"]:
                purchase_days.append(day)

            flow_multipliers = {"casual": 1.0, "midcore": 1.35, "whale": 2.4}
            multiplier = flow_multipliers[segment]
            for resource_type, routes in REWARD_SCHEMES.items():
                for source, target in routes:
                    if source == "Wallet":
                        amount = float(rng.gamma(shape=2.1, scale=12.0 * multiplier))
                    else:
                        amount = float(rng.gamma(shape=2.5, scale=9.0 * multiplier))
                    flows_rows.append(
                        {
                            "user_id": user.user_id,
                            "segment": segment,
                            "ts": random_timestamp(day_date, rng, 16),
                            "source": source,
                            "target": target,
                            "amount": round(amount, 2),
                            "resource_type": resource_type,
                        }
                    )

        if converted:
            for purchase_day in sorted(set(purchase_days)):
                if purchase_day not in active_days:
                    continue
                purchase_date = install_date + pd.Timedelta(days=int(purchase_day))
                spend = rng.lognormal(
                    mean=PURCHASE_CONFIG[segment]["mean"],
                    sigma=PURCHASE_CONFIG[segment]["sigma"],
                )
                if segment == "whale" and rng.random() < 0.22:
                    spend *= rng.uniform(2.5, 5.0)
                purchases_rows.append(
                    {
                        "user_id": user.user_id,
                        "ts": random_timestamp(purchase_date, rng, 21),
                        "revenue": round(float(spend), 2),
                    }
                )

    events = (
        pd.DataFrame(events_rows)
        .sort_values(["user_id", "ts", "event_name"])
        .reset_index(drop=True)
    )
    purchases = (
        pd.DataFrame(purchases_rows).sort_values(["user_id", "ts"]).reset_index(drop=True)
        if purchases_rows
        else pd.DataFrame(columns=["user_id", "ts", "revenue"])
    )
    flows = pd.DataFrame(flows_rows).sort_values(["user_id", "ts"]).reset_index(drop=True)

    output_dir.mkdir(parents=True, exist_ok=True)
    users.to_csv(output_dir / "users.csv", index=False)
    events.to_csv(output_dir / "events.csv", index=False)
    purchases.to_csv(output_dir / "purchases.csv", index=False)
    flows.to_csv(output_dir / "economy_flows.csv", index=False)

    return {
        "users": users,
        "events": events,
        "purchases": purchases,
        "economy_flows": flows,
    }


def main(output_dir: Path | None = None) -> None:
    """CLI entrypoint."""
    target_dir = output_dir or Path(__file__).resolve().parent / "demo"
    generate_demo_data(output_dir=target_dir)
    print(f"Synthetic demo data written to {target_dir}")


if __name__ == "__main__":
    main()
