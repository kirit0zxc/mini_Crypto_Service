
import asyncio
import httpx
from database.db import save_price, get_last_price, get_user
from services.email import send_email
from websocket.manager import active_sessions
from config import CRYPTO_API_KEY, PRICE_THRESHOLD

async def fetch_price() -> float | None:
    url = "https://min-api.cryptocompare.com/data/price"
    params = {"fsym": "BTC", "tsyms": "USD", "api_key": CRYPTO_API_KEY}
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        return data.get("USD")

async def price_loop():
    print("[Bitcoin] Фоновая задача запущена")
    while True:
        try:
            old_price = await get_last_price()
            new_price = await fetch_price()

            if new_price is None:
                print("[Bitcoin] Не удалось получить цену")
                await asyncio.sleep(60)
                continue

            print(f"[Bitcoin] Цена: ${new_price}")
            await save_price(new_price)

            # Проверяем офлайн юзеров — нужно ли слать email
            if old_price is not None:
                diff = abs(new_price - old_price)
                if diff >= PRICE_THRESHOLD:
                    direction = "вверх" if new_price > old_price else "вниз"
                    print(f"[Bitcoin] Цена прыгнула на ${diff:.0f} {direction}")
                    await notify_offline_users(old_price, new_price)

        except Exception as e:
            print(f"[Bitcoin] Ошибка: {e}")

        await asyncio.sleep(60)

async def notify_offline_users(old_price: float, new_price: float):
    from database.db import get_all_users
    users = await get_all_users()
    for user in users:
        user_id = user["id"]
        # Если юзер офлайн
        if user_id not in active_sessions:
            await send_email(
                to=user["email"],
                subject="Bitcoin Alert!",
                body=f"Цена биткоина изменилась!\n\nБыло: ${old_price:.0f}\nСтало: ${new_price:.0f}\nИзменение: ${abs(new_price - old_price):.0f}"
            )
            print(f"[Email] Отправлено юзеру {user_id} на {user['email']}")