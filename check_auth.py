import asyncio
from app.db.session import get_db_context
from app.services.user_service import UserService
from app.core.security import get_current_user_email, decode_token


async def check():
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwiZXhwIjoxNzk1OTAwMzk3fQ.BRe8QpefbMfNRJnBt0LGWVMPMZ2adaqlRcQdUoqqLkY"

    # Test decode_token
    token_data = decode_token(token)
    print(f"Token data: {token_data}")

    # Test get_current_user_email
    async with get_db_context() as db:
        service = UserService(db)
        user = await service.get_by_email(token_data.sub)
        print(f"User from DB: {user}")
        if user:
            print(f"User active: {user.is_active}")


asyncio.run(check())
