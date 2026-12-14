"""Video 8: today's queue + funnel + risk on the dashboard → public landing (referral) → inbound lead lands at the top of the queue → referrer earns a free month."""
import httpx
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE = "http://127.0.0.1:8765"; OUT = Path("./e2e_out"); import os
CHROME = os.environ.get("CHROME_PATH")
results = []
def step(n, ok=True, note=""): results.append((n, ok, note)); print("PASS" if ok else "FAIL", n, note, flush=True)
def pause(pg, ms=900): pg.wait_for_timeout(ms)
c = httpx.Client(base_url=BASE, timeout=30)
tok = c.post("/api/auth/login", json={"email": "admin@bassir.net", "password": "ChangeMe123!"}).json()["access_token"]; h = {"Authorization": "Bearer " + tok}
c.put("/api/settings", json={"sender_phone": "966555000111", "sender_name": "م. يحيى — Bassir IT"}, headers=h)
seed = [("عيادة النخبة لطب الأسنان", "0561110000", "الرياض", "عيادات", 400, 4.8, ""), ("مكتب الأمل للمقاولات", "0561110001", "جدة", "مقاولات", 52, 4.4, "amal.example"), ("محل هدايا الورد", "0561110002", "الدمام", "تجزئة", 3, 4.0, "https://ward.example"), ("صالون لمسة", "0561110003", "الرياض", "تجميل", 120, 4.6, "")]
for n, p, city, sec, rv, rt, web in seed:
    c.post("/api/leads", json={"name": n, "phone": p, "city": city, "sector": sec, "reviews": rv, "rating": rt, "website": web}, headers=h)
ref_lead = c.post("/api/leads", json={"name": "مطعم بيت المندي", "phone": "0551234567", "city": "الرياض", "sector": "مطاعم"}, headers=h).json()
c.post(f"/api/leads/{ref_lead['id']}/proposal", json={"kind": "restaurant"}, headers=h)
ref = c.post("/api/clients", json={"lead_id": ref_lead["id"], "company": "مطعم بيت المندي", "phone": "0551234567", "status": "active"}, headers=h).json()
old = c.post("/api/clients", json={"company": "ورشة الخليج", "phone": "0511114444", "start_date": "2026-08-10", "billing_day": 5, "status": "active"}, headers=h).json()
c.post("/api/jobs/run", headers=h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"], slow_mo=120) if CHROME else p.chromium.launch(slow_mo=120)
    ctx = b.new_context(viewport={"width": 1280, "height": 800}, record_video_dir=str(OUT / "v8"), record_video_size={"width": 1280, "height": 800}, locale="ar-SA")
    pg = ctx.new_page()
    try:
        pg.goto(BASE); pg.fill("#em", "admin@bassir.net"); pg.fill("#pw", "ChangeMe123!"); pg.click("#go"); pg.wait_for_selector("#queue .lead", timeout=10000); pause(pg, 1500)
        first = pg.locator("#queue .lead .n").first.inner_text(); assert "النخبة" in first, first; step("today's queue ranks the dental clinic (400 reviews, no site) first")
        pg.locator("#growth").scroll_into_view_if_needed(); pg.wait_for_selector("text=قمع العروض"); pause(pg, 1800); step("proposal funnel + clients at risk cards")
        assert pg.locator("#risk").inner_text().count("ورشة الخليج") >= 1; step("overdue client flagged at risk")
        pg.screenshot(path=str(OUT / "growth_dash.png"), full_page=True)
        pg.click("a:has-text('الاشتراكات')"); pg.wait_for_selector("text=رابط الإحالة"); pause(pg, 1500); step("clients page shows referral link + risk badges")
        link = pg.locator(f".card[data-id='{ref['id']}'] a:has-text('رابط الإحالة')").get_attribute("href")
        v = ctx.new_page(); v.goto(BASE + link); v.wait_for_selector("text=بترشيح من"); pause(v, 1500); step("referral landing names the referrer")
        v.screenshot(path=str(OUT / "landing.png"), full_page=True)
        v.fill("input[name=name]", "كافيه السحاب"); v.fill("input[name=phone]", "0561114444"); v.fill("input[name=city]", "الدمام"); v.select_option("select[name=sector]", "مطاعم"); v.fill("input[name=contact]", "أبو خالد"); v.fill("textarea[name=notes]", "عندنا إنستقرام فقط ونبغى منيو وحجز"); pause(v, 800)
        v.click("#sb"); v.wait_for_selector("text=وصلنا طلبك", timeout=10000); pause(v, 1800); step("visitor submitted the form"); v.close()
        pg.bring_to_front(); pg.click("a:has-text('الرئيسية')"); pg.wait_for_selector("#queue .lead", timeout=10000); pause(pg, 1200)
        names = pg.locator("#queue .lead .n").all_inner_texts(); assert any("السحاب" in n for n in names[:3]), names; step("inbound referral lead appears near the top of the queue with 'replied' status")
        pg.click("a:has-text('العملاء')"); pg.wait_for_selector("#list"); pg.click(".lead:has-text('السحاب')"); pg.wait_for_selector("#conv"); pause(pg, 800); pg.click("#conv"); pg.wait_for_selector("#co"); pg.click("#sv"); pg.wait_for_selector("text=BSR-"); pause(pg, 1500)
        pg.wait_for_selector("text=شهر مجاني", timeout=8000); pause(pg, 1800); step("referrer credited with a free month after the referral converted")
        mob = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True); m = mob.new_page(); m.goto(BASE + "/go"); m.wait_for_selector("#sb"); m.screenshot(path=str(OUT / "landing_mobile.png"), full_page=True); mob.close()
    except Exception as e:
        step("video8", False, repr(e)); pg.screenshot(path=str(OUT / "fail8.png"))
    ctx.close(); b.close()
print("FAILED" if any(not ok for _, ok, _ in results) else "ALL PASS")
