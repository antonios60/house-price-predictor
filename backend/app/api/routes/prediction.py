from fastapi import APIRouter, HTTPException
from app.schemas.prediction import PredictionRequest, PredictionResponse
from app.services.preprocessing import prepare_input_dataframe
from app.services.inference import model_service

router = APIRouter()

@router.get("/health")
def health_check():
    return {"status": "ok"}

@router.post("/predict", response_model=PredictionResponse)
def predict_price(request: PredictionRequest):
    try:
        df = prepare_input_dataframe(request)
        price = model_service.predict(df)
        
        if price >= 10000000:
            formatted = f"{price / 10000000:.2f} Cr"
        elif price >= 100000:
            formatted = f"{price / 100000:.2f} Lac"
        else:
            formatted = f"₹{price:,.2f}"
            
        return PredictionResponse(predicted_price=price, formatted_price=formatted)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))