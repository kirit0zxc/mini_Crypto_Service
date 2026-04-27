from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database.db import get_user, get_last_price
from websocket.manager import send_to_user

app = FastAPI()

class NotifyRequest(BaseModel):
    user_id: str

@app.post("/notify")
async def notify_user(request: NotifyRequest):
    # Проверяем что юзер есть в БД
    user = await get_user(request.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Юзер не найден")

    # Берём последнюю цену
    price = await get_last_price()
    if price is None:
        raise HTTPException(status_code=503, detail="Цена ещё не загружена")

    # Пробуем отправить в вебсокет
    sent = await send_to_user(request.user_id, f"Bitcoin: ${price:.0f}")
    if sent:
        return {"status": "отправлено", "price": price}
    else:
        return {"status": "юзер офлайн", "price": price}

@app.get("/price")
async def get_price():
    price = await get_last_price()
    if price is None:
        raise HTTPException(status_code=503, detail="Цена ещё не загружена")
    return {"price": price}

@app.get("/sessions")
async def get_sessions():
    from websocket.manager import active_sessions
    return {"active": list(active_sessions.keys())}