import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    display_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    dob: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    disability_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    ) #Muscular Dystrophy, Charcot-Marie-Tooth Disease, Cerebral Palsy, Spinal Muscular Atrophy

    profession: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    ) # Working Professional, Student, Retired, Unemployed, Other

    mobility_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    assistive_device: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    accessibility_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    routine_description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="profile",
    )