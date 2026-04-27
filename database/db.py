import aiosqlite
import asyncio

DB_PATH = "mydatabase.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Юзеры
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL
            )
        ''')
        # Цены биткоина
        await db.execute('''
            CREATE TABLE IF NOT EXISTS bitcoin_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                price REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.commit()


async def save_price(price: float):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO bitcoin_prices (price) VALUES (?)", (price,)
        )
        await db.commit()


async def get_last_price() -> float | None:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT price FROM bitcoin_prices ORDER BY timestamp DESC LIMIT 1"
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def get_user(user_id: str) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id, email FROM users WHERE id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return {"id": row[0], "email": row[1]} if row else None


async def create_user(user_id: str, email: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (id, email) VALUES (?, ?)",
            (user_id, email)
        )
        await db.commit()

async def get_all_users() -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT id, email FROM users") as cursor:
            rows = await cursor.fetchall()
            return [{"id": row[0], "email": row[1]} for row in rows]


if __name__ == "__main__":
    asyncio.run(init_db())