import logging
from collections import Counter

from models import ArtifactType, ReadinessRule
from store import Artifact, Case, Tenant

logger = logging.getLogger(__name__)


def count_artifacts(artifacts: list[Artifact]) -> Counter[ArtifactType]:
    return Counter(a.artifact_type for a in artifacts)


def is_case_ready(rule: ReadinessRule, artifacts: list[Artifact]) -> bool:
    counts = count_artifacts(artifacts)
    checks = [
        counts.get(condition.artifact_type, 0) >= condition.min_count
        for condition in rule.conditions
    ]
    if rule.operator == "and":
        return all(checks)
    return any(checks)


def notify_tenant_webhook(tenant: Tenant, case: Case) -> None:
    logger.info(
        "WEBHOOK: case %s ready for tenant %s -> %s",
        case.id,
        tenant.id,
        tenant.webhook_url or "(no webhook configured)",
    )


def apply_artifact_and_maybe_notify(
    tenant: Tenant, case: Case, artifact: Artifact
) -> bool:
    """Add artifact, evaluate readiness, fire webhook once when case becomes ready."""
    case.artifacts.append(artifact)
    if tenant.readiness_rule is None:
        return case.ready

    now_ready = is_case_ready(tenant.readiness_rule, case.artifacts)
    if now_ready and not case.ready:
        case.ready = True
        if not case.webhook_notified:
            notify_tenant_webhook(tenant, case)
            case.webhook_notified = True
    return case.ready
