from dataclasses import dataclass, field
from uuid import uuid4

from models import ArtifactType, ReadinessRule


@dataclass
class Artifact:
    id: str
    artifact_type: ArtifactType


@dataclass
class Case:
    id: str
    tenant_id: str
    reference: str | None
    artifacts: list[Artifact] = field(default_factory=list)
    ready: bool = False
    webhook_notified: bool = False


@dataclass
class Tenant:
    id: str
    name: str | None
    readiness_rule: ReadinessRule | None = None
    webhook_url: str | None = None


class InMemoryStore:
    def __init__(self) -> None:
        self.tenants: dict[str, Tenant] = {}
        self.cases: dict[str, Case] = {}

    def create_tenant(self, name: str | None) -> Tenant:
        tenant = Tenant(id=str(uuid4()), name=name)
        self.tenants[tenant.id] = tenant
        return tenant

    def get_tenant(self, tenant_id: str) -> Tenant | None:
        return self.tenants.get(tenant_id)

    def create_case(self, tenant_id: str, reference: str | None) -> Case:
        case = Case(id=str(uuid4()), tenant_id=tenant_id, reference=reference)
        self.cases[case.id] = case
        return case

    def get_case(self, case_id: str) -> Case | None:
        return self.cases.get(case_id)
