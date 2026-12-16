
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from difflib import SequenceMatcher

from app.database import get_db
from app.models.child import Child
from app.schemas.child_schema import ChildCreate, ChildResponse
from app.security import get_current_user


router = APIRouter(
    prefix="/children",
    tags=["Children"]
)


# ==========================================
# HELPER: CHECK ADMIN
# ==========================================

def check_admin(current_user):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )


# ==========================================
# HELPER: CALCULATE MATCH PERCENTAGE
# ==========================================

def calculate_match(source, candidate):

    score = 0
    reasons = []

    # AGE MATCH (35 POINTS)
    age_difference = abs(source.age - candidate.age)

    if age_difference == 0:
        score += 35
        reasons.append("Exact age match")

    elif age_difference == 1:
        score += 25
        reasons.append("Age difference is 1 year")

    elif age_difference == 2:
        score += 15
        reasons.append("Age difference is 2 years")

    # GENDER MATCH (20 POINTS)
    if (
        source.gender
        and candidate.gender
        and source.gender.lower() == candidate.gender.lower()
    ):
        score += 20
        reasons.append("Gender matches")

    # LOCATION MATCH (30 POINTS)
    source_location = (
        source.last_seen_location or ""
    ).lower().strip()

    candidate_location = (
        candidate.last_seen_location or ""
    ).lower().strip()

    if source_location and candidate_location:

        location_similarity = SequenceMatcher(
            None,
            source_location,
            candidate_location
        ).ratio()

        if location_similarity >= 0.8:
            score += 30
            reasons.append("Location is very similar")

        elif location_similarity >= 0.5:
            score += 20
            reasons.append("Location is somewhat similar")

        elif location_similarity >= 0.3:
            score += 10
            reasons.append("Location has some similarity")

    # DESCRIPTION MATCH (15 POINTS)
    source_description = (
        source.description or ""
    ).lower().strip()

    candidate_description = (
        candidate.description or ""
    ).lower().strip()

    if source_description and candidate_description:

        description_similarity = SequenceMatcher(
            None,
            source_description,
            candidate_description
        ).ratio()

        if description_similarity >= 0.7:
            score += 15
            reasons.append("Description is very similar")

        elif description_similarity >= 0.4:
            score += 10
            reasons.append("Description is somewhat similar")

        elif description_similarity >= 0.2:
            score += 5
            reasons.append("Description has some similarity")

    return score, reasons


# ==========================================
# 1. ADMIN: GET ALL CHILD REPORTS
# ==========================================

