from fastapi import APIRouter, Depends
from controller import user
from sqlalchemy.orm import Session
from db.database import get_db
from schemas.product_schema import ProductCreate, ProductDelete, ProductResponse, ProductUpdate
from schemas.user_schema import (
    LoginRequest,
    LoginResponse,
    UserCreate,
    UserResponse,
    UserUpdate
)
from setting.utils import get_current_user, get_offset_limit

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("")
def get_list_user(
    data = Depends(user.get_list_user)
):
    return data

@router.post("/login", response_model=LoginResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    return user.login_user(data, db)

@router.get("/info")
def get_user_info(
    data = Depends(user.get_user_info)
):
    return data


@router.put("/update_user", response_model=UserResponse)
def update_user(
    data: UserUpdate,
    current_user=Depends(get_current_user)
):
    return user.update_user_by_id(data, current_user)



@router.post("/user_create", response_model=UserResponse)
def create_user(
    data: UserCreate,
    current_user = Depends(get_current_user)
):
    return user.create_new_admin(data, current_user)
