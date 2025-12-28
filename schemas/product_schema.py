from pydantic import BaseModel
from typing import Optional
from .general import ListGeneral,ID_NAME
from schemas.category_schema import CategoryResponse

class ProductBase (BaseModel) : 
    id: str="93930-483"
    name:  str="sản phẩm 1"
    description: str="mô tả"
    price: float=2000
    category_name: str="danh mục 1"

class ProductResponse(ProductBase):
    id: str
    name:  str="sản phẩm 1"
    description: str="mô tả"
    price: float=2000
    category: CategoryResponse  

class ProductCreate(ProductBase) :
    pass

class ProductUpdate(BaseModel):
    id : str
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_name: Optional[str] = None

class ProductDelete(BaseModel):
    id: str