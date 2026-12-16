
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from starlette.websockets import WebSocketState
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security import verify_access_token


router = APIRouter(tags=["WebSocket Notifications"])


class ConnectionManager:

    def __init__(self):
        self.active_connections = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()

        if user_id not in self.active_connections:
            self.active_connections[user_id] = []

        self.active_connections[user_id].append(websocket)

    def disconnect(self, user_id: int, websocket: WebSocket):
        connections = self.active_connections.get(user_id, [])

        if websocket in connections:
            connections.remove(websocket)

        if not connections and user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, user_id: int, message: dict):
        connections = self.active_connections.get(user_id, [])

        disconnected = []

        for connection in connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for connection in disconnected:
            self.disconnect(user_id, connection)


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str,
    db: Session = Depends(get_db)
):
    user_id = None

    try:
        # Verify JWT token
        email = verify_access_token(token)

        user = db.query(User).filter(
            User.email == email,
            User.is_active == True
        ).first()

        if not user:
            await websocket.close(code=1008)
            return

        user_id = user.id

        # Connect user
        await manager.connect(user_id, websocket)

        # Keep connection alive
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    except Exception:
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.close(code=1008)

    finally:
        if user_id is not None:
            manager.disconnect(user_id, websocket)
