"""SQLAlchemy ORM models — exists on each shard."""
from datetime import datetime, timezone
from sqlalchemy import BigInteger, Column, DateTime, Index, String, Text
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

class URL(Base):
    __tablename__ = "urls"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    short_code = Column(String(50), unique=True, nullable=False, index=True)
    original_url = Column(Text, nullable=False)
    custom_alias = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    click_count = Column(BigInteger, default=0, nullable=False)
    creator_ip = Column(String(45), nullable=True)

    __table_args__ = (
        Index("idx_urls_short_code", "short_code"),
        Index("idx_urls_expires_at", "expires_at"),
    )

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        now = datetime.now(timezone.utc)
        if self.expires_at.tzinfo is None:
            return datetime.now(timezone.utc).replace(tzinfo=None) > self.expires_at
        return now > self.expires_at

class ClickEvent(Base):
    __tablename__ = "click_events"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    short_code = Column(String(50), nullable=False, index=True)
    clicked_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    referrer = Column(Text, nullable=True)
    country = Column(String(10), nullable=True)
