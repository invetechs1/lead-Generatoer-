import os
import sys
from datetime import date, datetime, timedelta

os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["ADMIN_PASSWORD"] = "TestPass123!"
os.environ["SCHEDULER_ENABLED"] = "0"
if os.path.exists("test.db") and "app.main" not in sys.modules:
    os.remove("test.db")

import pytest
from fastapi.testclient import TestClient

from app.common import limiter
from app.config import settings
from app.services import scoring

settings.UPLOAD_DIR = "./test_uploads"


class L:
    def __init__(self, **kw):
        self.__dict__.update(dict(status="new", sector="", reviews=None, rating=None, website="", site_score=None, proposal=None, next_follow_up=None, priority=2, last_contacted_at=None))
        self.__dict__.update(kw)


def test_scoring_orders_leads_sensibly():
    hot = scoring.score(L(sector="عيادات", reviews=300, rating=4.8, website="", status="negotiating", priority=1))
    cold = scoring.score(L(sector="تجزئة", reviews=0, website="https://good.example", site_score=95))
    dead = scoring.score(L(status="lost", sector="عيادات", reviews=300))
    assert hot > 80 and cold < 15 and dead == 0
    weak = scoring.score(L(sector="مطاعم", website="https://x.example", site_score=30))
    none = scoring.score(L(sector="مطاعم", website=""))
    assert none > weak > scoring.score(L(sector="مطاعم", website="https://x.example", site_score=90))
    assert scoring.next_action(L(status="new")) == ("first_message", "أرسل الرسالة الأولى")
    assert scoring.next_action(L(status="contacted", last_contacted_at=datetime.utcnow() - timedelta(days=3)))[0] == "follow_up"
    assert scoring.next_action(L(status="contacted", last_contacted_at=datetime.utcnow()))[0] == "wait"
    assert scoring.next_action(L(status="negotiating"))[0] == "send_agreement"


