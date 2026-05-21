from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl

TENANT_HEADER = "X-Tenant-ID"


class ArtifactType(str, Enum):
    CALL = "call"
    DOCUMENT = "document"
    EMAIL = "email"


class RuleCondition(BaseModel):
    artifact_type: ArtifactType
    min_count: int = Field(ge=1)


class ReadinessRule(BaseModel):
    """Tenant readiness: all conditions (AND) or any condition (OR)."""

    operator: Literal["and", "or"]
    conditions: list[RuleCondition] = Field(min_length=1)


class CreateTenantRequest(BaseModel):
    name: str | None = None


class TenantResponse(BaseModel):
    id: str
    name: str | None


class WebhookConfigRequest(BaseModel):
    url: HttpUrl


class WebhookConfigResponse(BaseModel):
    url: str


class CreateCaseRequest(BaseModel):
    reference: str | None = None


class CaseResponse(BaseModel):
    id: str
    tenant_id: str
    reference: str | None
    ready: bool


class AddArtifactRequest(BaseModel):
    artifact_type: ArtifactType


class ArtifactResponse(BaseModel):
    id: str
    case_id: str
    artifact_type: ArtifactType
    case_ready: bool
