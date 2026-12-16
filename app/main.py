
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ==========================================
# IMPORT API ROUTERS
# ==========================================

from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router
from app.routes.child import router as child_router
from app.routes.image import router as image_router
from app.routes.dashboard import router as dashboard_router
from app.routes.photo_review import router as photo_review_router
from app.routes.message import router as message_router
from app.routes.websocket import router as websocket_router


# ==========================================
# CREATE FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="ChildSafe API",
    description="AI-Powered Missing and Found Children Assistance Platform",
    version="1.1.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# HOME API
# ==========================================

@app.get("/", tags=["Home"])
def home():
    return {
        "message": "Welcome to ChildSafe",
        "status": "Running",
        "version": "1.1.0"
    }


# ==========================================
# HEALTH CHECK API
# ==========================================

@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "Healthy",
        "application": "ChildSafe API"
    }


# ==========================================
# AUTHENTICATION ROUTES
# ==========================================

app.include_router(auth_router)


# ==========================================
# USER PROFILE ROUTES
# ==========================================

app.include_router(profile_router)


# ==========================================
# CHILD REPORT ROUTES
# ==========================================

app.include_router(child_router)


# ==========================================
# IMAGE ROUTES
# ==========================================

app.include_router(image_router)


# ==========================================
# DASHBOARD ROUTES
# ==========================================

app.include_router(dashboard_router)


# ==========================================
# PHOTO REVIEW ROUTES
# ==========================================

app.include_router(photo_review_router)


# ==========================================
# MESSAGE ROUTES
# ==========================================

app.include_router(message_router)


# ==========================================
# WEBSOCKET ROUTES
# ==========================================

app.include_router(websocket_router)


# ==========================================
# APPLICATION STARTUP
# ==========================================

@app.on_event("startup")
def startup_event():
    print("===================================")
    print("ChildSafe API Started Successfully")
    print("Messaging System Registered")
    print("WebSocket System Registered")
    print("===================================")
@app.on_event("startup")
def check_child_routes():
    print("\n========== CHILD ROUTES ==========")

    for route in app.routes:
        if hasattr(route, "methods"):
            if "/children/" in route.path:
                print(route.methods, route.path)

    print("=================================\n")