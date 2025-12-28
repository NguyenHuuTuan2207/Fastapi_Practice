
from fastapi import APIRouter, Depends
from controller import product
import router
from schemas.product_schema import ProductCreate, ProductDelete, ProductResponse, ProductUpdate
from setting.utils import get_current_user

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.post("/create_products", response_model=ProductResponse)
def create_product(
    data: ProductCreate,
    current_user=Depends(get_current_user)
):
    return product.create_new_product(data, current_user)

@router.get("/list_products")
def get_list_product(
    data = Depends(product.get_list_product)
):
    return data

@router.put("/update_products", response_model=ProductResponse)
def update_product(
    data: ProductUpdate,
    current_user = Depends(get_current_user)
):
    return product.update_product_by_id( data, current_user)

@router.delete("/delete_products")
def delete_product(
    data: ProductDelete,
    current_user = Depends(get_current_user)
):
    return product.delete_product_by_id(data, current_user)
