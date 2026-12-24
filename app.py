import sys
import json
import os

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, StrictInt

from shop import Shop, ShopError

# какой HTTP-статус вернуть для каждой ошибки
ERROR_STATUSES = {
    "duplicate_id": 409,
    "unknown_sku": 404,
    "invalid_quantity": 422,
    "insufficient_stock": 409,
    "not_active": 404,
}


class ReservationRequest(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    sku: str
    # quantity < 1 проверяется в классе Shop, чтобы не нарушить порядок проверок
    quantity: StrictInt


def load_stock():
    path = os.getenv("APP_CONFIG", "examples/config.json")
    with open(path, encoding="utf-8") as file:
        return json.load(file)["stock"]


def make_http_error(error):
    return HTTPException(status_code=ERROR_STATUSES[error.code], detail=error.code)


def create_app():
    app = FastAPI()
    shop = Shop(load_stock())

    @app.post("/reservations", status_code=201)
    async def create_reservation(data: ReservationRequest):
        try:
            shop.reserve(data.id, data.sku, data.quantity)
        except ShopError as error:
            raise make_http_error(error)
        return {"id": data.id}

    @app.delete("/reservations/{reservation_id}", status_code=204)
    async def cancel_reservation(reservation_id: str):
        try:
            shop.cancel(reservation_id)
        except ShopError as error:
            raise make_http_error(error)
        return Response(status_code=204)

    @app.get("/state")
    async def get_state():
        return shop.get_state()

    return app


app = create_app()
