from uuid import UUID

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Tenant, TenantMembership
from app.db.session import get_db
from app.services.supabase_auth import get_supabase_client

security = HTTPBearer()


def get_current_user(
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

    return result.user


def get_current_tenant(
    x_tenant_slug: str = Header(alias="X-Tenant-Slug"),
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Tenant:
    tenant = db.scalars(
        select(Tenant)
        .join(TenantMembership)
        .where(
            Tenant.slug == x_tenant_slug,
            TenantMembership.user_id == UUID(str(user.id)),
        )
    ).first()

    if tenant is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this tenant",
        )

    return tenant