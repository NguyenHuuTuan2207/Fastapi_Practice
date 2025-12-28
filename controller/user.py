
from uuid import UUID
from fastapi import HTTPException,Depends
from sqlalchemy.orm import Session
from crud import crud
from db import models
from schemas.user_schema import LoginRequest,LoginResponse,UserCreate,UserBase, UserUpdate
from setting.utils import get_offset_limit,get_pages_records,get_current_user
from db.database import get_db
from crud.crud import DatabaseApi
from db.models import User
from setting.utils import create_access_token, create_refresh_token
from passlib.hash import bcrypt

def login_user(data: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not user.verify_password(data.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    token_data = {"user_id": str(user.id), "username": user.username}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return LoginResponse(access_token=access_token, refresh_token=refresh_token)

def create_new_admin(user: UserCreate, current_user = Depends(get_current_user)):
    db = DatabaseApi(current_user)
    return db.create_user(user)

def get_list_user(text_search:str=None,db: Session = Depends(get_db), offset_limit=Depends(get_offset_limit)):
    offset,limit=offset_limit
    data = db.query(models.User)
    if text_search:
        data = data.filter(models.User.username.ilike(f"%{text_search}%"))
    total = data.count()
    if offset is not None and limit is not None:
        data = data.offset(offset).limit(limit)
    data = data.all()
    if not data:
        raise HTTPException(status_code=404, detail="No users found")
    return get_pages_records((data, total), offset_limit)

def get_user_info(text_search:str=None,current_user = Depends(get_current_user), offset_limit=Depends(get_offset_limit)):
    db = DatabaseApi(current_user)
    offset,limit=offset_limit
    data, total = db.get_user_info(offset,limit,text_search)
    if not data:
        raise HTTPException(status_code=404, detail="No users found")
    data=data, total
    return get_pages_records(data,offset_limit)

def update_user_by_id(
    data: UserUpdate,
    current_user = Depends(get_current_user)
):
    db = DatabaseApi(current_user)
    return db.update_user_by_id(data.id, data)


