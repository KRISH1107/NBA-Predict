from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.player import Player


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[str] = mapped_column(String(8), primary_key=True)
    abbr: Mapped[str] = mapped_column(String(4), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    conference: Mapped[str] = mapped_column(String(8), nullable=False)

    players: Mapped[list[Player]] = relationship(
        back_populates="team", cascade="all, delete-orphan"
    )
