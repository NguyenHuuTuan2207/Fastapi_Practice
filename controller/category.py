from fastapi import Depends, HTTPException
from crud.crud import DatabaseApi
from db import models
from db.database import get_db
from schemas.category_schema import ( CategoryCreate,CategoryUpdate,CategoryDelete)
from setting.utils import get_current_user, get_offset_limit, get_pages_records
from sqlalchemy.orm import Session

def get_list_category(
     text_search: str = None,
    db: Session = Depends(get_db),    
    offset_limit = Depends(get_offset_limit)
):
    offset,limit=offset_limit
    data = db.query(models.Category)
    if text_search:
        data = data.filter(models.Category.name.ilike(f"%{text_search}%"))
    total = data.count()
    if offset is not None and limit is not None:
        data = data.offset(offset).limit(limit)
    data = data.all()
    if not data:
        raise HTTPException(status_code=404, detail="No products found")
    return get_pages_records((data, total), offset_limit)


def create_new_category(
    data: CategoryCreate,
    current_user = Depends(get_current_user)
):
    db = DatabaseApi(current_user)
    return db.create_category(data)


def update_category(
    data: CategoryUpdate,
    current_user = Depends(get_current_user)
):
    db = DatabaseApi(current_user)
    return db.update_category(
        id=data.id,
        name=data.name
    )


def delete_category(
    data: CategoryDelete,
    current_user = Depends(get_current_user)
):
    db = DatabaseApi(current_user)
    return db.delete_category(data)