@router.get("/admin/all")
def get_all_children_admin(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    check_admin(current_user)

    return db.query(Child).order_by(
        Child.created_at.desc()
    ).all()


# ==========================================
# 2. ADMIN: MARK CHILD AS FOUND
# ==========================================

@router.put("/{child_id}/found")
def mark_child_found(
    child_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    check_admin(current_user)

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    child.status = "Found"

    db.commit()
    db.refresh(child)

    return {
        "message": "Child marked as Found successfully",
        "child_id": child.id,
        "status": child.status
    }


# ==========================================
# 3. ADMIN: REOPEN CHILD REPORT
# ==========================================

@router.put("/{child_id}/reopen")
def reopen_child_report(
    child_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    check_admin(current_user)

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    child.status = "Missing"

    db.commit()
    db.refresh(child)

    return {
        "message": "Child report reopened successfully",
        "child_id": child.id,
        "status": child.status
    }


# ==========================================
# 4. AI-STYLE CHILD MATCHING
# ==========================================

@router.get("/ai-matches/{child_id}")
def get_ai_matches(
    child_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    # Find source report
    source_child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not source_child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    # Determine opposite report type
    source_type = (
        source_child.report_type or "Missing"
    ).lower().strip()

    if source_type == "missing":
        opposite_type = "Found"

    elif source_type == "found":
        opposite_type = "Missing"

    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid report type"
        )

    # Find opposite reports
    candidates = db.query(Child).filter(
        Child.id != child_id,
        Child.report_type.ilike(opposite_type)
    ).all()

    matches = []

    for candidate in candidates:

        similarity_score, reasons = calculate_match(
            source_child,
            candidate
        )

        # Return useful matches only
        if similarity_score >= 25:

            matches.append({

                # Report ID
                "report_id": candidate.id,

                # Keep id for existing frontend compatibility
                "id": candidate.id,

                # Child details
                "child_name": candidate.child_name,
                "age": candidate.age,
                "gender": candidate.gender,
                "height_cm": candidate.height_cm,

                # Report details
                "last_seen_location": candidate.last_seen_location,
                "missing_date": (
                    str(candidate.missing_date)
                    if candidate.missing_date else None
                ),
                "report_type": candidate.report_type,
                "status": candidate.status,
                "description": candidate.description,
                "image_path": candidate.image_path,

                # Similarity score
                "similarity_score": similarity_score,

                # Keep old field for compatibility
                "match_percentage": similarity_score,

                # Matching reasons
                "match_reasons": reasons
            })

    # Highest similarity first
    matches.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return {
        "child_id": source_child.id,
        "child_name": source_child.child_name,
        "source_report_type": source_child.report_type,
        "total_matches": len(matches),
        "matches": matches
    }


# ==========================================
# 5. CREATE CHILD REPORT
# ==========================================

@router.post(
    "/",
    response_model=ChildResponse,
    status_code=status.HTTP_201_CREATED
)
def create_child_report(
    child_data: ChildCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    new_child = Child(
        child_name=child_data.child_name,
        age=child_data.age,
        gender=child_data.gender,
        height_cm=child_data.height_cm,
        report_type=child_data.report_type,
        last_seen_location=child_data.last_seen_location,
        missing_date=child_data.missing_date,
        description=child_data.description,
        contact_phone=child_data.contact_phone,
        reporter_relation=child_data.reporter_relation,
        reported_by=current_user.id,
        status="Missing"
    )

    db.add(new_child)
    db.commit()
    db.refresh(new_child)

    return new_child


# ==========================================
# 6. GET ALL CHILD REPORTS
# ==========================================

@router.get("/", response_model=list[ChildResponse])
def get_all_children(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return db.query(Child).order_by(
        Child.created_at.desc()
    ).all()


# ==========================================
# 7. GET MY REPORTS
# ==========================================

@router.get("/my-reports", response_model=list[ChildResponse])
def get_my_reports(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return db.query(Child).filter(
        Child.reported_by == current_user.id
    ).order_by(
        Child.created_at.desc()
    ).all()


# ==========================================
# 8. SEARCH CHILD REPORTS
# ACCEPTS name AND keyword
# ==========================================

@router.get("/search", response_model=list[ChildResponse])
def search_children(
    keyword: Optional[str] = Query(None),
    name: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    search_text = (keyword or name or "").strip()

    if not search_text:
        raise HTTPException(
            status_code=400,
            detail="Please enter a child name or keyword"
        )

    search_value = f"%{search_text}%"

    return db.query(Child).filter(
        or_(
            Child.child_name.ilike(search_value),
            Child.last_seen_location.ilike(search_value),
            Child.description.ilike(search_value)
        )
    ).order_by(
        Child.created_at.desc()
    ).all()


# ==========================================
# 9. FILTER CHILD REPORTS
# ==========================================

@router.get("/filter", response_model=list[ChildResponse])
def filter_children(
    age: Optional[int] = None,
    gender: Optional[str] = None,
    report_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    query = db.query(Child)

    if age is not None:
        query = query.filter(
            Child.age == age
        )

    if gender:
        query = query.filter(
            Child.gender.ilike(gender)
        )

    if report_type:
        query = query.filter(
            Child.report_type.ilike(report_type)
        )

    return query.order_by(
        Child.created_at.desc()
    ).all()


# ==========================================
# 10. GET CHILD BY ID
# ==========================================

@router.get("/{child_id}", response_model=ChildResponse)
def get_child(
    child_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    return child


# ==========================================
# 11. UPDATE CHILD REPORT
# ==========================================

@router.put("/{child_id}", response_model=ChildResponse)
def update_child(
    child_id: int,
    child_data: ChildCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    if (
        child.reported_by != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this report"
        )

    update_data = child_data.model_dump()

    for key, value in update_data.items():
        setattr(child, key, value)

    db.commit()
    db.refresh(child)

    return child


# ==========================================
# 12. DELETE CHILD REPORT
# ==========================================

@router.delete("/{child_id}")
def delete_child(
    child_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    if (
        child.reported_by != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this report"
        )

    db.delete(child)
    db.commit()

    return {
        "message": "Child report deleted successfully"
    }
