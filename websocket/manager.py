
import websockets

# Кэш: { "user_123": <websocket> }
active_sessions = {}

async def register(user_id: str, websocket):
    active_sessions[user_id] = websocket
    print(f"[WS] Подключился: {user_id}. Активных сессий: {len(active_sessions)}")

async def unregister(user_id: str):
    if user_id in active_sessions:
        del active_sessions[user_id]
        print(f"[WS] Отключился: {user_id}. Активных сессий: {len(active_sessions)}")

async def send_to_user(user_id: str, message: str) -> bool:
    if user_id in active_sessions:
        ws = active_sessions[user_id]
        await ws.send(message)
        return True
    return False  # юзер офлайн

async def ws_handler(websocket):
    user_id = None
    try:
        # Первое сообщение — это id юзера
        user_id = await websocket.recv()
        user_id = user_id.strip()
        await register(user_id, websocket)
        await websocket.send(f"Привет, {user_id}! Ты подключён.")

        # Держим соединение живым
        async for message in websocket:
            print(f"[WS] Сообщение от {user_id}: {message}")

    except websockets.exceptions.ConnectionClosed:
        print(f"[WS] Соединение закрыто: {user_id}")
    finally:
        if user_id:
            await unregister(user_id)