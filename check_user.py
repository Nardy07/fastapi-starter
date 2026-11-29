import asyncio
from app.db.session import get_db_context
from app.services.user_service import UserService
from app.core.security import verify_password


async def check():
    async with get_db_context() as db:
        service = UserService(db)
        user = await service.get_by_email("test@example.com")
        print(f"User: {user}")
        if user:
            print(f"Active: {user.is_active}")
            print(f"Password verify: {verify_password('testpassword123', user.hashed_password)}")


asyncio.run(check())
