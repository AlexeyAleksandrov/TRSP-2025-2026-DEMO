from pydantic import BaseModel, Field, ValidationInfo, field_validator


class ItemsResponse(BaseModel):
    item_id: int


class CustomExceptionModel(BaseModel):
    status_code: int
    er_message: str
    er_details: str


class Item(BaseModel):
    name: str
    price: float = Field(..., gt=0)


class ManualItem(BaseModel):
    name: str
    price: float


class ValidatorItem(BaseModel):
    name: str
    price: float

    @field_validator("price")
    @classmethod
    def validate_price(cls, value: float, info: ValidationInfo):
        if value < 0:
            raise ValueError("Price must be non-negative")
        return value


class ItemWithSize(BaseModel):
    title: str
    size: int
