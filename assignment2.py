import re
from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from prediction import lookup, predict

app = FastAPI()


@app.get("/add")
def add(a: int, b: int):
    return {"sum": a + b}


class PredictionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    address: str = Field(min_length=1, max_length=200)
    sale_date: date

    @field_validator("sale_date", mode="before")
    @classmethod
    def check_date(cls, value):
        if not isinstance(value, str) or not re.fullmatch(r"2025-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("Expected YYYY-MM-DD in 2025")
        return date.fromisoformat(value)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    if request.url.path != "/predict":
        return await request_validation_exception_handler(request, exc)
    if any(error["loc"][-1:] == ("sale_date",) for error in exc.errors()):
        message = "Use a valid 2025 sale date in YYYY-MM-DD format."
    else:
        message = "Send only a nonempty Queens address and sale_date."
    return JSONResponse(status_code=422, content={"detail": message})


@app.post("/predict")
def predict_sale(request: PredictionRequest):
    lots = lookup(request.address)
    if not lots:
        raise HTTPException(404, "No Queens lot found. Check the street number, name and ZIP.")
    if len(lots) > 1:
        raise HTTPException(409, "Multiple Queens lots match. Add a ZIP or check the full address.")
    return predict(lots[0], request.sale_date)
