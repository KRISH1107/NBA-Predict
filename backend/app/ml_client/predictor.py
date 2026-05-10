"""Mock predictor used until the real ML pipeline lands in `ml/`.

Everything here is deterministic: the same matchup will always produce the
same numbers. That keeps the UI stable across reloads and makes it easy to
swap in a real model later behind the same interface.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


MODEL_VERSION = "mock-v0.1"


@dataclass(frozen=True)
class WinProbability:
    home_team_id: str
    away_team_id: str
    home_win_prob: float
    away_win_prob: float
    projected_spread: float
    projected_total: float
    model_version: str


@dataclass(frozen=True)
class PlayerProjection:
    player_id: str
    points: float
    rebounds: float
    assists: float
    model_version: str


def _seeded_unit(*parts: str) -> float:
    """Deterministic float in [0, 1) from the given string parts."""
    digest = hashlib.sha256("|".join(parts).encode()).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


class MockPredictor:
    """Stand-in for the real XGBoost / sklearn predictor.

    Intentionally simple: a tiny baseline + a seeded perturbation based on
    team/player ids. Swap for a real model later by implementing the same
    two methods.
    """

    version: str = MODEL_VERSION

    def win_probability(self, home_team_id: str, away_team_id: str) -> WinProbability:
        noise = _seeded_unit(home_team_id, away_team_id)
        home_edge = 0.035  # homecourt baseline
        home_prob = max(0.25, min(0.80, 0.5 + home_edge + (noise - 0.5) * 0.4))
        away_prob = 1.0 - home_prob

        spread = round((home_prob - 0.5) * 22, 1)
        total = round(215 + (_seeded_unit(home_team_id, away_team_id, "tot") - 0.5) * 20, 1)

        return WinProbability(
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            home_win_prob=round(home_prob, 3),
            away_win_prob=round(away_prob, 3),
            projected_spread=spread,
            projected_total=total,
            model_version=self.version,
        )

    def player_projection(self, player_id: str) -> PlayerProjection:
        pts = 8 + _seeded_unit(player_id, "pts") * 25
        reb = 2 + _seeded_unit(player_id, "reb") * 10
        ast = 1 + _seeded_unit(player_id, "ast") * 9
        return PlayerProjection(
            player_id=player_id,
            points=round(pts, 1),
            rebounds=round(reb, 1),
            assists=round(ast, 1),
            model_version=self.version,
        )


predictor = MockPredictor()
