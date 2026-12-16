from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security import get_current_user
from app.schemas.user_schema import ProfileUpdate

router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)


# Get Current User Profile

@router.get("/me")
def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active
    }


# Update Current User Profile
@router.put("/me")
def update_my_profile(
    profile_data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if profile_data.username is not None:
        current_user.username = profile_data.username

    if profile_data.email is not None:
        current_user.email = profile_data.email

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
       
        "email": current_user.email
    }