from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session


from app.dependencies import get_db
from app.db.models import User
from app.schemas.user import UserCreate, UserResponse
from app.core.logger import logger

router = APIRouter()

@router.post("/", response_model=UserResponse)
async def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    """Create a new user"""
    # Create user (duplicate emails allowed)
    db_user = User(
        name=user.name,
        email=user.email
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"Created user {db_user.id}")
    return db_user

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user