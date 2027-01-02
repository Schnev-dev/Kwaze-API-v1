from sqlalchemy import String, Integer, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

from typing import TYPE_CHECKING
from sqlalchemy.orm import relationship

if TYPE_CHECKING:
    from models.auth_identity import AuthIdentity


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint("age >= 18", name="ck_users_age_min"),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    name: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )

    age: Mapped[int | None] = mapped_column(Integer, nullable=True)

    bio: Mapped[str | None] = mapped_column(String(500), nullable=True)

    password_hash: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    role: Mapped[str] = mapped_column(
        String(20), default="user", nullable=False
    )

    auth_identities: Mapped[list["AuthIdentity"]] = relationship(
        "AuthIdentity", 
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True
    )