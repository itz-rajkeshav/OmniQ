from fastapi import APIRouter, Depends
from .auth import authenticate_google_user, GoogleAuthRequest, verify_user

router = APIRouter()


@router.post("/auth/google")
async def google_auth(request: GoogleAuthRequest):
    
    result = authenticate_google_user(request.id_token, request.email, request.name)
    return {
        "user": result["user"],
        "token": result["token"],
        "verified": result["verified"],
        "message": "Google authentication successful"
    }


@router.get("/auth/me")
async def get_current_user(user = Depends(verify_user)):
    return {
        "user": user,
        "message": "User retrieved successfully"
    }