from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    location: str = Field(default="other")
    carpet_area_sqft: float = Field(default=1000.0, gt=0)
    floor_num: int = Field(default=1)
    bathroom: int = Field(default=2)
    balcony: int = Field(default=1)
    furnishing: str = Field(default="Semi-Furnished")
    transaction: str = Field(default="Resale")
    ownership: str = Field(default="Freehold")
    facing: str = Field(default="East")

class PredictionResponse(BaseModel):
    predicted_price: float
    formatted_price: str