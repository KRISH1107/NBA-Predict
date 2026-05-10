"""initial schema: teams, players, games

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-16 00:00:00

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "teams",
        sa.Column("id", sa.String(length=8), primary_key=True),
        sa.Column("abbr", sa.String(length=4), nullable=False, unique=True),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("conference", sa.String(length=8), nullable=False),
    )

    op.create_table(
        "players",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column(
            "team_id",
            sa.String(length=8),
            sa.ForeignKey("teams.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("position", sa.String(length=4), nullable=False),
    )
    op.create_index("ix_players_team_id", "players", ["team_id"])

    op.create_table(
        "games",
        sa.Column("id", sa.String(length=16), primary_key=True),
        sa.Column(
            "home_team_id",
            sa.String(length=8),
            sa.ForeignKey("teams.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "away_team_id",
            sa.String(length=8),
            sa.ForeignKey("teams.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("tipoff_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.String(length=16),
            nullable=False,
            server_default=sa.text("'scheduled'"),
        ),
    )
    op.create_index("ix_games_home_team_id", "games", ["home_team_id"])
    op.create_index("ix_games_away_team_id", "games", ["away_team_id"])
    op.create_index("ix_games_tipoff_at", "games", ["tipoff_at"])


def downgrade() -> None:
    op.drop_index("ix_games_tipoff_at", table_name="games")
    op.drop_index("ix_games_away_team_id", table_name="games")
    op.drop_index("ix_games_home_team_id", table_name="games")
    op.drop_table("games")

    op.drop_index("ix_players_team_id", table_name="players")
    op.drop_table("players")

    op.drop_table("teams")
