"""Designed proposals: photos → design brief (designer agent) → public page /p/{token} with tap-to-answer questions."""
import json
import secrets
from datetime import datetime, timedelta, date
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from ..auth import current_user
from ..common import TEMPLATES, setting as _setting, base_url as _base_url, rate_limit, upload_ok
from ..config import settings
from ..database import get_db
from ..models import Lead, Proposal, Activity, User, SiteEvent, Client
from ..schemas import ProposalIn, ProposalOut, BriefPatch, AnswersIn, PublishIn, SiteStats
from ..services import designer, places

router = APIRouter(tags=["proposals"])
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD = 8 * 1024 * 1024


def upload_dir(lead_id: int) -> Path:
    d = Path(settings.UPLOAD_DIR) / "leads" / str(lead_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


def photo_urls(lead_id: int) -> list[str]:
    d = upload_dir(lead_id)
    files = sorted([f for f in d.iterdir() if f.suffix.lower() in ALLOWED_EXT], key=lambda f: f.name)
    return [f"/uploads/leads/{lead_id}/{f.name}" for f in files]


def live_url(p: Proposal, base: str) -> str:
    if not p.published:
        return ""
    return f"https://{p.custom_domain}" if p.custom_domain else f"{base}/s/{p.slug}"


def _out(p: Proposal, base: str) -> ProposalOut:
    return ProposalOut(lead_id=p.lead_id, token=p.token, url=f"{base}/p/{p.token}", kind=p.kind, source=p.source, brief=json.loads(p.brief or "{}"),
                       photos=json.loads(p.photos or "[]"), answers=json.loads(p.answers or "{}"), views=p.views, last_viewed_at=p.last_viewed_at,
                       answered_at=p.answered_at, created_at=p.created_at, published=p.published, slug=p.slug, custom_domain=p.custom_domain,
                       live=json.loads(p.live or "{}"), site_url=live_url(p, base))


# ---------------- photos ----------------

@router.get("/api/leads/{lead_id}/photos")
def list_photos(lead_id: int, db: Session = Depends(get_db), _: User = Depends(current_user)):
    if not db.get(Lead, lead_id):
        raise HTTPException(404, "Lead not found")
    return {"photos": photo_urls(lead_id)}


@router.post("/api/leads/{lead_id}/photos")
async def upload_photos(lead_id: int, files: list[UploadFile] = File(...), db: Session = Depends(get_db), _: User = Depends(current_user)):
    """Upload the business's own photos / logo (jpg, png, webp; 8 MB each). These feed the designer and the page."""
    if not db.get(Lead, lead_id):
        raise HTTPException(404, "Lead not found")
    d = upload_dir(lead_id)
    saved = []
    for f in files:
        ext = Path(f.filename or "").suffix.lower()
        if ext not in ALLOWED_EXT:
            continue
        data = await f.read()
        if not upload_ok(ext, data, MAX_UPLOAD):  # extension + magic bytes + size
            continue
        name = f"up_{secrets.token_hex(4)}{ext}"
        (d / name).write_bytes(data)
        saved.append(name)
    _sync_photos(db, lead_id)
    return {"saved": saved, "photos": photo_urls(lead_id)}


@router.delete("/api/leads/{lead_id}/photos/{name}", status_code=204)
def delete_photo(lead_id: int, name: str, db: Session = Depends(get_db), _: User = Depends(current_user)):
    f = upload_dir(lead_id) / Path(name).name
    if f.is_file():
        f.unlink()
    _sync_photos(db, lead_id)


@router.post("/api/leads/{lead_id}/photos/google")
async def fetch_google_photos(lead_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Pull the business's own photos from its Google Maps listing (needs GOOGLE_PLACES_API_KEY)."""
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    try:
        pid, names = await places.photo_names(lead.place_id, lead.name, lead.city)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e
    except Exception as e:
        raise HTTPException(502, f"Google Places error: {e}") from e
    if pid and not lead.place_id:
        lead.place_id = pid
    saved = await places.download_photos(names, upload_dir(lead_id)) if names else []
    db.add(Activity(lead_id=lead.id, user_id=user.id, kind="note", content=f"جُلبت {len(saved)} صورة من قوقل"))
    db.commit()
    _sync_photos(db, lead_id)
    return {"saved": saved, "photos": photo_urls(lead_id)}


def _sync_photos(db: Session, lead_id: int) -> None:
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if p:
        p.photos = json.dumps(photo_urls(lead_id))
        db.commit()


# ---------------- proposal ----------------

@router.post("/api/leads/{lead_id}/proposal", response_model=ProposalOut)
async def create_proposal(lead_id: int, data: ProposalIn, request: Request, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Run the designer agent and (re)build the lead's proposal page. Safe to call again after adding photos or notes."""
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    d = upload_dir(lead_id)
    paths = [d / Path(u).name for u in photo_urls(lead_id)]
    try:
        brief, source = await designer.generate_brief(lead, paths, notes=data.notes, kind=data.kind, instagram_bio=data.instagram_bio)
    except Exception as e:  # API/network error → never block the salesperson
        brief, source = designer.preset_brief(lead, data.kind), f"preset (designer error: {type(e).__name__})"
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if not p:
        p = Proposal(lead_id=lead_id, token=secrets.token_urlsafe(18))
        db.add(p)
    p.kind = brief.kind
    p.brief = brief.model_dump_json()
    p.photos = json.dumps(photo_urls(lead_id))
    p.source = source[:20]
    db.add(Activity(lead_id=lead.id, user_id=user.id, kind="note", content=f"أُنشئ عرض التصميم ({source}) — {brief.mood}\n{brief.design_rationale}"))
    db.commit(); db.refresh(p)
    return _out(p, _base_url(request))


@router.get("/api/leads/{lead_id}/proposal", response_model=ProposalOut)
def get_proposal(lead_id: int, request: Request, db: Session = Depends(get_db), _: User = Depends(current_user)):
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if not p:
        raise HTTPException(404, "No proposal yet")
    return _out(p, _base_url(request))


@router.patch("/api/leads/{lead_id}/proposal", response_model=ProposalOut)
def edit_proposal(lead_id: int, data: BriefPatch, request: Request, db: Session = Depends(get_db), _: User = Depends(current_user)):
    """Hand-edit any brief field (headline, prices, palette...) after generation."""
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if not p:
        raise HTTPException(404, "No proposal yet")
    merged = {**json.loads(p.brief or "{}"), **data.brief}
    try:
        brief = designer.Brief.model_validate(merged)  # keeps the page renderable
    except Exception as e:
        raise HTTPException(422, f"Invalid brief: {e}") from e
    p.brief = brief.model_dump_json(); p.kind = brief.kind
    db.commit(); db.refresh(p)
    return _out(p, _base_url(request))


# ---------------- public ----------------

@router.get("/p/{token}", response_class=HTMLResponse, include_in_schema=False)
def public_proposal(token: str, request: Request, db: Session = Depends(get_db)):
    p = db.query(Proposal).filter(Proposal.token == token).first()
    if not p:
        raise HTTPException(404, "Not found")
    lead = p.lead
    now = datetime.utcnow()
    p.views += 1
    if not p.last_viewed_at or now - p.last_viewed_at > timedelta(hours=1):
        db.add(Activity(lead_id=lead.id, kind="note", content=f"👁 العميل فتح عرض التصميم (المرة {p.views})"))
    p.last_viewed_at = now
    if lead.status in ("new", "contacted"):
        lead.status = "demo_sent"
    db.commit()
    return _render(request, db, p, "proposal")


@router.post("/api/public/proposal/{token}/answers", dependencies=[Depends(rate_limit("answers", 10))])
def public_answers(token: str, data: AnswersIn, db: Session = Depends(get_db)):
    """Called by the proposal page when the client taps their choices. No auth (token is the secret)."""
    p = db.query(Proposal).filter(Proposal.token == token).first()
    if not p:
        raise HTTPException(404, "Not found")
    lead = p.lead
    p.answers = data.model_dump_json()
    p.answered_at = datetime.utcnow()
    lines = ["🎯 العميل أجاب على أسئلة العرض:", f"- النمط: {data.style or '-'}", f"- الأهم: {'، '.join(data.priorities) or '-'}", f"- التوقيت: {data.timing or '-'}"]
    if data.notes:
        lines.append(f"- ملاحظات: {data.notes}")
    if data.wants_start:
        lines.append("- ✅ ضغط «أبغى أبدأ»")
    db.add(Activity(lead_id=lead.id, kind="note", content="\n".join(lines)))
    if data.timing == "not_interested":
        lead.status = "lost" if lead.status not in ("won",) else lead.status
    elif data.wants_start or data.timing in ("this_week", "this_month"):
        if lead.status not in ("won", "lost", "do_not_contact"):
            lead.status = "negotiating"
            lead.priority = 1
            lead.next_follow_up = date.today()
    elif lead.status in ("new", "contacted", "demo_sent"):
        lead.status = "replied"
        lead.next_follow_up = date.today() + timedelta(days=1)
    db.commit()
    return {"ok": True}


# ---------------- live site (publish) ----------------

def _render(request: Request, db: Session, p: Proposal, mode: str):
    lead = p.lead
    brief = json.loads(p.brief or "{}")
    live = json.loads(p.live or "{}")
    return TEMPLATES.TemplateResponse(request, "proposal.html", {
        "mode": mode, "brief": brief, "photos": json.loads(p.photos or "[]"), "lead": lead, "token": p.token, "slug": p.slug, "live": live,
        "answers": json.loads(p.answers or "{}"), "sender": _setting(db, "sender_name", settings.SENDER_NAME),
        "price": _setting(db, "default_price", str(settings.DEFAULT_PRICE_SAR)), "alt_palettes": designer.ALT_PALETTES,
        "wa_phone": _setting(db, "sender_phone", "") or lead.phone, "biz_phone": live.get("phone") or lead.phone,
        "referral_code": (lead.client.referral_code if lead.client else ""),
    })


@router.post("/api/leads/{lead_id}/proposal/publish", response_model=ProposalOut)
def publish(lead_id: int, data: PublishIn, request: Request, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Turn the approved proposal into the client's live website: /s/<slug>, or their own domain pointed at this server."""
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if not p:
        raise HTTPException(404, "No proposal yet")
    clash = db.query(Proposal).filter(Proposal.slug == data.slug, Proposal.id != p.id).first()
    if clash:
        raise HTTPException(409, "Slug already used")
    if data.custom_domain and db.query(Proposal).filter(Proposal.custom_domain == data.custom_domain, Proposal.id != p.id).first():
        raise HTTPException(409, "Domain already used")
    p.slug, p.custom_domain, p.live = data.slug, data.custom_domain, data.live.model_dump_json()
    p.published, p.published_at = True, datetime.utcnow()
    base = _base_url(request)
    url = live_url(p, base)
    if p.lead.client:
        p.lead.client.site_url = url
        p.lead.client.domain = data.custom_domain or ""
        if p.lead.client.status == "onboarding":
            p.lead.client.status = "active"
    db.add(Activity(lead_id=lead_id, user_id=user.id, kind="note", content=f"🚀 نُشر الموقع: {url}"))
    db.commit(); db.refresh(p)
    _domain_cache.clear()
    return _out(p, base)


@router.post("/api/leads/{lead_id}/proposal/unpublish", response_model=ProposalOut)
def unpublish(lead_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(current_user)):
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if not p:
        raise HTTPException(404, "No proposal yet")
    p.published = False
    db.add(Activity(lead_id=lead_id, user_id=user.id, kind="note", content="⏸ أُوقف نشر الموقع"))
    db.commit(); db.refresh(p); _domain_cache.clear()
    return _out(p, _base_url(request))


@router.get("/s/{slug}", response_class=HTMLResponse, include_in_schema=False)
def live_site(slug: str, request: Request, db: Session = Depends(get_db)):
    p = db.query(Proposal).filter(Proposal.slug == slug, Proposal.published == True).first()  # noqa: E712
    if not p:
        raise HTTPException(404, "Not found")
    db.add(SiteEvent(proposal_id=p.id, kind="view")); db.commit()
    return _render(request, db, p, "live")


_domain_cache: dict[str, bool] = {}
_DOMAIN_CACHE_MAX = 2000  # arbitrary Host headers must not grow memory without bound


def is_custom_domain(host: str) -> bool:
    """Cheap check used by the SPA catch-all on every request; cached until the next publish."""
    if len(host) > 253:
        return False
    if host in _domain_cache:
        return _domain_cache[host]
    from ..database import SessionLocal
    with SessionLocal() as db:
        hit = db.query(Proposal.id).filter(Proposal.custom_domain == host, Proposal.published == True).first() is not None  # noqa: E712
    if len(_domain_cache) >= _DOMAIN_CACHE_MAX:
        _domain_cache.clear()
    _domain_cache[host] = hit
    return hit


def render_live_by_domain(host: str, request: Request, db: Session):
    p = db.query(Proposal).filter(Proposal.custom_domain == host, Proposal.published == True).first()  # noqa: E712
    if not p:
        raise HTTPException(404, "Not found")
    db.add(SiteEvent(proposal_id=p.id, kind="view")); db.commit()
    return _render(request, db, p, "live")


@router.post("/api/public/site/{slug}/event", status_code=204, dependencies=[Depends(rate_limit("site_event", 60))])
def site_event(slug: str, kind: str, db: Session = Depends(get_db)):
    """Beacon from the live site: a visitor tapped WhatsApp / call / map / form."""
    if kind not in ("wa", "call", "map", "form"):
        raise HTTPException(400, "bad kind")
    p = db.query(Proposal).filter(Proposal.slug == slug, Proposal.published == True).first()  # noqa: E712
    if not p:
        raise HTTPException(404, "Not found")
    db.add(SiteEvent(proposal_id=p.id, kind=kind)); db.commit()


def _stats(p: Proposal, base: str, months: int) -> SiteStats:
    from collections import defaultdict
    buckets: dict[str, dict] = defaultdict(lambda: {"view": 0, "wa": 0, "call": 0, "map": 0, "form": 0})
    for ev in p.events:
        buckets[ev.created_at.strftime("%Y-%m")][ev.kind] += 1
    periods = sorted(buckets.keys(), reverse=True)[:months]
    this = datetime.utcnow().strftime("%Y-%m")
    return SiteStats(slug=p.slug, url=live_url(p, base), custom_domain=p.custom_domain,
                     months=[{"period": k, **buckets[k]} for k in periods], this_month={"period": this, **buckets[this]})


@router.get("/api/leads/{lead_id}/site/stats", response_model=SiteStats)
def lead_site_stats(lead_id: int, request: Request, months: int = 6, db: Session = Depends(get_db), _: User = Depends(current_user)):
    p = db.query(Proposal).filter(Proposal.lead_id == lead_id).first()
    if not p or not p.published:
        raise HTTPException(404, "Site not published")
    return _stats(p, _base_url(request), months)


@router.get("/api/clients/{cid}/stats", response_model=SiteStats)
def client_site_stats(cid: int, request: Request, months: int = 6, db: Session = Depends(get_db), _: User = Depends(current_user)):
    c = db.get(Client, cid)
    if not c or not c.lead or not c.lead.proposal or not c.lead.proposal.published:
        raise HTTPException(404, "Site not published")
    return _stats(c.lead.proposal, _base_url(request), months)
