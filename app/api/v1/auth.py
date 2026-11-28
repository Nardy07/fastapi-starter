"""Authentication API routes."""

from app.core.security import create_access_token, get_current_user_email
from app.db.session import get_db
from app.schemas.auth import LoginRequest, Message, RegisterRequest, Token
from app.schemas.user import User, UserCreate
from app.services.user_service import UserService
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Register a new user."""
    service = UserService(db)

    # Check if user exists
    existing = await service.get_by_email(user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = await service.create(
        UserCreate(email=user_in.email, password=user_in.password, full_name=user_in.full_name)
    )
    return service.to_schema(user)


@router.post("/login", response_model=Token)
async def login(
    form_data: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> Token:
    """Login and get access token."""
    service = UserService(db)
    user = await service.authenticate(form_data.email, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not await service.is_active(user):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )

    access_token = create_access_token(data={"sub": user.email})
    return Token(access_token=access_token)


@router.get("/me", response_model=User)
async def get_current_user(
    email: str = Depends(get_current_user_email),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current authenticated user."""
    service = UserService(db)
    user = await service.get_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return service.to_schema(user)


@router.post("/logout", response_model=Message)
async def logout() -> Message:
    """Logout (client-side token removal)."""
    return Message(detail="Successfully logged out")
