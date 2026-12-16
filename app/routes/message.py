
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.child import Child
from app.models.message import Message
from app.security import get_current_user, require_role
from app.routes.websocket import manager


router = APIRouter(
    prefix="/messages",
    tags=["Messages"]
)


# ==========================================
# 1. ADMIN SENDS MESSAGE TO REPORTER
# ==========================================

@router.post("/send", status_code=status.HTTP_201_CREATED)
async def send_message(
    child_id: int,
    message: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(404, "Child report not found")

    reporter = db.query(User).filter(
        User.id == child.reported_by,
        User.is_active == True
    ).first()

    if not reporter:
        raise HTTPException(404, "Active reporter not found")

    clean_message = message.strip()

    if len(clean_message) < 5 or len(clean_message) > 2000:
        raise HTTPException(
            400,
            "Message must contain 5 to 2000 characters"
        )

    new_message = Message(
        sender_id=admin.id,
        receiver_id=reporter.id,
        child_id=child.id,
        message=clean_message
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    # Send real-time notification to reporter
    await manager.send_personal_message(
        reporter.id,
        {
            "type": "new_message",
            "message_id": new_message.id,
            "child_id": child.id,
            "sender_id": admin.id,
            "sender_name": admin.full_name,
            "message": clean_message,
            "notification": "You received a new message from ChildSafe Admin"
        }
    )

    return {
        "success": True,
        "message": "Message sent successfully",
        "message_id": new_message.id,
        "child_id": child.id,
        "reporter_id": reporter.id,
        "reporter_name": reporter.full_name,
        "admin_id": admin.id
    }


# ==========================================
# 2. GET CURRENT USER INBOX
# ==========================================

@router.get("/inbox")
def get_inbox(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    messages = db.query(Message).filter(
        Message.receiver_id == current_user.id
    ).order_by(
        Message.created_at.desc(),
        Message.id.desc()
    ).all()

    return [
        {
            "id": msg.id,
            "sender_id": msg.sender_id,
            "receiver_id": msg.receiver_id,
            "child_id": msg.child_id,
            "message": msg.message,
            "is_read": msg.is_read,
            "created_at": msg.created_at
        }
        for msg in messages
    ]


# ==========================================
# 3. GET CHILD CONVERSATION
# ==========================================

@router.get("/child/{child_id}")
def get_child_messages(
    child_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(404, "Child report not found")

    is_admin = current_user.role == "admin"
    is_reporter = child.reported_by == current_user.id

    if not (is_admin or is_reporter):
        raise HTTPException(
            403,
            "You are not authorized to view this conversation"
        )

    messages = db.query(Message).filter(
        Message.child_id == child_id
    ).order_by(
        Message.created_at.asc(),
        Message.id.asc()
    ).all()

    return {
        "success": True,
        "child_id": child_id,
        "total_messages": len(messages),
        "messages": [
            {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "receiver_id": msg.receiver_id,
                "message": msg.message,
                "is_read": msg.is_read,
                "created_at": msg.created_at
            }
            for msg in messages
        ]
    }


# ==========================================
# 4. REPORTER REPLIES TO ADMIN
# ==========================================

@router.post(
    "/reply/{child_id}",
    status_code=status.HTTP_201_CREATED
)
async def reporter_reply(
    child_id: int,
    message: str,
    db: Session = Depends(get_db),
    reporter: User = Depends(get_current_user)
):

    child = db.query(Child).filter(
        Child.id == child_id
    ).first()

    if not child:
        raise HTTPException(404, "Child report not found")

    if child.reported_by != reporter.id:
        raise HTTPException(
            403,
            "Only the original reporter can reply"
        )

    clean_message = message.strip()

    if len(clean_message) < 5 or len(clean_message) > 2000:
        raise HTTPException(
            400,
            "Message must contain 5 to 2000 characters"
        )

    # Find the latest message sent TO this reporter
    latest_message = db.query(Message).filter(
        Message.child_id == child_id,
        Message.receiver_id == reporter.id
    ).order_by(
        Message.created_at.desc(),
        Message.id.desc()
    ).first()

    if not latest_message:
        raise HTTPException(
            400,
            "Admin must send a message before reporter can reply"
        )

    # Find the admin who sent that message
    admin = db.query(User).filter(
        User.id == latest_message.sender_id,
        User.role == "admin",
        User.is_active == True
    ).first()

    if not admin:
        raise HTTPException(404, "Active admin not found")

    new_message = Message(
        sender_id=reporter.id,
        receiver_id=admin.id,
        child_id=child.id,
        message=clean_message
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    # Send real-time notification to admin
    await manager.send_personal_message(
        admin.id,
        {
            "type": "new_message",
            "message_id": new_message.id,
            "child_id": child.id,
            "sender_id": reporter.id,
            "sender_name": reporter.full_name,
            "message": clean_message,
            "notification": "A reporter has replied to your message"
        }
    )

    return {
        "success": True,
        "message": "Reply sent successfully",
        "message_id": new_message.id,
        "child_id": child.id,
        "sender_id": reporter.id,
        "receiver_id": admin.id
    }


# ==========================================
# 5. MARK MESSAGE AS READ
# ==========================================

@router.put("/{message_id}/read")
def mark_message_read(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    msg = db.query(Message).filter(
        Message.id == message_id,
        Message.receiver_id == current_user.id
    ).first()

    if not msg:
        raise HTTPException(404, "Message not found")

    msg.is_read = True

    db.commit()

    return {
        "success": True,
        "message": "Message marked as read"
    }


# ==========================================
# 6. ADMIN RECEIVED MESSAGES
# ==========================================

@router.get("/admin/all")
def admin_all_messages(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    messages = db.query(Message).filter(
        Message.receiver_id == admin.id
    ).order_by(
        Message.created_at.desc(),
        Message.id.desc()
    ).all()

    result = []

    for msg in messages:

        sender = db.query(User).filter(
            User.id == msg.sender_id
        ).first()

        child = db.query(Child).filter(
            Child.id == msg.child_id
        ).first()

        result.append({
            "message_id": msg.id,
            "sender_id": msg.sender_id,
            "sender_name": sender.full_name if sender else None,
            "child_id": msg.child_id,
            "child_name": child.child_name if child else None,
            "message": msg.message,
            "is_read": msg.is_read,
            "created_at": msg.created_at
        })

    return {
        "success": True,
        "total_messages": len(result),
        "messages": result
    }


# ==========================================
# 7. UNREAD MESSAGE COUNT
# ==========================================

@router.get("/unread-count")
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    unread_count = db.query(Message).filter(
        Message.receiver_id == current_user.id,
        Message.is_read == False
    ).count()

    return {
        "success": True,
        "user_id": current_user.id,
        "unread_messages": unread_count
    }


# ==========================================
# 8. UNREAD NOTIFICATIONS
# ==========================================

@router.get("/notifications")
def get_message_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    unread_messages = db.query(Message).filter(
        Message.receiver_id == current_user.id,
        Message.is_read == False
    ).order_by(
        Message.created_at.desc(),
        Message.id.desc()
    ).all()

    notifications = []

    for msg in unread_messages:

        sender = db.query(User).filter(
            User.id == msg.sender_id
        ).first()

        child = db.query(Child).filter(
            Child.id == msg.child_id
        ).first()

        notifications.append({
            "message_id": msg.id,
            "sender_name": sender.full_name if sender else "Unknown",
            "child_id": msg.child_id,
            "child_name": child.child_name if child else "Unknown",
            "message": msg.message,
            "created_at": msg.created_at
        })

    return {
        "success": True,
        "total_notifications": len(notifications),
        "notifications": notifications
    }
