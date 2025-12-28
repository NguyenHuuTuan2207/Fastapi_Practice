from typing import Optional
from pydantic import BaseModel

class CategoryBase(BaseModel):
    id : str 
    name: str

class CategoryCreate(CategoryBase):
    id: str   
    name: str
class CategoryUpdate(BaseModel):
    id: str
    name: Optional[str] = None

class CategoryResponse(BaseModel):
    id: str
    name: str
    
class CategoryDelete(BaseModel):
    id: str