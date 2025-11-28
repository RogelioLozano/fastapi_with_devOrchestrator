"""Item schemas for request/response validation."""
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class ItemCreate(BaseModel):
    """Schema for creating items (no id field)."""

    name: str = Field(..., min_length=1, max_length=100)
    price: Optional[float] = Field(0.0, ge=0)
    is_offer: Optional[bool] = None


class ItemUpdate(BaseModel):
    """Schema for updating items."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = Field(None, ge=0)
    is_offer: Optional[bool] = None


class Item(ItemCreate):
    """Schema for items with id (used in responses)."""

    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., description="Unique identifier")
