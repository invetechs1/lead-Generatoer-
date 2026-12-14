"""Growth: today's queue (scored leads), inbound/referral landing, churn risks, proposal funnel, agent stats."""
import secrets
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth import current_user, admin_only
from ..common import TEMPLATES, setting, base_url, rate_limit
from ..config import settings
from ..database import get_db
from ..models import Lead, Client, Activity, User
from ..schemas import LeadOut, InboundLeadIn
from ..services import scoring, health

router = APIRouter(tags=["growth"])


def lead_out(lead: Lead) -> LeadOut:
    out = LeadOut.model_validate(lead)
    out.score = scoring.score(lead)
    out.next_action, out.next_action_label = scoring.next_action(lead)
    return out


@router.get("/api/queue", response_model=list[LeadOut])
def today_queue(limit: int = 20, db: Session = Depends(get_db), _: User = Depends(current_user)):
    """The leads to work on today, best first: highest score, actionable (not 'wait'), capped."""
    leads = db.query(Lead).filter(Lead.status.notin_(["won", "lost", "do_not_contact"])).all()
    ranked = sorted((lead_out(l) for l in leads), key=lambda o: (-o.score, o.next_follow_up or date.max, o.id))
    return [o for o in ranked if o.next_action not in ("wait", "none")][:max(1, min(limit, 100))]


@router.get("/api/dashboard/growth")
def growth_stats(db: Session = Depends(get_db), _: User = Depends(current_user)):
    clients = db.query(Client).filter(Client.status.in_(["active", "onboarding"])).all()
    at_risk = [{"id": c.id, "company": c.company, "risk": health.risk_flags(c)} for c in clients]
    at_risk = [c for c in at_risk if c["risk"]]
    by_source = {s: n for s, n in db.query(Lead.source, func.count(Lead.id)).group_by(Lead.source)}
    return {"funnel": health.proposal_funnel(db), "at_risk": at_risk, "leads_by_source": by_source,
            "referrals": {"leads": db.query(Lead).filter(Lead.referred_by.isnot(None)).count(), "credits": sum(c.credit_months for c in clients)}}


@router.get("/api/dashboard/agents")
def agent_stats(days: int = 30, db: Session = Depends(get_db), _: User = Depends(admin_only)):
    since = datetime.utcnow() - timedelta(days=days)
    out = []
    for u in db.query(User).filter(User.is_active == True).all():  # noqa: E712
        sent = db.query(func.count(Activity.id)).filter(Activity.user_id == u.id, Activity.kind == "whatsapp", Activity.created_at >= since).scalar() or 0
        owned = db.query(Lead).filter(Lead.owner_id == u.id).all()
        replied = sum(1 for l in owned if l.status in ("replied", "demo_sent", "negotiating", "won"))
        won = sum(1 for l in owned if l.status == "won")
        out.append({"id": u.id, "name": u.name, "role": u.role, "sent": sent, "leads": len(owned), "replied": replied, "won": won, "win_rate": round(won / len(owned) * 100, 1) if owned else 0.0})
    return sorted(out, key=lambda x: -x["sent"])


# ---------------- inbound + referral landing ----------------

def _landing(request: Request, db: Session, ref_client: Client | None, state: str = ""):
    return TEMPLATES.TemplateResponse(request, "landing.html", {
        "sender": setting(db, "sender_name", settings.SENDER_NAME), "sender_phone": setting(db, "sender_phone"),
        "price": setting(db, "default_price", str(settings.DEFAULT_PRICE_SAR)), "ref": ref_client, "state": state,
        "demo_url": setting(db, "demo_url", settings.DEMO_URL) or f"{base_url(request)}/demo/restaurant",
    })


@router.get("/go", response_class=HTMLResponse, include_in_schema=False)
def landing(request: Request, db: Session = Depends(get_db)):
    return _landing(request, db, None, request.query_params.get("state", ""))


@router.get("/r/{code}", response_class=HTMLResponse, include_in_schema=False)
def referral_landing(code: str, request: Request, db: Session = Depends(get_db)):
    c = db.query(Client).filter(Client.referral_code == code.lower()).first()
    return _landing(request, db, c, request.query_params.get("state", ""))


@router.post("/api/public/lead", dependencies=[Depends(rate_limit("inbound_lead", 5))])
def inbound_lead(data: InboundLeadIn, request: Request, db: Session = Depends(get_db)):
    """Form on /go and /r/<code>: creates a hot lead (priority 1, follow-up today). Honeypot field silently ignored."""
    if data.website:
        return {"ok": True}
    ref = db.query(Client).filter(Client.referral_code == data.ref.lower()).first() if data.ref else None
    existing = db.query(Lead).filter(Lead.phone == data.phone).first()
    note = f"📥 طلب وارد من صفحة العرض: {data.contact or '-'} · {data.notes or '-'}" + (f" · بإحالة من {ref.company}" if ref else "")
    if existing:
        existing.priority = 1; existing.next_follow_up = date.today()
        if existing.status in ("new", "contacted", "demo_sent"):
            existing.status = "replied"
        if ref and not existing.referred_by and not existing.client:
            existing.referred_by = ref.id
        db.add(Activity(lead_id=existing.id, kind="reply", content=note)); db.commit()
        return {"ok": True, "existing": True}
    lead = Lead(name=data.name.strip(), phone=data.phone, city=data.city.strip(), sector=data.sector.strip(), notes=(data.contact + " — " if data.contact else "") + data.notes,
                source="referral" if ref else "inbound", status="replied", priority=1, next_follow_up=date.today(), referred_by=ref.id if ref else None)
    db.add(lead); db.flush()
    db.add(Activity(lead_id=lead.id, kind="reply", content=note))
    if ref and ref.lead_id:
        db.add(Activity(lead_id=ref.lead_id, kind="note", content=f"🔗 إحالة جديدة من {ref.company}: {lead.name} ({lead.phone})"))
    db.commit()
    return {"ok": True, "id": lead.id}


@router.get("/api/clients/{cid}/referral-link")
def referral_link(cid: int, request: Request, db: Session = Depends(get_db), _: User = Depends(current_user)):
    c = db.get(Client, cid)
    if not c:
        raise HTTPException(404, "Client not found")
    if not c.referral_code:
        c.referral_code = secrets.token_urlsafe(6).replace("-", "x").replace("_", "y").lower(); db.commit()
    return {"url": f"{base_url(request)}/r/{c.referral_code}", "code": c.referral_code, "credit_months": c.credit_months}
