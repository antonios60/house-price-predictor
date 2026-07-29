import pandas as pd
from app.schemas.prediction import PredictionRequest

def prepare_input_dataframe(request: PredictionRequest) -> pd.DataFrame:
    return pd.DataFrame([{
        "carpet_area_sqft": request.carpet_area_sqft,
        "floor_num": request.floor_num,
        "bathroom": request.bathroom,
        "balcony": request.balcony,
        "location_grouped": request.location,
        "Furnishing": request.furnishing,
        "Transaction": request.transaction,
        "Ownership": request.ownership,
        "facing": request.facing
    }])