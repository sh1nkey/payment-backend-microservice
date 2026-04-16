from datetime import datetime
from decimal import Decimal
from enum import StrEnum, unique
from typing import Any
from uuid import uuid4

from sqlalchemy import CheckConstraint, String, DateTime, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from src.domain.value_obj import (
    CurrencyEnum,
    IdempotencyKey,
    PaymentId,
    PaymentStatusEnum,
    WebHookUrlStr,
)
from src.infra.db.sessionmaker import Base
from sqlalchemy.dialects.postgresql import JSONB


class PaymentModel(Base):
    __tablename__: str = "payments"

    payment_id: Mapped[PaymentId] = mapped_column(
        default=uuid4,
        primary_key=True,
        index=True,
        unique=True,
    )
    idempotency_key: Mapped[IdempotencyKey] = mapped_column(
        unique=True, index=True, nullable=False
    )

    sum: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[CurrencyEnum] = mapped_column(nullable=False)
    status: Mapped[PaymentStatusEnum] = mapped_column(
        nullable=False, default=PaymentStatusEnum.PENDING
    )
    description: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )
    webhook_url: Mapped[WebHookUrlStr] = mapped_column(
        String(500),
        nullable=False,
    )
    meta: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        server_default=func.now(),
        nullable=False,
    )
    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            """
            (processed_at IS NOT NULL) = (status != 'PENDING')
            """,
            name="ck_payment_processed_at_status_consistency",
        ),
    )


@unique
class OutboxStatusEnum(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    FAILED = "failed"


class OutboxModel(Base):
    __tablename__: str = "outbox"

    idempotency_key: Mapped[IdempotencyKey] = mapped_column(
        primary_key=True,
        index=True,
    )

    destination: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    data: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    status: Mapped[OutboxStatusEnum] = mapped_column(
        nullable=False, default=PaymentStatusEnum.PENDING
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        server_default=func.now(),
        nullable=False,
    )
    taken_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
