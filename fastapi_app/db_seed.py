# fastapi_app/db_seed.py
import asyncio
import asyncpg
import os

async def seed():
    conn = await asyncpg.connect(user='postgres', password='secret', database='ph_bot', host='127.0.0.1')
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS users (id serial PRIMARY KEY, external_id text, phone text, language text, lat double precision, lon double precision);
    ''')
    await conn.execute("INSERT INTO users (external_id, phone, language, lat, lon) VALUES($1,$2,$3,$4,$5)",
                       'user_1', '+919900000001', 'hi', 20.2961, 85.8245)
    await conn.close()

if __name__ == "__main__":
    asyncio.run(seed())
