from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.services.auth_service import register_user, authenticate_user
from app.utils.security import create_access_token
from app.utils.logger import log_api_request, log_api_response
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register New User",
    description="Create a new user account with email and password",
    responses={
        201: {"description": "User successfully registered"},
        400: {"description": "User already exists or invalid input"}
    }
)
async def register(user_data: UserCreate, session: AsyncSession = Depends(get_db)):
    """
    Register a new user account.
    
    - **email**: Valid email address (must be unique)
    - **password**: User password (will be hashed)
    
    Returns the created user information.
    """
    log_api_request("POST", "/auth/register")
    
    try:
        user = await register_user(user_data.email, user_data.password, session)
        log_api_response("POST", "/auth/register", 201, user_id=str(user.id))
        
        return UserResponse(
            id=str(user.id),
            email=user.email,
            created_at=user.created_at
        )
    except ValueError as e:
        log_api_response("POST", "/auth/register", 400)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=Token,
    summary="User Login",
    description="Authenticate user and obtain JWT access token",
    responses={
        200: {"description": "Login successful, returns access token"},
        401: {"description": "Invalid email or password"}
    }
)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), session: AsyncSession = Depends(get_db)):
    """
    Login with email and password to obtain access token.
    
    - **username**: User email address
    - **password**: User password
    
    Returns a JWT access token that should be used in Authorization header for protected endpoints.
    """
    log_api_request("POST", "/auth/login")
    
    user = await authenticate_user(form_data.username, form_data.password, session)
    if not user:
        log_api_response("POST", "/auth/login", 401)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
    log_api_response("POST", "/auth/login", 200, user_id=str(user.id))
    
    return Token(access_token=access_token, token_type="bearer")


async def get_current_user(token: str = Depends(oauth2_scheme), session: AsyncSession = Depends(get_db)):
    """Get current authenticated user"""
    from app.utils.security import verify_token
    from app.services.auth_service import get_user_by_id
    
    payload = verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await get_user_by_id(user_id, session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

