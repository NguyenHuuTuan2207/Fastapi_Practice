from fastapi import Depends, HTTPException
from crud.crud import DatabaseApi
from db import models
from db.database import get_db
from schemas.product_schema import ProductCreate, ProductDelete, ProductUpdate
from setting.utils import get_current_user, get_offset_limit, get_pages_records
from sqlalchemy.orm import Session


def create_new_product(product: ProductCreate, current_user = Depends(get_current_user)):
    db = DatabaseApi(current_user)
    return db.create_product(product)

def get_list_product(
    text_search: str = None,
    db: Session = Depends(get_db),    
    offset_limit = Depends(get_offset_limit)
):
    offset,limit=offset_limit
    data = db.query(models.Product)
    if text_search:
        data = data.filter(models.Product.name.ilike(f"%{text_search}%"))
    total = data.count()
    if offset is not None and limit is not None:
        data = data.offset(offset).limit(limit)
    data = data.all()
    if not data:
        raise HTTPException(status_code=404, detail="No products found")
    return get_pages_records((data, total), offset_limit)

def update_product_by_id(
    data: ProductUpdate,
    current_user = Depends(get_current_user)
):
    db = DatabaseApi(current_user)
    return db.update_product_by_id(data.id, data)

def delete_product_by_id(
    data :ProductDelete,
    current_user = Depends(get_current_user)
):
    db = DatabaseApi(current_user)
    return db.delete_product_by_id(data.id)