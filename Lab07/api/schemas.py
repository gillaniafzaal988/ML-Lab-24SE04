"""What car details the API accepts and what it returns (Pydantic checks them)."""
from typing import Literal, Optional
from pydantic import BaseModel, Field


class CarRequest(BaseModel):
    model: str = Field(..., examples=["Civic"])
    year: int = Field(..., ge=2005, le=2018, examples=[2016])
    km: int = Field(..., ge=1000, le=300000, description="Mileage in km", examples=[60000])
    fuel: Literal["Petrol", "CNG"] = Field(..., examples=["Petrol"])

    model_config = {"protected_namespaces": ()}  # lets us name a field "model"


class PredictionResponse(BaseModel):
    estimate_lakh: float
    estimate_pkr: int
    currency: str = "PKR"
    range_pkr: dict          # {"low": ..., "high": ...}  (about +/- one typical test error)
    warning: Optional[str] = None
