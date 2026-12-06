from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.schemas.auth import SignInRequest, SignUpRequest
from app.services.supabase_auth import get_supabase_client

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer()


@router.post("/sign-up", status_code=status.HTTP_201_CREATED)
def sign_up(payload: SignUpRequest):
    try:
        result = get_supabase_client().auth.sign_up(
            {
                "email": payload.email,
                "password": payload.password,
                "options": {
                    "data": {
                        "display_name": payload.display_name,
                    }
                },
            }
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if result.user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to create user",
        )

    return {
        "user_id": str(result.user.id),
        "email": result.user.email,
        "email_confirmation_required": result.session is None,
    }


@router.post("/sign-in")
def sign_in(payload: SignInRequest):
    try:
        result = get_supabase_client().auth.sign_in_with_password(
            {
                "email": payload.email,
                "password": payload.password,
            }
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        ) from exc

    if result.session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email verification is required before sign-in",
        )

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
        "token_type": "bearer",
        "expires_in": result.session.expires_in,
    }


@router.get("/me")
def get_me(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    try:
        result = get_supabase_client().auth.get_user(
            credentials.credentials
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
        ) from exc

    user = result.user

    return {
        "user_id": str(user.id),
        "email": user.email,
        "display_name": user.user_metadata.get("display_name"),
    }