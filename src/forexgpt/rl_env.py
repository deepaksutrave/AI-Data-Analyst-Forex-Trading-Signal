"""Custom FX trading environment.

If Gymnasium is installed this class behaves like a normal gym.Env. In a
minimal environment it still works as a plain Python simulator for smoke tests
and teaching.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

try:  # pragma: no cover - optional runtime dependency
    import gymnasium as gym
    from gymnasium import spaces
except Exception:  # pragma: no cover - optional runtime dependency
    gym = None
    spaces = None


class _BaseEnv(gym.Env if gym else object):  # type: ignore[name-defined]
    pass


@dataclass
class ForexEnvConfig:
    """Environment settings."""

    window_size: int = 20
    initial_balance: float = 100_000.0
    transaction_cost: float = 0.00002
    drawdown_penalty: float = 0.10


class ForexTradingEnv(_BaseEnv):
    """Single-pair trading environment with actions HOLD, BUY, SELL."""

    metadata = {"render_modes": ["human"]}

    def __init__(
        self,
        df: pd.DataFrame,
        feature_columns: list[str],
        config: ForexEnvConfig | None = None,
    ) -> None:
        super().__init__()
        self.df = df.reset_index(drop=True).copy()
        self.feature_columns = feature_columns
        self.config = config or ForexEnvConfig()
        self.current_step = self.config.window_size
        self.balance = self.config.initial_balance
        self.position = 0
        self.equity_peak = self.config.initial_balance
        self.done = False

        if spaces is not None:
            self.action_space = spaces.Discrete(3)
            self.observation_space = spaces.Box(
                low=-np.inf,
                high=np.inf,
                shape=(self.config.window_size, len(self.feature_columns) + 4),
                dtype=np.float32,
            )

    def _observation(self) -> np.ndarray:
        start = self.current_step - self.config.window_size
        market = self.df.loc[start : self.current_step - 1, self.feature_columns].fillna(0.0)
        extra = np.tile(
            np.array(
                [
                    self.position,
                    self.balance / self.config.initial_balance - 1,
                    self.equity_peak / self.config.initial_balance - 1,
                    self.current_drawdown(),
                ],
                dtype=np.float32,
            ),
            (len(market), 1),
        )
        return np.hstack([market.to_numpy(dtype=np.float32), extra])

    def current_drawdown(self) -> float:
        """Current drawdown as a negative percentage."""

        if not self.equity_peak:
            return 0.0
        return min(0.0, self.balance / self.equity_peak - 1)

    def reset(self, *, seed: int | None = None, options: dict | None = None):  # noqa: D401
        """Reset the episode."""

        if gym is not None:
            super().reset(seed=seed)
        self.current_step = self.config.window_size
        self.balance = self.config.initial_balance
        self.position = 0
        self.equity_peak = self.config.initial_balance
        self.done = False
        obs = self._observation()
        return (obs, {}) if gym is not None else obs

    def step(self, action: int):
        """Advance the environment one bar."""

        if self.done:
            raise RuntimeError("Episode is done. Call reset() before step().")

        action_position = {0: 0, 1: 1, 2: -1}.get(int(action), 0)
        previous_close = float(self.df.loc[self.current_step - 1, "Close"])
        current_close = float(self.df.loc[self.current_step, "Close"])
        raw_return = current_close / previous_close - 1
        turnover_cost = abs(action_position - self.position) * self.config.transaction_cost
        pnl_return = action_position * raw_return - turnover_cost
        self.balance *= 1 + pnl_return
        self.position = action_position
        self.equity_peak = max(self.equity_peak, self.balance)
        drawdown = abs(self.current_drawdown())
        reward = pnl_return * 10_000 - self.config.drawdown_penalty * drawdown * 100

        self.current_step += 1
        self.done = self.current_step >= len(self.df) - 1
        obs = self._observation() if not self.done else np.zeros_like(self._observation())
        info = {
            "balance": self.balance,
            "position": self.position,
            "raw_return": raw_return,
            "pnl_return": pnl_return,
            "drawdown": drawdown,
        }
        if gym is not None:
            return obs, float(reward), self.done, False, info
        return obs, float(reward), self.done, info


def heuristic_policy(row: pd.Series) -> int:
    """Simple TA policy for demonstrating the RL action space."""

    score = float(row.get("TechnicalScore", 0.0))
    if score > 0.2:
        return 1
    if score < -0.2:
        return 2
    return 0

