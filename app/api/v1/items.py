"""Items API endpoints."""
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.schemas.item import Item, ItemCreate, ItemUpdate
from app.handlers import ItemHandler
from app.database import get_db

router = APIRouter(prefix="/items", tags=["items"])


def get_item_handler(db: Session = Depends(get_db)) -> ItemHandler:
    """Dependency to get the item handler with a database session."""
    return ItemHandler(db)


@router.post("/", response_model=Item, status_code=201)
def create_item(item: ItemCreate, handler: ItemHandler = Depends(get_item_handler)) -> Item:
    """Create a new item."""
    return handler.create_item(item)


@router.get("/", response_model=List[Item])
def list_items(handler: ItemHandler = Depends(get_item_handler)) -> List[Item]:
    """Get all items stored in the database."""
    return handler.list_items()


@router.get("/{item_id}", response_model=Item)
def get_item(item_id: str, handler: ItemHandler = Depends(get_item_handler)) -> Item:
    """Get a specific item by ID."""
    item = handler.get_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.put("/{item_id}", response_model=Item)
def update_item(
    item_id: str, item: ItemUpdate, handler: ItemHandler = Depends(get_item_handler)
) -> Item:
    """Update an existing item."""
    updated_item = handler.update_item(item_id, item)
    if updated_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return updated_item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: str, handler: ItemHandler = Depends(get_item_handler)) -> None:
    """Delete an item."""
    deleted = handler.delete_item(item_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Item not found")
