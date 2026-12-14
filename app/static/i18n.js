/* Bassir Leads — English interface toggle.
   The app is authored in Arabic. In English mode a MutationObserver translates rendered text nodes and
   placeholders through the table below (exact match after trimming emoji/punctuation), so dynamic data
   (names, numbers) is never touched. Add a line here to translate a new string. */
(function () {
  const EN = {
    // ---- navigation / shell ----
    "الرئيسية": "Dashboard", "العملاء": "Leads", "الاشتراكات": "Clients", "الرسائل": "Templates", "الإعدادات": "Settings", "خروج": "Log out",
    "نظام إدارة العملاء المحتملين والاشتراكات": "Lead & subscription management", "البريد الإلكتروني": "Email", "كلمة المرور": "Password", "تسجيل الدخول": "Sign in",
    "انتهت الجلسة، سجّل الدخول من جديد": "Session expired, please sign in again", "جارٍ التحميل…": "Loading…", "جارٍ البحث…": "Searching…", "لا نتائج": "No results",
    // ---- dashboard ----
    "إجمالي العملاء المحتملين": "Total leads", "الدخل الشهري المتكرر (MRR)": "Monthly recurring revenue (MRR)", "اشتراك نشط": "active subscriptions", "رسائل اليوم": "Messages today",
    "المستحقة اليوم": "Due today", "نسبة الرد": "Reply rate", "نسبة الإغلاق": "Win rate", "فواتير غير مدفوعة": "Unpaid invoices", "متأخرة": "overdue",
    "الرسائل — آخر 14 يوم": "Messages — last 14 days", "قمع المبيعات": "Sales funnel", "افتح المتابعات المستحقة": "Open due follow-ups", "ابدأ الإرسال للجدد": "Start messaging new leads",
    "☀️ ملخص اليوم": "☀️ Today's digest", "📲 أرسله لنفسي على واتساب": "📲 Send to my WhatsApp", "تشغيل مهام اليوم الآن": "Run today's jobs now", "المجدول يعمل تلقائيًا كل صباح": "Scheduler runs every morning", "المجدول متوقف": "Scheduler is off", "آخر تشغيل": "last run",
    "أضف رقم واتساب المبيعات في الإعدادات ليصلك الملخص كل صباح": "Add the sales WhatsApp number in Settings to receive the digest every morning",
    "✏️ طلبات تحديث من العملاء": "✏️ Update requests from clients", "✅ تم التنفيذ": "✅ Done", "لا توجد طلبات مفتوحة. رابط التحديث لكل عميل موجود في صفحة الاشتراكات.": "No open requests. Each client's update link is on the Clients page.", "صور فقط": "photos only",
    // ---- leads list ----
    "+ عميل": "+ Lead", "استيراد CSV": "Import CSV", "تصدير": "Export", "بحث Google Maps": "Google Maps search", "بحث بالاسم أو الجوال": "Search by name or phone", "الكل": "All", "نتيجة": "results",
    "السابق": "Previous", "التالي": "Next", "لا يوجد عملاء — أضف يدويًا أو استورد CSV": "No leads yet — add manually or import a CSV", "متابعة": "follow-up", "لديه موقع": "has a website", "بدون موقع": "no website", "موقع": "site",
    "جديد": "New", "تم التواصل": "Contacted", "رد": "Replied", "أُرسل النموذج": "Demo sent", "تفاوض": "Negotiating", "تم التعاقد": "Won", "خسارة": "Lost", "لا تتواصل": "Do not contact",
    "رسالة أولى": "First message", "رد على اعتراض": "Objection reply", "إغلاق": "Closing",
    // ---- lead form / drawer ----
    "عميل جديد": "New lead", "تعديل عميل": "Edit lead", "اسم المنشأة": "Business name", "الجوال": "Mobile", "المدينة": "City", "النشاط": "Sector", "إنستقرام": "Instagram", "الأولوية": "Priority", "عالية": "High", "عادية": "Normal", "منخفضة": "Low", "ملاحظات": "Notes", "حفظ": "Save",
    "📞 اتصال": "📞 Call", "الخريطة": "Map", "الموقع": "Website", "🔍 فحص الموقع": "🔍 Audit site", "جارٍ الفحص…": "Auditing…", "👁 النموذج باسمهم": "👁 Sample with their name", "🎨 عرض مصمم": "🎨 Designed proposal", "تعديل": "Edit", "✔ تحويل لعميل": "✔ Convert to client", "حذف": "Delete",
    "الحالة والمتابعة": "Status & follow-up", "الحالة": "Status", "المتابعة القادمة": "Next follow-up", "إرسال واتساب": "Send WhatsApp", "القالب": "Template", "أو نص مخصص (يتجاوز القالب)": "Or custom text (overrides the template)", "اتركه فارغًا لاستخدام القالب": "Leave empty to use the template",
    "معاينة": "Preview", "متابعة بعد (أيام)": "Follow up after (days)", "فتح واتساب وتسجيل الإرسال": "Open WhatsApp and log the send", "الإرسال عبر WhatsApp Cloud API مفعّل.": "Sending through the WhatsApp Cloud API is enabled.", "يفتح واتساب برسالة جاهزة — اضغط إرسال داخل واتساب.": "Opens WhatsApp with the message ready — press send inside WhatsApp.",
    "ملاحظة / مكالمة": "Note / call", "ملاحظة": "Note", "مكالمة": "Call", "ماذا حدث؟": "What happened?", "إضافة": "Add", "السجل": "Timeline", "لا يوجد نشاط بعد": "No activity yet", "واتساب": "WhatsApp", "تغيير حالة": "Status change", "بريد": "Email",
    "حذف العميل نهائيًا؟": "Delete this lead permanently?", "تم الحفظ": "Saved", "نُسخ الرابط": "Link copied", "رُفعت الصور": "Photos uploaded",
    // ---- discover ----
    "يجلب المنشآت التي": "Finds businesses that", "ليس لديها موقع إلكتروني": "have no website", "ولديها رقم جوال": "and have a phone number", "مفتاح Google Places غير مضبوط في .env": "Google Places key is not set in .env",
    "مطاعم / عيادة أسنان / مقاولات": "restaurants / dental clinic / contractors", "المدينة أو الحي": "City or district", "حي حطين الرياض": "Hittin district, Riyadh", "الحد الأقصى": "Maximum", "بحث": "Search", "حفظ الكل كعملاء": "Save all as leads", "موجود": "exists",
    // ---- proposal drawer ----
    "المصمم الذكي مفعّل: يحلل صور المنشأة ويكتب المحتوى ويختار الألوان.": "AI designer enabled: analyses the photos, writes the copy and picks the colours.", "ANTHROPIC_API_KEY غير مضبوط": "ANTHROPIC_API_KEY is not set",
    "سيُستخدم قالب القطاع الجاهز (أضف المفتاح في .env لتصميم مخصص).": "the sector preset will be used (add the key in .env for a custom design).",
    "الرابط الحالي": "Current link", "فتح": "Open", "نسخ الرابط": "Copy link", "إرسال بواتساب": "Send via WhatsApp", "المصدر": "Source", "المشاهدات": "Views", "آخر فتح": "last opened", "أجاب العميل:": "Client answered:", "النمط": "Style", "الأهم": "Priorities", "التوقيت": "Timing", "✅ ضغط أبغى أبدأ": "✅ pressed “Start now”", "ملاحظاته": "Their notes", "لم يجب العميل على الأسئلة بعد.": "The client has not answered the questions yet.",
    "هذا الأسبوع": "This week", "خلال شهر": "Within a month", "يفكر": "Thinking", "غير مهتم": "Not interested",
    "🚀 نشر الموقع الحقيقي": "🚀 Publish the live site", "منشور": "Published", "الموقع يعمل الآن على:": "The site is live at:", "هذا الشهر:": "This month:", "بعد موافقة العميل: نفس الصفحة تصبح موقعه الفعلي بدون الشريط والأسئلة، مع تتبع ضغطات واتساب والاتصال.": "After the client agrees, the same page becomes their real website without the banner and questions, with WhatsApp/call click tracking.",
    "الرابط المختصر (slug)": "Short link (slug)", "نطاق العميل (اختياري)": "Client domain (optional)", "العنوان": "Address", "رابط خرائط قوقل": "Google Maps link", "رقم الواتساب في الموقع": "WhatsApp number on the site", "أوقات العمل (سطر لكل يوم: الأيام | الوقت)": "Opening hours (one line per row: days | time)",
    "🚀 نشر الموقع": "🚀 Publish site", "تحديث ونشر": "Update & publish", "إيقاف النشر": "Unpublish", "إيقاف نشر الموقع؟": "Unpublish the site?",
    "1) صور المنشأة": "1) Business photos", "لا توجد صور — أضف صورهم أو شعارهم، أو اجلبها من قوقل": "No photos — add their photos or logo, or pull them from Google", "📤 رفع صور": "📤 Upload photos", "📍 جلب صورهم من قوقل": "📍 Pull their Google photos",
    "2) توجيه المصمم": "2) Brief the designer", "نوع القالب": "Template type", "تلقائي حسب النشاط": "Automatic by sector", "مطعم / كافيه": "Restaurant / café", "عيادة": "Clinic", "تجميل / صالون": "Beauty / salon", "مقاولات / خدمات منزلية": "Contractors / home services", "عقار": "Real estate", "تعليم": "Education", "سيارات": "Automotive", "لياقة": "Fitness", "تجزئة": "Retail", "منشأة عامة": "Generic business",
    "ملاحظاتك (ماذا لاحظت في إنستقرامهم/موقعهم؟ ألوان الشعار؟ خدماتهم المميزة؟)": "Your notes (what did you notice on their Instagram/site? logo colours? signature services?)", "مثال: شعارهم أخضر غامق، متخصصون في تقويم الأسنان، عندهم عرض للطلاب": "e.g. dark green logo, orthodontics specialists, student offer",
    "نبذة حسابهم في إنستقرام (اختياري)": "Their Instagram bio (optional)", "✨ تصميم العرض الآن": "✨ Design the proposal now", "🔄 إعادة التصميم": "🔄 Redesign", "المصمم يعمل… (قد يستغرق دقيقة)": "Designer working… (may take a minute)",
    // ---- clients ----
    "+ اشتراك": "+ Subscription", "إصدار فواتير هذا الشهر": "Issue this month's invoices", "عميل": "clients", "تجهيز": "Onboarding", "نشط": "Active", "موقوف": "Paused", "ملغي": "Cancelled",
    "الفاتورة": "Invoice", "الفترة": "Period", "المبلغ + ض": "Amount + VAT", "الاستحقاق": "Due", "غير مدفوعة": "Unpaid", "مدفوعة": "Paid", "ملغاة": "Void", "تم الدفع": "Paid", "تذكير": "Remind", "رابط": "Link", "أبلغ بالتحويل": "Transfer claimed", "💳 إلكتروني": "💳 Online", "🏦 تحويل": "🏦 Transfer", "يدوي": "Manual", "نُسخ رابط الدفع": "Payment link copied", "سُجّل الدفع": "Payment recorded",
    "✍️ الاتفاقية موقّعة": "✍️ Agreement signed", "📄 الاتفاقية (بانتظار التوقيع)": "📄 Agreement (awaiting signature)", "إرسال الاتفاقية": "Send agreement", "✏️ صفحة التحديث": "✏️ Update page", "إرسال رابط التحديث": "Send update link",
    "لا يوجد اشتراكات بعد — حوّل أول عميل من صفحة العملاء": "No subscriptions yet — convert your first lead from the Leads page", "اشتراك جديد": "New subscription", "تعديل اشتراك": "Edit subscription", "الشركة": "Company", "اسم المسؤول": "Contact name", "البريد": "Email", "النطاق": "Domain", "رابط الموقع": "Site URL", "الرسوم الشهرية": "Monthly fee", "يوم الفوترة": "Billing day", "تاريخ البداية": "Start date", "هذا الشهر": "this month", "زيارة": "visits", "اتصال": "calls",
    // ---- templates ----
    "+ قالب": "+ Template", "المتغيرات": "Placeholders", "تعديل قالب": "Edit template", "قالب جديد": "New template", "الاسم": "Name", "المرحلة": "Stage", "النشاط (اختياري)": "Sector (optional)", "النص": "Text", "مفعّل": "Active", "حذف القالب؟": "Delete this template?",
    // ---- settings ----
    "إعدادات الحملة": "Campaign settings", "اسم المرسل (يظهر في {sender})": "Sender name (shown as {sender})", "رقم واتساب المبيعات (يظهر في صفحة العرض ليتواصل العميل معك) — 9665xxxxxxxx": "Sales WhatsApp number (shown on proposal pages so clients can reach you) — 9665xxxxxxxx",
    "اسم البنك": "Bank name", "اسم صاحب الحساب": "Account holder", "الآيبان (يظهر في صفحة الفاتورة للتحويل البنكي)": "IBAN (shown on the invoice page for bank transfer)", "الرقم الضريبي": "VAT number", "السجل التجاري": "CR number",
    "نص الاتفاقية (اتركه فارغًا لاستخدام النص الافتراضي) — المتغيرات: {company} {contact} {phone} {sender} {fee} {vat} {total} {start_date} {billing_day}": "Agreement text (leave empty for the default) — placeholders: {company} {contact} {phone} {sender} {fee} {vat} {total} {start_date} {billing_day}",
    "إصدار الاتفاقية": "Agreement version", "عرض النص الافتراضي": "Show default text", "استبدال النص الحالي بالنص الافتراضي؟": "Replace the current text with the default?",
    "الدفع الإلكتروني (Moyasar) مفعّل: مدى، أبل باي، بطاقات.": "Online payments (Moyasar) enabled: Mada, Apple Pay, cards.", "الدفع الإلكتروني غير مفعّل — أضف MOYASAR_PUBLISHABLE_KEY و MOYASAR_SECRET_KEY في .env لقبول مدى وأبل باي من رابط الفاتورة.": "Online payments are off — add MOYASAR_PUBLISHABLE_KEY and MOYASAR_SECRET_KEY in .env to accept Mada and Apple Pay from the invoice link.",
    "رابط الموقع النموذجي ({demo}) — يُستبدل تلقائيًا برابط العرض المصمم إن وُجد": "Sample site URL ({demo}) — replaced automatically by the designed proposal link when one exists", "الحد اليومي للرسائل": "Daily message cap", "السعر الافتراضي (ر.س/شهر)": "Default price (SAR/month)",
    "المستخدمون": "Users", "+ مستخدم": "+ User", "مدير": "Admin", "مندوب": "Agent", "الدور": "Role", "أُضيف المستخدم": "User added", "تغيير كلمة المرور": "Change password", "الحالية": "Current", "الجديدة (8+ أحرف)": "New (8+ chars)", "تغيير": "Change", "تم تغيير كلمة المرور": "Password changed",
    "تُضبط من ملف .env": "Set in the .env file", "غير مفعّل (يُستخدم wa.me)": "off (wa.me links are used)", "غير مضبوط": "not set",
    "متابعات مستحقة": "Follow-ups due",
    "🎯 قائمة اليوم — الأعلى احتمالًا للإغلاق": "🎯 Today's queue — most likely to close", "لا يوجد عملاء محتملون في الانتظار — استورد أو اكتشف عملاء جدد.": "No leads waiting — import or discover new ones.",
    "📈 قمع العروض": "📈 Proposal funnel", "عروض مصممة": "Proposals created", "فُتحت": "Opened", "أجاب العميل": "Client answered", "اتفاقيات موقّعة": "Agreements signed", "مواقع منشورة": "Sites published",
    "🚨 عملاء معرّضون للإلغاء": "🚨 Clients at risk", "كل العملاء بخير 👍": "All clients healthy 👍", "👥 أداء الفريق — 30 يوم": "👥 Team performance — 30 days", "المستخدم": "User", "رسائل": "Messages", "ردود": "Replies", "تعاقدات": "Won",
    "أرسل الرسالة الأولى": "Send the first message", "لم يرد منذ يومين — متابعة": "No reply for 2 days — follow up", "أُرسلت رسالة حديثًا — انتظر الرد": "Recently messaged — wait", "رد عليك — أرسل العرض المصمم أو اتصل": "Replied — send the designed proposal or call",
    "فتح العرض ولم يجب — اسأله عن رأيه": "Opened the proposal, no answer — ask for feedback", "فتح العرض قبل أيام — متابعة": "Opened the proposal days ago — follow up", "أجاب على العرض — أرسل الاتفاقية والفاتورة": "Answered — send the agreement and invoice",
    "اتصل الآن وأغلق الصفقة — طلب البدء": "Call now and close — asked to start", "في التفاوض — أرسل الاتفاقية": "Negotiating — send the agreement", "غير مهتم حاليًا — متابعة بعد شهرين": "Not interested now — follow up in 2 months",
    "🎁 رابط الإحالة": "🎁 Referral link", "فاتورة متأخرة": "overdue invoice", "فاتورتان بدون سداد": "two unpaid invoices", "الموقع بدون زيارات 30 يومًا": "no site visits for 30 days", "زيارات بدون تواصل": "visits but no contact", "نشط بدون موقع منشور": "active without a published site", "الاتفاقية غير موقّعة": "agreement unsigned", "بدون أي تواصل 45 يومًا": "no contact for 45 days", "اليوم": "Today", "سيُستخدم قالب القطاع الجاهز (أضف المفتاح في .env لتصميم مخصص": "the sector preset will be used (add the key in .env for a custom design",
  };
  const STAGE = { "رسالة أولى": "First message", "متابعة": "Follow-up", "رد على اعتراض": "Objection reply", "إغلاق": "Closing" };
  // Small fragments replaced inside otherwise-dynamic strings (kept very specific to avoid touching names)
  const FRAGMENTS = [
    ["ر.س/شهر · منذ", "SAR/month · since"], ["ر.س", "SAR"], ["غير مفعّل (يُستخدم wa.me)", "off (wa.me links)"], ["غير مفعّل", "off"], ["مفعّل", "on"],
    ["تُضبط من ملف .env", "set in .env"], ["يدوي", "manual"], ["قوقل", "Google"], ["وارد", "inbound"], ["إحالة", "referral"], ["هذا الأسبوع", "this week"], ["متأخرة", "overdue"], ["فواتير غير مدفوعة", "Unpaid invoices"], ["لديه موقع", "has a website"], ["بدون موقع", "no website"],
  ];
  // Toasts and labels that carry numbers: regex → replacement
  const RULES = [
    [/^أُضيف (\d+) — مكرر (\d+) — غير صالح (\d+)$/, "Added $1 — duplicates $2 — invalid $3"],
    [/^سُجّل الإرسال \((\d+)\/(\d+)\)$/, "Send logged ($1/$2)"], [/^أُرسلت عبر API \((\d+)\/(\d+)\)$/, "Sent via API ($1/$2)"],
    [/^نتيجة الموقع (\d+)\/100 — (\d+) ملاحظة$/, "Site score $1/100 — $2 issues"], [/^حُفظ (\d+) عميل$/, "Saved $1 leads"], [/^جُلبت (\d+) صورة$/, "Pulled $1 photos"],
    [/^أُصدرت (\d+) فاتورة$/, "Issued $1 invoices"], [/^(\d+) نتيجة$/, "$1 results"], [/^(\d+) عميل$/, "$1 clients"], [/^1\) صور المنشأة \((\d+)\)$/, "1) Business photos ($1)"],
    [/^تم: (\d+) متأخرة · (\d+) فاتورة جديدة(.*)$/, "Done: $1 overdue · $2 new invoices$3"], [/^جاهز \((.+)\)$/, "Ready ($1)"], [/^🚀 الموقع منشور: (.*)$/, "🚀 Site published: $1"],
    [/^هذا الشهر: (\d+) زيارة · (\d+) واتساب · (\d+) اتصال · (\d+) خريطة$/, "This month: $1 visits · $2 WhatsApp · $3 calls · $4 map"],
    [/^(\d+) زيارة · (\d+) واتساب · (\d+) اتصال$/, "$1 visits · $2 WhatsApp · $3 calls"],
    [/^عرض مصمم لـ (.*)$/, "Designed proposal for $1"], [/^المصدر: (.*) · المشاهدات:$/, "Source: $1 · Views:"], [/^المتغيرات: (.*)$/, "Placeholders: $1"],
    [/^قالب (\w+) الجاهز — لتخصيص حقيقي أضف مفتاح ANTHROPIC_API_KEY وصور المنشأة\.?$/, "Preset “$1” template — add ANTHROPIC_API_KEY and the business photos for a real custom design."],
    [/^أُنشئ عرض التصميم \((.*?)\) — (.*)$/, "Proposal created ($1) — $2"],
    [/^🎁 (\d+) شهر مجاني$/, "🎁 $1 free month(s)"], [/^مصادر العملاء: (.*) · إحالات: (\d+) \(رصيد (\d+) شهر مجاني\)$/, "Lead sources: $1 · referrals: $2 (credit $3 free months)"],
    [/^(.+?) · (تغيير حالة|ملاحظة|واتساب|مكالمة|رد|بريد)(.*)$/, (m, d, k, rest) => d + " · " + EN[k] + rest], [/^(رسالة أولى|متابعة|رد على اعتراض|إغلاق) — (.*)$/, (m, a, b) => STAGE[a] + " — " + b],
  ];
  const EDGE = /^([^\p{L}\p{N}]*)([\s\S]*?)([^\p{L}\p{N}]*)$/u;  // leading/trailing emoji & punctuation kept as-is
  const AR = /[؀-ۿ]/;
  function lookup(t) {
    if (EN[t]) return EN[t];
    for (const [re, rep] of RULES) if (re.test(t)) return t.replace(re, rep);
    return null;
  }
  function tr(text) {
    if (!text || !AR.test(text)) return text;
    const t = text.trim();
    let r = lookup(t);
    if (r === null) { const m = t.match(EDGE); if (m && m[2]) { const inner = lookup(m[2]); if (inner !== null) r = m[1] + inner + m[3]; } }
    if (r === null) { r = t; for (const [a, b] of FRAGMENTS) r = r.split(a).join(b); if (r === t) return text; }
    return text.replace(t, r);
  }
  const lang = () => { try { return localStorage.getItem("lang") || "ar"; } catch (e) { return "ar"; } };
  const SKIP = "pre, .preview, textarea, script, style, [data-no-i18n]";  // user/client content (message previews, timeline, digest) is never translated
  const skipped = (el) => !!(el && el.closest && el.closest(SKIP));
  function translateNode(n) {
    if (n.nodeType === 3) { if (skipped(n.parentElement)) return; const v = tr(n.nodeValue); if (v !== n.nodeValue) n.nodeValue = v; return; }
    if (n.nodeType !== 1 || skipped(n)) return;
    for (const a of ["placeholder", "title", "aria-label"]) if (n.hasAttribute(a)) { const v = tr(n.getAttribute(a)); if (v !== n.getAttribute(a)) n.setAttribute(a, v); }
    if (n.tagName === "INPUT" && n.type === "submit") n.value = tr(n.value);
    const w = document.createTreeWalker(n, NodeFilter.SHOW_TEXT);
    let x; while ((x = w.nextNode())) { if (skipped(x.parentElement)) continue; const v = tr(x.nodeValue); if (v !== x.nodeValue) x.nodeValue = v; }
    n.querySelectorAll("[placeholder],[title],[aria-label]").forEach((el) => { for (const a of ["placeholder", "title", "aria-label"]) if (el.hasAttribute(a)) { const v = tr(el.getAttribute(a)); if (v !== el.getAttribute(a)) el.setAttribute(a, v); } });
  }
  let observer = null;
  function apply() {
    const en = lang() === "en";
    document.documentElement.lang = en ? "en" : "ar";
    document.documentElement.dir = en ? "ltr" : "rtl";
    if (observer) { observer.disconnect(); observer = null; }
    if (!en) return;
    translateNode(document.body);
    observer = new MutationObserver((muts) => { for (const m of muts) { if (m.type === "characterData") translateNode(m.target); m.addedNodes && m.addedNodes.forEach(translateNode); } });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  window.I18N = {
    lang, apply, t: tr,
    toggle() { try { localStorage.setItem("lang", lang() === "en" ? "ar" : "en"); } catch (e) { /* ignore */ } location.reload(); },
    label() { return lang() === "en" ? "عربي" : "EN"; },
  };
  document.addEventListener("DOMContentLoaded", apply);
})();
