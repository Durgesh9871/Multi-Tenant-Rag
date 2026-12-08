from pydantic import BaseModel, Field


class CreateTenantRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(
        min_length=3,
        max_length=100,
        pattern=r"^[a-z0-9-]+$",
    )