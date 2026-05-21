import logging
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, status

from models import (
    TENANT_HEADER,
    AddArtifactRequest,
    ArtifactResponse,
    CaseResponse,
    CreateCaseRequest,
    CreateTenantRequest,
    ReadinessRule,
    TenantResponse,
    WebhookConfigRequest,
    WebhookConfigResponse,
)
from readiness import apply_artifact_and_maybe_notify
from store import Artifact, InMemoryStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Case Readiness System")
store = InMemoryStore()


def get_tenant_id(x_tenant_id: str = Header(alias=TENANT_HEADER)) -> str:
    return x_tenant_id


def require_tenant(tenant_id: str = Depends(get_tenant_id)) -> str:
    if store.get_tenant(tenant_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tenant {tenant_id} not found",
        )
    return tenant_id


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post(
    "/tenants",
    response_model=TenantResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tenant(body: CreateTenantRequest) -> TenantResponse:
    tenant = store.create_tenant(body.name)
    return TenantResponse(id=tenant.id, name=tenant.name)


@app.put("/tenants/{tenant_id}/readiness-rules", response_model=ReadinessRule)
async def configure_readiness_rules(
    tenant_id: str, body: ReadinessRule
) -> ReadinessRule:
    tenant = store.get_tenant(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")
    tenant.readiness_rule = body
    return body


@app.put(
    "/tenants/{tenant_id}/webhook",
    response_model=WebhookConfigResponse,
)
async def configure_webhook(
    tenant_id: str, body: WebhookConfigRequest
) -> WebhookConfigResponse:
    tenant = store.get_tenant(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")
    tenant.webhook_url = str(body.url)
    return WebhookConfigResponse(url=tenant.webhook_url)


@app.post(
    "/cases",
    response_model=CaseResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_case(
    body: CreateCaseRequest,
    tenant_id: str = Depends(require_tenant),
) -> CaseResponse:
    case = store.create_case(tenant_id, body.reference)
    return CaseResponse(
        id=case.id,
        tenant_id=case.tenant_id,
        reference=case.reference,
        ready=case.ready,
    )


@app.post(
    "/cases/{case_id}/artifacts",
    response_model=ArtifactResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_artifact(
    case_id: str,
    body: AddArtifactRequest,
    tenant_id: str = Depends(require_tenant),
) -> ArtifactResponse:
    case = store.get_case(case_id)
    if case is None or case.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Case not found")

    tenant = store.get_tenant(tenant_id)
    assert tenant is not None

    artifact = Artifact(id=str(uuid4()), artifact_type=body.artifact_type)
    case_ready = apply_artifact_and_maybe_notify(tenant, case, artifact)

    return ArtifactResponse(
        id=artifact.id,
        case_id=case.id,
        artifact_type=artifact.artifact_type,
        case_ready=case_ready,
    )
