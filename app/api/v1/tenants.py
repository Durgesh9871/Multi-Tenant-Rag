from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_tenant, get_current_user
from app.db.models import Profile, Tenant, TenantMembership
from app.db.session import get_db
from app.schemas.tenant import CreateTenantRequest

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_tenant(
    payload: CreateTenantRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = UUID(str(user.id))

    profile = db.get(Profile, user_id)

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile was not created. Please sign in again.",
        )

    tenant = Tenant(
        name=payload.name,
        slug=payload.slug,
    )

    try:
        db.add(tenant)
        db.flush()

        db.add(
            TenantMembership(
                tenant_id=tenant.id,
                user_id=user_id,
                role="owner",
            )
        )

        db.commit()
        db.refresh(tenant)

    except IntegrityError as exc:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tenant slug already exists",
        ) from exc

    return {
        "tenant_id": str(tenant.id),
        "name": tenant.name,
        "slug": tenant.slug,
        "role": "owner",
    }


@router.get("/current")
def get_current_tenant_details(
    tenant: Tenant = Depends(get_current_tenant),
):
    return {
        "tenant_id": str(tenant.id),
        "name": tenant.name,
        "slug": tenant.slug,
    }