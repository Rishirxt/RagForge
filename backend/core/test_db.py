import asyncio
import pytest

from sqlalchemy import text
from backend.core.database import engine


@pytest.mark.asyncio
async def test_connection():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))
        print("Database result:", result.scalar())


if __name__ == "__main__":
    asyncio.run(test_connection())
