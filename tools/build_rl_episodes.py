from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKTEST = PROJECT_ROOT / "data" / "processed" / "backtest_equity_curve.csv"
OUTPUT = PROJECT_ROOT / "data" / "processed" / "rl_episodes.csv"


def main() -> None:
    frame = pd.read_csv(BACKTEST, parse_dates=["DateTime"])
    episode_size = 25
    rows = []
    for episode_id, start in enumerate(range(0, len(frame), episode_size), 1):
        episode = frame.iloc[start : start + episode_size]
        if episode.empty:
            continue
        rows.append(
            {
                "EpisodeID": episode_id,
                "EpisodeReward": float(episode["StrategyReturn"].sum()),
                "EpisodePnL": float(episode["Equity"].iloc[-1] - episode["Equity"].iloc[0]),
                "MaxDrawdown": float(episode["Drawdown"].min()),
            }
        )
    pd.DataFrame(rows).to_csv(OUTPUT, index=False)
    print(f"Wrote {len(rows)} derived evaluation episodes to {OUTPUT}")


if __name__ == "__main__":
    main()
