# crud/user_crud.py
from sqlalchemy.orm import Session
from db import models
from schemas import category_schema, user_schema
from schemas import product_schema
from fastapi import UploadFile
import shutil
import os
from fastapi import HTTPException,Depends
from datetime import datetime, timedelta
import uuid
class DatabaseApi:
    def __init__(self, current_user):
        db, token_data, _ = current_user
        self.db: Session = db
        self.user = token_data  

#User CRUD

    def get_list_user(  self,
                    offset: int = None,
                    limit: int = None,
                    text_search:str=None,
    ):
        data=self.db.query(models.User)
        if text_search is not None:
            data = data.filter(models.User.username.ilike(f"%{text_search.lower()}%"))
        total = data.count()
        if offset != None and limit != None:
                data = data.offset(offset).limit(limit)
        data=data.all()
        rc = [
                {  
                    "id": str(record.id),
                    "username": record.username,                   
                }
                for record in data
            ]
        return rc, total
    
    def create_user(self, user: user_schema.UserCreate):
        # kiểm tra đã login
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")
        # kiểm tra username tồn tại
        existing = self.db.query(models.User).filter(models.User.username == user.username).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
        new_user = models.User( id=uuid.uuid4(), username=user.username,)
        new_user.set_password(user.password)
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user
    
    def get_user_info(self, offset: int = None, limit: int = None, text_search:str=None,):
        #kiểm tra đăng nhập
         if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")
         data=self.db.query(models.User)
         if text_search is not None:
            data = data.filter(models.User.username.ilike(f"%{text_search.lower()}%"))
            total = data.count()
         if offset != None and limit != None:
                data = data.offset(offset).limit(limit)
         data=data.all()
         rc = [
                {  
                    "id": str(record.id),
                    "username": record.username,
                    "password" : str(record.password)                  
                }
                for record in data
            ]
         return rc, total
    
    def update_user_by_id(
        self,
        user_id: uuid.UUID,
        user_update: user_schema.UserUpdate
    ):
        #kiểm tra đăng nhập
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")
        #lấy user theo ID
        db_user = self.db.query(models.User).filter(
            models.User.id == user_id
        ).first()

        if not db_user:
            raise HTTPException(status_code=404, detail="User not found")
        # update username
        if user_update.username:
            existing = self.db.query(models.User).filter(
                models.User.username == user_update.username,
                models.User.id != user_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Username already exists")
            db_user.username = user_update.username
        # update password
        if user_update.password:
            db_user.set_password(user_update.password)
        self.db.commit()
        self.db.refresh(db_user)
        return {
            "id": str(db_user.id),
            "username": db_user.username
        }
    
#Product CRUD

    def create_product(self, product: product_schema.ProductCreate):
        # kiểm tra đã login
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")
        # kiểm tra trùng id 
        existing_id = self.db.query(models.Product).filter(models.Product.id == product.id).first()
        if existing_id:
            raise HTTPException(status_code=400, detail="Product ID already exists")
        # kiểm tra tên product tồn tại
        existing = self.db.query(models.Product).filter(models.Product.name == product.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="This product already exists")
        # kiểm tra tên danh mục 
        category = self.db.query(models.Category).filter(models.Category.name == product.category_name ).first()
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        self.db.add(category)
        self.db.flush()

        new_product = models.Product(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        category=category )
    
        self.db.add(new_product)
        self.db.commit()
        self.db.refresh(new_product)
        return new_product
    
    def get_list_product( self,  offset: int = None,limit: int = None,text_search: str = None,):

        data = self.db.query(models.Product)
        if text_search is not None:
            data = data.filter(
                models.Product.name.ilike(f"%{text_search.lower()}%")
            )
        total = data.count()
        if offset is not None and limit is not None:
            data = data.offset(offset).limit(limit)
        data = data.all()
        rc = [
            {
                "id": record.id,
                "name": record.name,
                "description": record.description,
                "price": record.price,
                "category": {
                    "id": record.category.id,
                    "name": record.category.name
                } if record.category else None
            }
            for record in data
        ]

        return rc, total
    
    def update_product_by_id(self,product_id, product_update: product_schema.ProductUpdate ):
        # kiểm tra đăng nhập
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")
        # lấy product theo id
        db_product = self.db.query(models.Product).filter(
            models.Product.id == product_id
        ).first()
        if not db_product:
            raise HTTPException(status_code=404, detail="Product not found")
        # update name
        if product_update.name:
            existing = self.db.query(models.Product).filter(
                models.Product.name == product_update.name,
                models.Product.id != product_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Product name already exists")
            db_product.name = product_update.name
        # update description
        if product_update.description:
            db_product.description = product_update.description
        # update price
        if product_update.price is not None:
            db_product.price = product_update.price
        # update category theo name
        if product_update.category_name:
            category = self.db.query(models.Category).filter(
                models.Category.name == product_update.category_name
            ).first()
            if not category:
                raise HTTPException(status_code=404, detail="Category not found")
            db_product.category = category

        self.db.commit()
        self.db.refresh(db_product)

        return {
            "id": db_product.id,
            "name": db_product.name,
            "description": db_product.description,
            "price": db_product.price,
            "category": {
                "id": db_product.category.id,
                "name": db_product.category.name
            } if db_product.category else None
        }
    
    def delete_product_by_id(self, product_id):
        # kiểm tra đăng nhập
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        db_product = self.db.query(models.Product).filter(
            models.Product.id == product_id
        ).first()
        if not db_product:
            raise HTTPException(status_code=404, detail="Product not found")

        self.db.delete(db_product)
        self.db.commit()

        return {
            "message": "Product deleted successfully",
            "product_id": product_id
        }
# CATEGORY CRUD 

    def list_category(
        self,
        offset: int = None,
        limit: int = None,
        text_search: str = None
    ):
        data = self.db.query(models.Category)

        if text_search is not None:
            data = data.filter(models.Category.name.ilike(f"%{text_search.lower()}%"))

        total = data.count()

        if offset is not None and limit is not None:
            data = data.offset(offset).limit(limit)

        data = data.all()

        rc = [
            {
                "id": record.id,
                "name": record.name
            }
            for record in data
        ]
        return rc, total


    def create_category(self, category: category_schema.CategoryCreate):
        # kiểm tra đăng nhập
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        # kiểm tra trùng ID
        existing_id = self.db.query(models.Category).filter(
            models.Category.id == category.id
        ).first()
        if existing_id:
            raise HTTPException(status_code=400, detail="Category ID already exists")

        # kiểm tra trùng tên
        existing_name = self.db.query(models.Category).filter(
            models.Category.name == category.name
        ).first()
        if existing_name:
            raise HTTPException(status_code=400, detail="Category name already exists")

        new_category = models.Category(
            id=category.id,
            name=category.name
        )

        self.db.add(new_category)
        self.db.commit()
        self.db.refresh(new_category)
        return new_category

    def delete_category(self, category: category_schema.CategoryDelete):
        # kiểm tra đăng nhập
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        db_category = self.db.query(models.Category).filter(
            models.Category.id == category.id
        ).first()

        if not db_category:
            raise HTTPException(status_code=404, detail="Category not found")

        self.db.delete(db_category)
        self.db.commit()
        return {"message": "Delete category successfully"}
    
    def update_category(self, id:str,name:str):
        # kiểm tra đăng nhập
        if not self.user:
            raise HTTPException(status_code=401, detail="Not authenticated")

        db_category = self.db.query(models.Category).filter(
            models.Category.id == id
        ).first()

        if not db_category:
            raise HTTPException(status_code=404, detail="Category not found")

        if name:
            existing = self.db.query(models.Category).filter(
                models.Category.name == name,
                models.Category.id != id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Category name already exists")

            db_category.name = name
        self.db.commit()
        self.db.refresh(db_category)

        return {
            "id": db_category.id,
            "name": db_category.name
        }