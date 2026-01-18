from fastapi import APIRouter
from .auth import get_user

router = APIRouter()

@router.get("/auth/user")
async def get_user_info(token: str):
    return {
        "user": get_user(token),
        "message": "User information retrieved successfully",
        "status": "success"
    }