@pytest.fixture(scope="module")
def client():
    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def auth(client):
    r = client.post("/api/auth/login", json={"email": "admin@bassir.net", "password": "TestPass123!"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def test_queue_and_scored_lead_output(client, auth):
    limiter.reset()
    client.put("/api/settings", json={"sender_phone": "966555000111", "daily_send_cap": 100}, headers=auth)
    a = client.post("/api/leads", json={"name": "عيادة النخبة", "phone": "0561110000", "city": "الرياض", "sector": "عيادات", "reviews": 400, "rating": 4.8}, headers=auth).json()
    b = client.post("/api/leads", json={"name": "محل هدايا", "phone": "0561110001", "city": "جدة", "sector": "تجزئة", "website": "https://gifts.example"}, headers=auth).json()
    assert a["score"] > b["score"] and a["next_action"] == "first_message" and a["next_action_label"]
    q = client.get("/api/queue?limit=5", headers=auth).json()
    assert q[0]["id"] == a["id"] and all("next_action_label" in x for x in q)
    # a lead messaged today is 'wait' and drops out of the queue
    client.post(f"/api/leads/{b['id']}/send", json={"body": "hi"}, headers=auth)
    assert b["id"] not in [x["id"] for x in client.get("/api/queue", headers=auth).json()]
    items = client.get("/api/leads", headers=auth).json()["items"]
    assert all("score" in i for i in items)


def test_inbound_and_referral_programme(client, auth):
    limiter.reset()
    # landing pages render; referral landing names the referrer
    assert "اطلب نموذج موقعك" in client.get("/go").text
    lead = client.post("/api/leads", json={"name": "مطعم الذهبي", "phone": "0561112222", "city": "الرياض", "sector": "مطاعم"}, headers=auth).json()
    c = client.post("/api/clients", json={"lead_id": lead["id"], "company": "مطعم الذهبي", "phone": "0561112222"}, headers=auth).json()
    assert c["referral_code"] and c["credit_months"] == 0
    link = client.get(f"/api/clients/{c['id']}/referral-link", headers=auth).json()
    assert link["url"].endswith("/r/" + c["referral_code"])
    html = client.get(f"/r/{c['referral_code']}").text
    assert "بترشيح من مطعم الذهبي" in html and f'value="{c["referral_code"]}"' in html
    assert "بترشيح" not in client.get("/r/unknowncode").text  # unknown code → plain landing, no 404

    # honeypot → silently ignored
    assert client.post("/api/public/lead", json={"name": "bot", "phone": "0561113333", "website": "http://spam"}).json() == {"ok": True}
    assert client.get("/api/leads?q=bot", headers=auth).json()["total"] == 0
    # real inbound via referral
    r = client.post("/api/public/lead", json={"name": "كافيه السحاب", "phone": "0561114444", "city": "الدمام", "sector": "مطاعم", "contact": "أبو خالد", "notes": "نبغى منيو", "ref": c["referral_code"]})
    assert r.status_code == 200 and r.json()["id"]
    new = client.get(f"/api/leads/{r.json()['id']}", headers=auth).json()
    assert new["source"] == "referral" and new["referred_by"] == c["id"] and new["priority"] == 1 and new["status"] == "replied" and new["next_follow_up"] == date.today().isoformat()
    assert client.post("/api/public/lead", json={"name": "x", "phone": "123"}).status_code == 422
    # duplicate phone → existing lead bumped, not duplicated
    r2 = client.post("/api/public/lead", json={"name": "كافيه السحاب", "phone": "0561114444"})
    assert r2.json().get("existing") is True
    # referrer sees the new referral in their timeline; converting the referral credits a free month
    acts = client.get(f"/api/leads/{lead['id']}/activities", headers=auth).json()
    assert any("إحالة جديدة" in a["content"] for a in acts)
    client.post("/api/clients", json={"lead_id": new["id"], "company": "كافيه السحاب", "phone": "0561114444"}, headers=auth)
    ref = [x for x in client.get("/api/clients", headers=auth).json() if x["id"] == c["id"]][0]
    assert ref["credit_months"] == 1
    # the credit is consumed by billing as a zero, already-paid invoice
    client.patch(f"/api/clients/{c['id']}", json={"status": "active"}, headers=auth)
    from app.database import SessionLocal
    from app.services import scheduler
    with SessionLocal() as db:
        scheduler.run_daily_jobs(db, today=date(2027, 1, 1))
    ref = [x for x in client.get("/api/clients", headers=auth).json() if x["id"] == c["id"]][0]
    free = [i for i in ref["invoices"] if i["period"] == "2027-01"][0]
    assert free["amount"] == 0 and free["status"] == "paid" and free["paid_via"] == "credit" and ref["credit_months"] == 0
    # growth stats + referral placeholder
    g = client.get("/api/dashboard/growth", headers=auth).json()
    assert g["referrals"]["leads"] == 1 and g["leads_by_source"].get("referral") == 1 and "created" in g["funnel"]
    tpl = [t for t in client.get("/api/templates", headers=auth).json() if "تقرير شهري" in t["name"]][0]
    from app.models import Lead
    from app.services import whatsapp
    with SessionLocal() as db:
        msg = whatsapp.render(tpl["body"], db.get(Lead, lead["id"]), base_url="https://x.test")
    assert "https://x.test/r/" + c["referral_code"] in msg
    # rate limit on the public form
    codes = [client.post("/api/public/lead", json={"name": "n", "phone": "05611155%02d" % i}, headers={"X-Forwarded-For": "203.0.113.50"}).status_code for i in range(7)]
    assert 429 in codes
    limiter.reset()


def test_risk_flags_and_agent_stats(client, auth):
    lead = client.post("/api/leads", json={"name": "صالون قديم", "phone": "0561116666", "city": "الرياض", "sector": "تجميل"}, headers=auth).json()
    c = client.post("/api/clients", json={"lead_id": lead["id"], "company": "صالون قديم", "phone": "0561116666", "start_date": "2026-01-10", "billing_day": 15, "status": "active"}, headers=auth).json()
    from app.database import SessionLocal
    from app.services import scheduler
    with SessionLocal() as db:
        scheduler.run_daily_jobs(db, today=date(2026, 6, 1))  # marks the January invoice overdue
    me = [x for x in client.get("/api/clients", headers=auth).json() if x["id"] == c["id"]][0]
    assert "فاتورة متأخرة" in me["risk"]
    g = client.get("/api/dashboard/growth", headers=auth).json()
    assert any(x["id"] == c["id"] for x in g["at_risk"])
    d = client.get("/api/digest", headers=auth).json()
    assert d["counts"]["at_risk"] >= 1 and "معرّضون للإلغاء" in d["text"]
    agents = client.get("/api/dashboard/agents", headers=auth).json()
    assert agents and agents[0]["name"] and "win_rate" in agents[0]
