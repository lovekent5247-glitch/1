from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field  
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import json


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class UserCredentials(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCredentialsCreate(BaseModel):
    username: str
    password: str

class UserSettings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    default_domain: str = "vipmars.online"
    theme: str = "mars"  # classic, neon, mars
    brightness: int = 100  # 0-100
    animations_enabled: bool = True
    language: str = "en"  # en, ru, uk
    notifications_enabled: bool = True
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserSettingsUpdate(BaseModel):
    default_domain: Optional[str] = None
    theme: Optional[str] = None
    brightness: Optional[int] = None
    animations_enabled: Optional[bool] = None
    language: Optional[str] = None
    notifications_enabled: Optional[bool] = None

class NotificationMessage(BaseModel):
    title: str
    body: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def prepare_for_mongo(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data

def parse_from_mongo(item):
    if isinstance(item, dict):
        # Handle MongoDB ObjectId
        if '_id' in item:
            item['_id'] = str(item['_id'])
        
        for key, value in item.items():
            if isinstance(value, str) and key.endswith('_at'):
                try:
                    item[key] = datetime.fromisoformat(value)
                except:
                    pass
    return item

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "VIPMARS PWA Backend Active"}

@api_router.post("/credentials")
async def save_credentials(credentials: UserCredentialsCreate):
    """Save user credentials for auto-login"""
    try:
        # Check if credentials already exist
        existing = await db.credentials.find_one({"username": credentials.username})
        if existing:
            # Update existing credentials
            await db.credentials.update_one(
                {"username": credentials.username},
                {"$set": {"password": credentials.password}}
            )
            return {"message": "Credentials updated successfully"}
        else:
            # Create new credentials
            cred_dict = prepare_for_mongo(UserCredentials(**credentials.dict()).dict())
            await db.credentials.insert_one(cred_dict)
            return {"message": "Credentials saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/credentials/{username}")
async def get_credentials(username: str):
    """Get saved credentials for auto-login"""
    try:
        credentials = await db.credentials.find_one({"username": username})
        if credentials:
            parsed_creds = parse_from_mongo(credentials)
            return {
                "username": parsed_creds["username"],
                "password": parsed_creds["password"]
            }
        else:
            return {"username": None, "password": None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/settings/{user_id}")
async def save_settings(user_id: str, settings: UserSettingsUpdate):
    """Save user settings"""
    try:
        existing = await db.settings.find_one({"user_id": user_id})
        if existing:
            # Update existing settings
            update_data = {k: v for k, v in settings.dict().items() if v is not None}
            update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            await db.settings.update_one(
                {"user_id": user_id},
                {"$set": update_data}
            )
        else:
            # Create new settings
            settings_data = UserSettings(user_id=user_id, **settings.dict()).dict()
            settings_data = prepare_for_mongo(settings_data)
            await db.settings.insert_one(settings_data)
        return {"message": "Settings saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/settings/{user_id}")
async def get_settings(user_id: str):
    """Get user settings"""
    try:
        settings = await db.settings.find_one({"user_id": user_id})
        if settings:
            parsed_settings = parse_from_mongo(settings)
            return {
                "default_domain": parsed_settings.get("default_domain", "vipmars.online"),
                "theme": parsed_settings.get("theme", "mars"),
                "brightness": parsed_settings.get("brightness", 100),
                "animations_enabled": parsed_settings.get("animations_enabled", True),
                "language": parsed_settings.get("language", "en"),
                "notifications_enabled": parsed_settings.get("notifications_enabled", True)
            }
        else:
            # Return default settings
            return {
                "default_domain": "vipmars.online",
                "theme": "mars",
                "brightness": 100,
                "animations_enabled": True,
                "language": "en",
                "notifications_enabled": True
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/notification/test")
async def send_test_notification(notification: NotificationMessage):
    """Send a test notification (for manual testing)"""
    try:
        # Store notification in database for retrieval
        notif_dict = prepare_for_mongo(notification.dict())
        await db.notifications.insert_one(notif_dict)
        return {"message": "Test notification sent", "notification": notification.dict()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/notifications/latest")
async def get_latest_notifications(limit: int = 5):
    """Get latest notifications"""
    try:
        notifications = await db.notifications.find().sort("timestamp", -1).to_list(limit)
        return [parse_from_mongo(notif) for notif in notifications]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()