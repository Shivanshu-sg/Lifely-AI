from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ProfileCreate(BaseModel):
    display_name: str | None = None
    dob: datetime | None = None
    disability_type: str | None = None
    profession: str | None = None
    mobility_type: str | None = None
    assistive_device: str | None = None
    accessibility_notes: str | None = None
    routine_description: str | None = None


class ProfileUpdate(BaseModel):
    display_name: str | None = None
    dob: datetime | None = None
    disability_type: str | None = None
    profession: str | None = None
    mobility_type: str | None = None
    assistive_device: str | None = None
    accessibility_notes: str | None = None
    routine_description: str | None = None


class ProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    display_name: str | None
    dob: datetime | None
    disability_type: str | None
    profession: str | None
    mobility_type: str | None
    assistive_device: str | None
    accessibility_notes: str | None
    routine_description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }