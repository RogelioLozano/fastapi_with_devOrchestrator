"""Handler functions for items business logic."""
from uuid import uuid4
from typing import Optional
from sqlalchemy.orm import Session
from app.schemas.item import Item, ItemCreate, ItemUpdate
from app.models import ItemModel


class ItemHandler:
    """Handles all item-related business logic with database operations."""

    def __init__(self, db: Session):
        """Initialize with a database session."""
        self.db = db

    def create_item(self, item: ItemCreate) -> Item:
        """Create a new item with a generated UUID in the database."""
        item_id = str(uuid4())
        db_item = ItemModel(
            id=item_id,
            name=item.name,
            price=item.price,
            is_offer=item.is_offer,
        )
        self.db.add(db_item)
        self.db.commit()
        self.db.refresh(db_item)
        return Item.model_validate(db_item)

    def get_item(self, item_id: str) -> Optional[Item]:
        """Get an item by ID from the database. Returns None if not found."""
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item_id).first()
        return Item.model_validate(db_item) if db_item else None

    def list_items(self) -> list[Item]:
        """Get all items from the database."""
        db_items = self.db.query(ItemModel).all()
        return [Item.model_validate(item) for item in db_items]

    def update_item(self, item_id: str, item: ItemUpdate) -> Optional[Item]:
        """Update an existing item in the database. Returns None if not found."""
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item_id).first()
        if not db_item:
            return None

        update_data = item.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_item, key, value)

        self.db.commit()
        self.db.refresh(db_item)
        return Item.model_validate(db_item)

    def delete_item(self, item_id: str) -> bool:
        """Delete an item from the database. Returns True if deleted, False if not found."""
        db_item = self.db.query(ItemModel).filter(ItemModel.id == item_id).first()
        if not db_item:
            return False

        self.db.delete(db_item)
        self.db.commit()
        return True

