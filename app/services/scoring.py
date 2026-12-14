"""Lead scoring (0-100) and the suggested next action — drives the daily queue so the 40 messages a day go to the
leads most likely to pay. Pure functions over the ORM objects; cheap enough to compute per list page."""
from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path

_TIERS: dict[str, int] | None = None


def sector_tier(sector: str) -> int:
    global _TIERS
    if _TIERS is None:
        try:
            data = json.loads((Path(__file__).resolve().parent.parent.parent / "data" / "targets.json").read_text(encoding="utf-8"))
            _TIERS = {s["sector"]: s["tier"] for s in data["sectors"]}
        except Exception:
            _TIERS = {}
    for name, tier in _TIERS.items():
        if name and name in (sector or ""):
            return tier
    return 3


def score(lead) -> int:
    if lead.status in ("won", "lost", "do_not_contact"):
        return 0
    s = 0
    s += {1: 30, 2: 20, 3: 10}[sector_tier(lead.sector)]
    reviews = int(lead.reviews or 0)
    if reviews:
        s += min(20, int(math.log10(reviews + 1) * 8))  # 10 reviews ≈ 8, 100 ≈ 16, 1000 → 20
    if lead.rating is not None and float(lead.rating) >= 4.5:
        s += 5
    if not lead.website:
        s += 15
    elif lead.site_score is not None and lead.site_score < 60:
        s += 12
    prop = getattr(lead, "proposal", None)
    if prop:
        s += 5
        if prop.views:
            s += 10
        if prop.answered_at:
            s += 15
            try:
                ans = json.loads(prop.answers or "{}")
                if ans.get("wants_start") or ans.get("timing") in ("this_week", "this_month"):
                    s += 20
                if ans.get("timing") == "not_interested":
                    s -= 40
            except ValueError:
                pass
    s += {"new": 0, "contacted": 2, "replied": 10, "demo_sent": 6, "negotiating": 15}.get(lead.status, 0)
    if lead.next_follow_up and lead.next_follow_up <= date.today():
        s += 5
    if lead.priority == 1:
        s += 5
    return max(0, min(100, s))


def next_action(lead) -> tuple[str, str]:
    """(key, Arabic label). Keys: first_message | follow_up | ask_opinion | call_now | send_agreement | wait | none"""
    if lead.status in ("won", "lost", "do_not_contact"):
        return "none", ""
    prop = getattr(lead, "proposal", None)
    now = datetime.utcnow()
    if prop and prop.answered_at:
        try:
            ans = json.loads(prop.answers or "{}")
        except ValueError:
            ans = {}
        if ans.get("wants_start") or ans.get("timing") in ("this_week", "this_month"):
            return "call_now", "اتصل الآن وأغلق الصفقة — طلب البدء"
        if ans.get("timing") == "not_interested":
            return "wait", "غير مهتم حاليًا — متابعة بعد شهرين"
        return "send_agreement", "أجاب على العرض — أرسل الاتفاقية والفاتورة"
    if lead.status == "negotiating":
        return "send_agreement", "في التفاوض — أرسل الاتفاقية"
    if prop and prop.views and not prop.answered_at:
        if prop.last_viewed_at and now - prop.last_viewed_at < timedelta(days=3):
            return "ask_opinion", "فتح العرض ولم يجب — اسأله عن رأيه"
        return "follow_up", "فتح العرض قبل أيام — متابعة"
    if lead.status == "new":
        return "first_message", "أرسل الرسالة الأولى"
    if lead.status in ("contacted", "demo_sent"):
        if lead.last_contacted_at and now - lead.last_contacted_at >= timedelta(days=2):
            return "follow_up", "لم يرد منذ يومين — متابعة"
        return "wait", "أُرسلت رسالة حديثًا — انتظر الرد"
    if lead.status == "replied":
        return "ask_opinion", "رد عليك — أرسل العرض المصمم أو اتصل"
    return "follow_up", "متابعة"
