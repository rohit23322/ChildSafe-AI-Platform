
import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.security import get_current_user


router = APIRouter(
    prefix="/images",
    tags=["Child Images"]
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

# Project root /uploads directory
BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = (BASE_DIR / "uploads").resolve()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

MAX_IMAGE_PIXELS = 25_000_000

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}

MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp"
}


# --------------------------------------------------
# ADMIN CHECK
# --------------------------------------------------

def is_admin(current_user: User):
    return (current_user.role or "").lower() == "admin"


# --------------------------------------------------
# FIND CHILD REPORT
# --------------------------------------------------

def get_child_or_404(child_id: int, db: Session):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(
            status_code=404,
            detail="Child report not found"
        )

    return child


# --------------------------------------------------
# CHECK IMAGE AUTHORIZATION
# --------------------------------------------------

def check_image_permission(
    child: Child,
    current_user: User
):

    # Admin can access all child report images
    if is_admin(current_user):
        return

    # Normal users can access only their own reports
    if child.reported_by != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this image"
        )


# --------------------------------------------------
# VALIDATE IMAGE
# --------------------------------------------------

def validate_image(content: bytes):

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Empty image file"
        )

    try:
        image = Image.open(BytesIO(content))

        # Check image dimensions
        width, height = image.size

        if width <= 0 or height <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid image dimensions"
            )

        if width * height > MAX_IMAGE_PIXELS:
            raise HTTPException(
                status_code=400,
                detail="Image dimensions are too large"
            )

        # Verify actual image data
        image.verify()

        image_format = image.format

    except HTTPException:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        ValueError
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported image file"
        )

    if image_format not in ALLOWED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    return image_format


# --------------------------------------------------
# 1. UPLOAD CHILD IMAGE
# --------------------------------------------------

@router.post("/upload/{child_id}", status_code=201)
async def upload_child_image(
    child_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Find child report
    child = get_child_or_404(child_id, db)

    # Check permission
    check_image_permission(
        child,
        current_user
    )

    # Read only maximum allowed bytes + 1
    # This prevents unnecessarily large uploads
    content = await file.read(MAX_FILE_SIZE + 1)

    await file.close()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Please select an image"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Maximum image size is 5 MB"
        )

    # Validate actual image format
    image_format = validate_image(content)

    # Generate unique filename
    extension = ALLOWED_FORMATS[image_format]

    filename = f"{uuid.uuid4().hex}{extension}"

    file_path = (UPLOAD_DIR / filename).resolve()

    # Additional path security check
    try:
        file_path.relative_to(UPLOAD_DIR)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid image destination"
        )

    # Store previous image path
    old_image_path = child.image_path

    try:

        # Save new image
        with open(file_path, "wb") as image_file:
            image_file.write(content)

        # Save image path in MySQL
        child.image_path = str(file_path).replace("\\", "/")

        db.commit()
        db.refresh(child)

    except Exception:

        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Failed to save child image"
        )

    # Remove previous image after successful database commit
    if old_image_path:

        try:
            previous_path = Path(old_image_path).resolve()

            previous_path.relative_to(UPLOAD_DIR)

            if previous_path != file_path and previous_path.is_file():
                previous_path.unlink()

        except (ValueError, OSError):
            pass

    return {
        "message": "Child image uploaded successfully",
        "child_id": child.id,
        "child_name": child.child_name,
        "filename": filename
    }


# --------------------------------------------------
# 2. VIEW CHILD IMAGE
# --------------------------------------------------

@router.get("/{child_id}")
def get_child_image(
    child_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Find report
    child = get_child_or_404(child_id, db)

    # Check image permission
    check_image_permission(
        child,
        current_user
    )

    # Check database image path
    if not child.image_path:
        raise HTTPException(
            status_code=404,
            detail="No image uploaded for this child"
        )

    # Resolve image path
    image_path = Path(child.image_path).resolve()

    # Security: image must be inside uploads directory
    try:
        image_path.relative_to(UPLOAD_DIR)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid image path"
        )

    # Check file exists
    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Image file not found on server"
        )

    # Determine correct media type
    media_type = MEDIA_TYPES.get(
        image_path.suffix.lower()
    )

    if not media_type:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format"
        )

    # Return image directly to browser
    return FileResponse(
        path=str(image_path),
        media_type=media_type,
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff"
        }
    )
