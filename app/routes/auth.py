
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin, TokenResponse
from app.utils.security import hash_password, verify_password, create_access_token
from app.core.logging import logger

router = APIRouter()


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    logger.info("Fetching profile for user: %s", current_user.id)
    return current_user


@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    logger.info("User registration started")

    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        logger.info("User registered successfully: %s", new_user.id)

    except Exception:
        db.rollback()
        logger.exception("User registration failed")


        raise HTTPException(
            status_code=500,
            detail="Error registering user"
        )

    return new_user


@router.post("/login", response_model=TokenResponse)
def login_user(
    credentials: UserLogin,
    db: Session = Depends(get_db)
):
    logger.info("User login attempt: %s", credentials.email)
    user = db.query(User).filter(
        User.email == credentials.email
    ).first()

    if not user or not verify_password(
        credentials.password,
        user.password
    ):
        logger.warning("Failed login attempt: %s", credentials.email)
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    logger.info("User logged in successfully: %s", user.id)
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
