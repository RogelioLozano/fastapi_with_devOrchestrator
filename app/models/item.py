"""Database models for items."""
from sqlalchemy import Column, String, Float, Boolean
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class ItemModel(Base):
    """Database model for items."""

    __tablename__ = "items"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False, index=True)
    price = Column(Float, default=0.0)
    is_offer = Column(Boolean, nullable=True)

    def __repr__(self) -> str:
        """String representation of ItemModel."""
        return f"<ItemModel(id={self.id}, name={self.name}, price={self.price})>"
