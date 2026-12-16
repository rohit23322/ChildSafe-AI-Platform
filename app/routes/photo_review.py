
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.models.photo_review import PhotoReview

from app.schemas.photo_review_schema import (
    PhotoReviewCreate,
    PhotoReviewResponse
)

from app.security import get_current_user


router = APIRouter(
    prefix="/photo-reviews",
    tags=["Photo Reviews"]
)


# ==========================================
# ADMIN PERMISSION CHECK
# ==========================================

def check_admin(current_user: User):

    if (current_user.role or "").lower() != "admin":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can save photo reviews."
        )


# ==========================================
# SAVE PHOTO REVIEW
# ==========================================

@router.post(
    "/",
    response_model=PhotoReviewResponse,
    status_code=status.HTTP_201_CREATED
)
def create_photo_review(
    review_data: PhotoReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # 1. Verify admin access

    check_admin(current_user)

    # 2. Prevent selecting the same report twice

    if review_data.missing_child_id == review_data.found_child_id:

        raise HTTPException(
            status_code=400,
            detail="Missing and Found reports must be different."
        )

    # 3. Find Missing report

    missing_child = db.query(Child).filter(
        Child.id == review_data.missing_child_id
    ).first()

    if not missing_child:

        raise HTTPException(
            status_code=404,
            detail="Missing report not found."
        )

    # 4. Find Found report

    found_child = db.query(Child).filter(
        Child.id == review_data.found_child_id
    ).first()

    if not found_child:

        raise HTTPException(
            status_code=404,
            detail="Found report not found."
        )

    # 5. Validate report types

    if (
        (missing_child.report_type or "").lower() != "missing"
        or (missing_child.status or "").lower() != "missing"
    ):

        raise HTTPException(
            status_code=400,
            detail="The selected Missing report is not active."
        )

    if (
        (found_child.report_type or "").lower() != "found"
        or (found_child.status or "").lower() != "found"
    ):

        raise HTTPException(
            status_code=400,
            detail="The selected Found report is not active."
        )

    # 6. Create review record

    new_review = PhotoReview(

        missing_child_id=missing_child.id,

        found_child_id=found_child.id,

        reviewed_by=current_user.id,

        decision=review_data.decision,

        review_notes=review_data.review_notes.strip()

    )

    # 7. Save to MySQL

    try:

        db.add(new_review)

        db.commit()

        db.refresh(new_review)

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to save photo review."
        )

    # 8. Return saved review

    return new_review

# ==========================================
# GET PHOTO REVIEW HISTORY
# ==========================================

@router.get("/history")
def get_photo_review_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_admin(current_user)

    reviews = (
        db.query(PhotoReview)
        .order_by(PhotoReview.created_at.desc())
        .all()
    )

    return {
        "total_reviews": len(reviews),
        "reviews": [
            {
                "id": review.id,
                "missing_child_id": review.missing_child_id,
                "found_child_id": review.found_child_id,
                "reviewed_by": review.reviewed_by,
                "decision": review.decision,
                "review_notes": review.review_notes,
                "created_at": review.created_at
            }
            for review in reviews
        ]
    }
