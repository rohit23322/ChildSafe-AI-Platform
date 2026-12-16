
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.security import get_current_user


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


# ==========================================
# CHECK ADMIN
# ==========================================

def check_admin(current_user: User):

    if (current_user.role or "").lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )


# ==========================================
# 1. USER DASHBOARD SUMMARY
# ==========================================

@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    total_missing = db.query(Child).filter(
        Child.reported_by == current_user.id,
        func.lower(Child.status) == "missing"
    ).count()

    total_found = db.query(Child).filter(
        Child.reported_by == current_user.id,
        func.lower(Child.status) == "found"
    ).count()

    total_reports = db.query(Child).filter(
        Child.reported_by == current_user.id
    ).count()

    total_boys = db.query(Child).filter(
        Child.reported_by == current_user.id,
        func.lower(Child.gender) == "male"
    ).count()

    total_girls = db.query(Child).filter(
        Child.reported_by == current_user.id,
        func.lower(Child.gender) == "female"
    ).count()

    recent_reports = db.query(Child).filter(
        Child.reported_by == current_user.id
    ).order_by(
        desc(Child.created_at)
    ).limit(5).all()

    recent_data = []

    for child in recent_reports:
        recent_data.append({
            "id": child.id,
            "child_name": child.child_name,
            "age": child.age,
            "gender": child.gender,
            "height_cm": child.height_cm,
            "last_seen_location": child.last_seen_location,
            "missing_date": str(child.missing_date) if child.missing_date else None,
            "description": child.description,
            "image_path": child.image_path,
            "status": child.status,
            "created_at": str(child.created_at) if child.created_at else None
        })

    return {
        "message": "Dashboard data fetched successfully",
        "user_id": current_user.id,
        "statistics": {
            "total_missing": total_missing,
            "total_found": total_found,
            "total_reports": total_reports,
            "total_boys": total_boys,
            "total_girls": total_girls
        },
        "recent_reports": recent_data
    }


# ==========================================
# 2. ADMIN DASHBOARD STATISTICS
# ==========================================

@router.get("/admin-stats")
def admin_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_admin(current_user)

    total_users = db.query(User).count()

    total_children = db.query(Child).count()

    total_missing = db.query(Child).filter(
        func.lower(Child.status) == "missing"
    ).count()

    total_found = db.query(Child).filter(
        func.lower(Child.status) == "found"
    ).count()

    total_admins = db.query(User).filter(
        func.lower(User.role) == "admin"
    ).count()

    return {
        "message": "Admin dashboard data fetched successfully",

        "total_users": total_users,
        "total_children": total_children,
        "missing_children": total_missing,
        "found_children": total_found,
        "total_admin_users": total_admins,

        "statistics": {
            "total_users": total_users,
            "total_children": total_children,
            "missing_children": total_missing,
            "found_children": total_found,
            "total_admin_users": total_admins
        }
    }


# ==========================================
# 3. ADMIN - VIEW ALL USERS
# ==========================================

@router.get("/admin/users")
def get_all_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_admin(current_user)

    users = db.query(User).order_by(
        desc(User.id)
    ).all()

    user_data = []

    for user in users:
        user_data.append({
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        })

    return {
        "message": "Users fetched successfully",
        "total_users": len(user_data),
        "users": user_data
    }


# ==========================================
# 4. ADMIN - DELETE USER
# ==========================================

@router.delete("/admin/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_admin(current_user)

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Admin cannot delete their own account"
        )

    child_report = db.query(Child).filter(
        Child.reported_by == user_id
    ).first()

    if child_report:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete user because child reports exist"
        )

    db.delete(user)
    db.commit()

    return {
        "message": "User deleted successfully",
        "deleted_user_id": user_id
    }
