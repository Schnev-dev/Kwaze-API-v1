from datetime import datetime

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.user import User

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from database import Base


class AuthIdentity(Base):
    __tablename__ = "auth_identities"

   
    __table_args__ = (
        UniqueConstraint(
            "issuer", "subject", 
            name="uq_auth_identity_issuer_subject"
        ),
    )
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False,
        index=True
    )

    provider: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    issuer: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    subject: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
   
    user: Mapped["User"] = relationship("User", back_populates="auth_identities")