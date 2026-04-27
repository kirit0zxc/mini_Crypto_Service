
import asyncio
import websockets
import uvicorn
from database.db import init_db
from websocket.manager import ws_handler
from services.bitcoin import price_loop
from api.routes import app
from config import WS_PORT, HTTP_PORT

async def start_websocket():
    print(f"[WS] Сервер запущен на ws://localhost:{WS_PORT}")
    async with websockets.serve(ws_handler, "localhost", WS_PORT):
        await asyncio.Future()  # держим живым

async def start_http():
    config = uvicorn.Config(app, host="0.0.0.0", port=HTTP_PORT, log_level="warning")
    server = uvicorn.Server(config)
    await server.serve()

async def main():
    print("Запуск сервера...")
    await init_db()
    print("[DB] База данных готова")

    await asyncio.gather(
        start_websocket(),
        start_http(),
        price_loop(),
    )

if __name__ == "__main__":
    asyncio.run(main())