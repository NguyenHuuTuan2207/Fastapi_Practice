from fastapi import APIRouter, Depends
from controller import category
import router
from schemas.category_schema import (
    CategoryCreate,
    CategoryUpdate,
    CategoryDelete,
    CategoryResponse
)
from setting.utils import get_current_user


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

@router.get("/categories")
def list_category(
    data = Depends(category.get_list_category)
):
    return data


@router.post("/categories", response_model=CategoryResponse)
def create_category(
    data: CategoryCreate,
    current_user = Depends(get_current_user)
):
    return category.create_new_category(data, current_user)


@router.put("/categories", response_model=CategoryResponse)
def update_category(
    data: CategoryUpdate,
    current_user = Depends(get_current_user)
):
    return category.update_category(data, current_user)


@router.delete("/categories")
def delete_category(
    data: CategoryDelete,
    current_user = Depends(get_current_user)
):
    return category.delete_category(data, current_user)
