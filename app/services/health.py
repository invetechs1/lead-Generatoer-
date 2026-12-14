"""Client health: churn-risk flags and the proposal funnel."""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from ..models import Proposal, Agreement


def risk_flags(c) -> list[str]:
    """Reasons a paying client might churn. Empty list = healthy. Only for onboarding/active clients."""
    if c.status not in ("active", "onboarding"):
        return []
    flags: list[str] = []
    now = datetime.utcnow()
    if any(i.status == "overdue" for i in c.invoices):
        flags.append("فاتورة متأخرة")
    unpaid = [i for i in c.invoices if i.status in ("unpaid", "overdue")]
    if len(unpaid) >= 2:
        flags.append("فاتورتان بدون سداد")
    prop = c.lead.proposal if c.lead else None
    if prop and prop.published:
        recent = [e for e in prop.events if e.created_at >= now - timedelta(days=30)]
        if prop.published_at and prop.published_at < now - timedelta(days=30) and not recent:
            flags.append("الموقع بدون زيارات 30 يومًا")
        elif recent and not any(e.kind in ("wa", "call") for e in recent) and len(recent) >= 20:
            flags.append("زيارات بدون تواصل")
    elif c.status == "active" and c.created_at < now - timedelta(days=7) and not c.site_url:
        flags.append("نشط بدون موقع منشور")
    if c.agreement and not c.agreement.accepted_at and c.created_at < now - timedelta(days=7):
        flags.append("الاتفاقية غير موقّعة")
    if c.lead:
        last = max([a.created_at for a in c.lead.activities] or [c.created_at])
        if last < now - timedelta(days=45):
            flags.append("بدون أي تواصل 45 يومًا")
    return flags


def proposal_funnel(db: Session) -> dict:
    total = db.query(Proposal).count()
    opened = db.query(Proposal).filter(Proposal.views > 0).count()
    answered = db.query(Proposal).filter(Proposal.answered_at.isnot(None)).count()
    signed = db.query(Agreement).filter(Agreement.accepted_at.isnot(None)).count()
    published = db.query(Proposal).filter(Proposal.published == True).count()  # noqa: E712
    return {"created": total, "opened": opened, "answered": answered, "signed": signed, "published": published}
