from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.dao.user_dao import UserDAO
from app.models.user import User
from app.utils.security import get_password_hash, verify_password
from app.utils.logger import logger


async def register_user(email: str, password: str, session: AsyncSession) -> User:
    user_dao = UserDAO(session)
    existing_user = await user_dao.find_by_email(email)
    if existing_user:
        raise ValueError("User with this email already exists")
    
    hashed_password = get_password_hash(password)
    user = User(email=email, hashed_password=hashed_password)
    
    user = await user_dao.create(user)
    await session.commit()
    
    logger.info(f"User registered: {email}")
    return user


async def authenticate_user(email: str, password: str, session: AsyncSession) -> Optional[User]:
    user_dao = UserDAO(session)
    user = await user_dao.find_by_email(email)
    if not user:
        return None
    
    if not verify_password(password, user.hashed_password):
        return None
    
    logger.info(f"User authenticated: {email}")
    return user


async def get_user_by_id(user_id: str, session: AsyncSession) -> Optional[User]:
    try:
        user_dao = UserDAO(session)
        return await user_dao.find_by_id(user_id)
    except Exception as e:
        logger.error(f"Error getting user by ID: {e}")
        return None
