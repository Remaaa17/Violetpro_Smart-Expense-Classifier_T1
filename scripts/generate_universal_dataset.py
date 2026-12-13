"""
Universal Dataset Generator
Target : 500,000+ rows
Languages : English, Arabic, Code-Switched (mixed)
Categories: 10 (HuggingFace set)
Text length: guided by complex_codeswitched_100k (avg 48, range 26-77)
             but pushed longer: avg 50-70 chars
Output     : data/raw/universal_dataset.csv
"""

import csv
import random
import re
from pathlib import Path

random.seed(42)
BASE   = Path(__file__).parent.parent
OUT    = BASE / "data" / "raw" / "universal_dataset.csv"

# ══════════════════════════════════════════════════════════════
# BUILDING BLOCKS
# ══════════════════════════════════════════════════════════════

# ── amounts ──────────────────────────────────────────────────
AMOUNTS_EN = [
    "10 dollars", "25 USD", "50 pounds", "100 SAR", "200 riyals",
    "15 EGP", "30 euros", "75 AED", "120 KWD", "500 LE",
    "5 dollars", "80 pounds", "1000 riyals", "45 USD", "60 SAR",
    "250 EGP", "35 euros", "90 AED", "18 dollars", "40 pounds",
]
AMOUNTS_AR = [
    "١٠ جنيه", "٢٥ ريال", "٥٠ دولار", "١٠٠ جنيه مصري", "٢٠٠ ريال سعودي",
    "١٥ دينار", "٣٠ درهم", "٧٥ جنيه", "٢٠ ريال", "٥٠٠ جنيه",
    "٦٠ ريال", "١٥٠ جنيه", "٤٠ درهم", "٨٠ ريال", "٣٥ دينار",
    "١٢٠ جنيه", "٢٥٠ ريال", "٤٥ جنيه", "٩٠ درهم", "١٨ ريال",
]
AMOUNTS_MIX = [
    "50 جنيه", "100 ريال", "25 EGP", "200 SAR", "75 جنيه مصري",
    "30 dollars", "١٠٠ SAR", "60 LE", "40 رياليات", "١٥ USD",
    "80 جنيه", "120 ريال", "35 AED", "٢٥٠ جنيه", "90 SAR",
]

# ── time/location context ─────────────────────────────────────
TIME_EN  = ["this morning", "yesterday", "last week", "this month", "last night",
            "on Tuesday", "in the afternoon", "earlier today", "last Friday", "this weekend"]
TIME_AR  = ["هذا الصباح", "أمس", "الأسبوع الماضي", "هذا الشهر", "الليلة الماضية",
            "يوم الثلاثاء", "بعد الظهر", "في وقت سابق اليوم", "الجمعة الماضية", "هذا الأسبوع"]
TIME_MIX = ["this morning", "أمس", "الأسبوع الماضي", "last week", "هذا الشهر",
            "yesterday", "بعد الظهر", "earlier", "الجمعة الماضية", "this weekend"]

LOC_EN  = ["downtown", "at the mall", "online", "at the branch", "near home",
           "at the airport", "in the city center", "at the market", "via the app", "near the office"]
LOC_AR  = ["في وسط المدينة", "في المول", "أونلاين", "في الفرع", "بالقرب من المنزل",
           "في المطار", "في وسط البلد", "في السوق", "عبر التطبيق", "بالقرب من المكتب"]
LOC_MIX = ["في المول", "online", "at the branch", "في المطار", "via the app",
           "في وسط المدينة", "at the market", "أونلاين", "near home", "في الفرع"]

# ── payment methods ────────────────────────────────────────────
PAY_EN  = ["using my card", "cash payment", "via mobile app", "bank transfer",
           "online payment", "tap to pay", "with credit card", "debit card payment"]
PAY_AR  = ["بالبطاقة", "دفع نقدي", "عبر التطبيق", "تحويل بنكي",
           "دفع إلكتروني", "بطاقة الائتمان", "بطاقة الخصم", "بالكاش"]
PAY_MIX = ["بالبطاقة", "cash payment", "عبر التطبيق", "bank transfer",
           "online", "tap to pay", "بطاقة الائتمان", "بالكاش"]

def pick(*lists, n=1):
    pool = []
    for l in lists:
        pool.extend(l)
    return random.sample(pool, min(n, len(pool)))

def amt(lang):
    if lang == "en":  return random.choice(AMOUNTS_EN)
    if lang == "ar":  return random.choice(AMOUNTS_AR)
    return random.choice(AMOUNTS_MIX)

def loc(lang):
    if lang == "en":  return random.choice(LOC_EN)
    if lang == "ar":  return random.choice(LOC_AR)
    return random.choice(LOC_MIX)

def tim(lang):
    if lang == "en":  return random.choice(TIME_EN)
    if lang == "ar":  return random.choice(TIME_AR)
    return random.choice(TIME_MIX)

def pay(lang):
    if lang == "en":  return random.choice(PAY_EN)
    if lang == "ar":  return random.choice(PAY_AR)
    return random.choice(PAY_MIX)

# ══════════════════════════════════════════════════════════════
# TEMPLATES PER CATEGORY × LANGUAGE
# (each function returns one sentence; called repeatedly with
#  random=True to generate variation)
# ══════════════════════════════════════════════════════════════

TEMPLATES = {}  # filled below

# ── 1. Food & Dining ──────────────────────────────────────────
TEMPLATES["Food & Dining"] = {
"en": [
    lambda: f"bought {random.choice(['coffee','lunch','dinner','breakfast','meal','snack','juice','tea','shawarma','pizza','burger','sushi'])} at {random.choice(['Starbucks','McDonald\'s','Costa Coffee','KFC','Hardees','Domino\'s','a local restaurant','the cafeteria','the food court','a cafe downtown'])} for {amt('en')} {tim('en')}",
    lambda: f"paid for {random.choice(['dinner','lunch','brunch','breakfast'])} with family {loc('en')} costing {amt('en')} {pay('en')}",
    lambda: f"ordered {random.choice(['delivery','takeaway','food online'])} from {random.choice(['Uber Eats','Talabat','Careem Food','Jahez'])} worth {amt('en')} {tim('en')}",
    lambda: f"restaurant bill of {amt('en')} for {random.choice(['two people','the whole team','a date night','a family dinner'])} paid {pay('en')} {loc('en')}",
    lambda: f"bought {random.choice(['groceries','vegetables','fruits','bakery items','dairy products'])} from {random.choice(['the supermarket','Carrefour','Lulu','a local shop','the market'])} spending {amt('en')} {tim('en')}",
    lambda: f"coffee and {random.choice(['cake','sandwich','croissant','snack'])} at {random.choice(['a cafe','the bakery','Starbucks','Costa'])} {loc('en')} paid {amt('en')} {pay('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['pizza delivery','burger meal','fried chicken','shawarma wrap','falafel sandwich'])} {tim('en')} {pay('en')}",
    lambda: f"dining out at {random.choice(['a nice restaurant','the seafood place','a local diner','a fast food chain'])} total bill {amt('en')} paid {pay('en')}",
],
"ar": [
    lambda: f"دفعت {amt('ar')} ثمن {random.choice(['وجبة غداء','وجبة عشاء','فطور','قهوة','عصير','وجبة سريعة','شاورما','بيتزا','برجر'])} في {random.choice(['مطعم قريب','ماكدونالدز','ستاربكس','مطعم شعبي','الكافتيريا','مطعم البحر'])} {tim('ar')}",
    lambda: f"اشتريت {random.choice(['خضروات','فاكهة','مواد غذائية','خبز ومنتجات ألبان','مستلزمات المطبخ'])} من {random.choice(['السوبرماركت','كارفور','لولو','البقالة المحلية','السوق'])} بـ {amt('ar')} {tim('ar')}",
    lambda: f"طلبت {random.choice(['توصيل طعام','طلب أونلاين','وجبة للمنزل'])} من {random.choice(['تالابات','كريم','هنقرستيشن','جاهز'])} بقيمة {amt('ar')} {pay('ar')}",
    lambda: f"فاتورة {random.choice(['مطعم','كافيه','مقهى'])} للعائلة بقيمة {amt('ar')} دفعتها {pay('ar')} {loc('ar')}",
    lambda: f"اشتريت {random.choice(['قهوة','شاي','عصير طازج','مشروب بارد'])} مع {random.choice(['الإفطار','الغداء','العشاء'])} بـ {amt('ar')} {tim('ar')}",
    lambda: f"تناولت {random.choice(['وجبة عشاء','غداء'])} مع الأصدقاء {loc('ar')} وكانت الفاتورة {amt('ar')} {pay('ar')}",
    lambda: f"دفعت {amt('ar')} مقابل {random.choice(['بيتزا بالتوصيل','وجبة برجر','دجاج مقلي','سندوتش فلافل'])} {tim('ar')} {pay('ar')}",
    lambda: f"تسوقت للمواد الغذائية الأسبوعية بـ {amt('ar')} من {random.choice(['كارفور','لولو','هايبر ون','السوق المحلي'])} {tim('ar')}",
],
"mix": [
    lambda: f"اشتريت {random.choice(['coffee','lunch','dinner','pizza','burger','shawarma'])} من {random.choice(['Starbucks','McDonald\'s','KFC','Costa Coffee','مطعم قريب'])} بـ {amt('mix')} {tim('mix')}",
    lambda: f"دفعت {amt('mix')} for {random.choice(['dinner','lunch','breakfast'])} مع العائلة {loc('mix')} {pay('mix')}",
    lambda: f"ordered {random.choice(['توصيل طعام','وجبة أونلاين'])} from {random.choice(['Talabat','Uber Eats','Careem Food'])} بقيمة {amt('mix')} {tim('mix')}",
    lambda: f"restaurant bill of {amt('mix')} في {random.choice(['مطعم بحري','مطعم شعبي','fast food'])} paid {pay('mix')}",
    lambda: f"اشتريت {random.choice(['groceries','vegetables','fruits'])} من {random.choice(['Carrefour','لولو','السوبرماركت'])} بـ {amt('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} for {random.choice(['قهوة وكيكة','sandwich وعصير','وجبة برجر'])} at {random.choice(['Starbucks','Costa','a cafe'])} {pay('mix')}",
    lambda: f"تناولت {random.choice(['وجبة عشاء','lunch'])} مع friends {loc('mix')} total {amt('mix')} {pay('mix')}",
    lambda: f"طلبت {random.choice(['pizza delivery','توصيل شاورما','fried chicken'])} worth {amt('mix')} {tim('mix')}",
],
}

# ── 2. Transportation ─────────────────────────────────────────
TEMPLATES["Transportation"] = {
"en": [
    lambda: f"took {random.choice(['Uber','Careem','a taxi','a bus','the metro','a ride'])} {loc('en')} paid {amt('en')} {tim('en')} {pay('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['taxi fare','Uber ride','Careem trip','bus ticket','metro ticket','train ticket','airport transfer'])} {tim('en')} {pay('en')}",
    lambda: f"fuel refill at {random.choice(['the gas station','Total','BP','Shell','a nearby station'])} for {amt('en')} {tim('en')} {pay('en')}",
    lambda: f"booked {random.choice(['a flight','a train ticket','a bus seat','airport transfer'])} costing {amt('en')} {loc('en')} {pay('en')}",
    lambda: f"parking fee of {amt('en')} {loc('en')} {tim('en')} paid {pay('en')}",
    lambda: f"car maintenance and service bill of {amt('en')} at {random.choice(['the garage','a service center','the dealer'])} {pay('en')}",
    lambda: f"ride from {random.choice(['home to office','the airport to hotel','station to mall'])} via {random.choice(['Uber','Careem','taxi'])} costing {amt('en')} {pay('en')}",
    lambda: f"monthly transport pass / subscription {amt('en')} paid {pay('en')} {tim('en')}",
],
"ar": [
    lambda: f"ركبت {random.choice(['أوبر','كريم','تاكسي','أتوبيس','مترو','ميكروباص'])} {loc('ar')} ودفعت {amt('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"دفعت {amt('ar')} مقابل {random.choice(['أجرة التاكسي','رحلة أوبر','تذكرة المترو','تذكرة أتوبيس','نقل من المطار'])} {tim('ar')} {pay('ar')}",
    lambda: f"ملأت {random.choice(['التانك بنزين','الخزان وقود','بنزين'])} بـ {amt('ar')} من {random.choice(['محطة وقود','توتال','شيل','نيل بتروليوم'])} {tim('ar')}",
    lambda: f"حجزت {random.choice(['تذكرة طيران','تذكرة قطار','مقعد باص','نقل مطار'])} بقيمة {amt('ar')} {pay('ar')}",
    lambda: f"دفعت {amt('ar')} رسوم {random.choice(['باركنج','موقف سيارات'])} {loc('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"فاتورة صيانة السيارة بـ {amt('ar')} في {random.choice(['الكراج','مركز الصيانة','وكيل السيارات'])} {pay('ar')}",
    lambda: f"سافرت من {random.choice(['المنزل للمكتب','المطار للفندق','المحطة للمول'])} عبر {random.choice(['أوبر','كريم','تاكسي'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['اشتراك شهري مواصلات','كرت مترو شهري'])} بقيمة {amt('ar')} {tim('ar')} {pay('ar')}",
],
"mix": [
    lambda: f"ركبت {random.choice(['Uber','Careem','تاكسي'])} {loc('mix')} ودفعت {amt('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"paid {amt('mix')} for {random.choice(['رحلة تاكسي','Uber ride','Careem trip','metro ticket'])} {tim('mix')} {pay('mix')}",
    lambda: f"fuel refill من {random.choice(['محطة وقود','Total','Shell'])} بـ {amt('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"booked {random.choice(['تذكرة طيران','train ticket','نقل مطار'])} costing {amt('mix')} {pay('mix')}",
    lambda: f"parking fee of {amt('mix')} {loc('mix')} {tim('mix')} paid {pay('mix')}",
    lambda: f"car maintenance bill بـ {amt('mix')} at {random.choice(['الكراج','a service center'])} {pay('mix')}",
    lambda: f"رحلة from {random.choice(['المنزل للمكتب','airport to hotel'])} via {random.choice(['Uber','Careem'])} بـ {amt('mix')} {pay('mix')}",
    lambda: f"monthly transport اشتراك {amt('mix')} paid {pay('mix')} {tim('mix')}",
],
}

# ── 3. Shopping & Retail ──────────────────────────────────────
TEMPLATES["Shopping & Retail"] = {
"en": [
    lambda: f"bought {random.choice(['new clothes','shoes','a jacket','jeans','a dress','a shirt','sportswear','accessories'])} from {random.choice(['Zara','H&M','Mango','Adidas','Nike','a local boutique','the mall','an online store'])} for {amt('en')} {pay('en')}",
    lambda: f"online shopping order from {random.choice(['Amazon','Noon','Namshi','SHEIN','Jumia'])} worth {amt('en')} {tim('en')} {pay('en')}",
    lambda: f"purchased {random.choice(['a new phone','laptop','tablet','headphones','earbuds','smartwatch','charger','phone case'])} from {random.choice(['Apple Store','Samsung','Sharaf DG','a tech store','online'])} for {amt('en')} {pay('en')}",
    lambda: f"bought {random.choice(['home decor','furniture','kitchenware','bedding','curtains','a lamp'])} from {random.choice(['IKEA','Home Box','Home Centre','a local store'])} total {amt('en')} {pay('en')}",
    lambda: f"shopping trip {loc('en')} spending {amt('en')} on {random.choice(['clothes and accessories','shoes and bags','electronics','home items'])} {pay('en')}",
    lambda: f"bought {random.choice(['gift for a friend','birthday present','anniversary gift'])} costing {amt('en')} {loc('en')} paid {pay('en')}",
    lambda: f"pharmacy purchase of {random.choice(['skincare products','shampoo and soap','vitamins','personal care items'])} for {amt('en')} {pay('en')}",
    lambda: f"stationery and {random.choice(['office supplies','school supplies','notebooks','pens'])} worth {amt('en')} from {random.choice(['the stationery shop','Carrefour','a bookstore'])} {pay('en')}",
],
"ar": [
    lambda: f"اشتريت {random.choice(['ملابس جديدة','حذاء','جاكيت','بنطلون','فستان','قميص','ملابس رياضية','إكسسوارات'])} من {random.choice(['زارا','إيكيا','مانجو','أديداس','نايك','بوتيك محلي','المول','متجر أونلاين'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"طلبية أونلاين من {random.choice(['أمازون','نون','جوميا','شي إن','نمشي'])} بقيمة {amt('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['موبايل جديد','لابتوب','تابلت','سماعات','ساعة ذكية','شاحن','غطاء موبايل'])} من {random.choice(['متجر آبل','سامسونج','شرف دي جي','متجر إلكترونيات','أونلاين'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['ديكور منزلي','أثاث','أدوات مطبخ','مفارش','ستائر'])} من {random.choice(['إيكيا','هوم بوكس','هوم سنتر','متجر محلي'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"تسوقت {loc('ar')} وأنفقت {amt('ar')} على {random.choice(['ملابس وإكسسوارات','أحذية وشنط','إلكترونيات','أغراض منزلية'])} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['هدية لصديق','هدية عيد ميلاد','هدية مناسبة'])} بـ {amt('ar')} {loc('ar')} دفعت {pay('ar')}",
    lambda: f"اشتريت من الصيدلية {random.choice(['منتجات عناية بالبشرة','شامبو وصابون','فيتامينات','مستلزمات شخصية'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['قرطاسية','لوازم مكتبية','كراسات وأقلام','لوازم مدرسية'])} بـ {amt('ar')} من {random.choice(['محل القرطاسية','كارفور','مكتبة'])} {pay('ar')}",
],
"mix": [
    lambda: f"اشتريت {random.choice(['clothes','shoes','jacket','dress'])} من {random.choice(['Zara','H&M','Mango','Adidas','Nike','المول'])} بـ {amt('mix')} {pay('mix')}",
    lambda: f"online order from {random.choice(['Amazon','Noon','Namshi','نمشي'])} بقيمة {amt('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"اشتريت {random.choice(['new phone','laptop','سماعات','smartwatch'])} من {random.choice(['Apple Store','Sharaf DG','متجر إلكترونيات'])} بـ {amt('mix')} {pay('mix')}",
    lambda: f"bought {random.choice(['ديكور منزلي','furniture','أدوات مطبخ'])} from {random.choice(['IKEA','إيكيا','Home Box'])} total {amt('mix')} {pay('mix')}",
    lambda: f"shopping trip {loc('mix')} spent {amt('mix')} on {random.choice(['ملابس وإكسسوارات','electronics','shoes'])} {pay('mix')}",
    lambda: f"اشتريت {random.choice(['gift','هدية عيد ميلاد','present'])} costing {amt('mix')} {loc('mix')} {pay('mix')}",
    lambda: f"pharmacy اشتريت {random.choice(['skincare','شامبو وصابون','vitamins'])} for {amt('mix')} {pay('mix')}",
    lambda: f"اشتريت {random.choice(['stationery','لوازم مكتبية','school supplies'])} worth {amt('mix')} {pay('mix')}",
],
}

# ── 4. Utilities & Services ───────────────────────────────────
TEMPLATES["Utilities & Services"] = {
"en": [
    lambda: f"paid the {random.choice(['electricity','water','gas','internet','phone'])} bill of {amt('en')} {tim('en')} {pay('en')}",
    lambda: f"monthly {random.choice(['electricity','water','internet','phone','cable TV','streaming'])} subscription of {amt('en')} paid {pay('en')} {tim('en')}",
    lambda: f"utility bill payment of {amt('en')} for {random.choice(['electricity and water','gas and electricity','phone and internet'])} {loc('en')} {pay('en')}",
    lambda: f"renewed {random.choice(['internet subscription','phone plan','cable TV package','streaming service'])} for {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"home maintenance service charge of {amt('en')} for {random.choice(['plumbing repair','AC service','painting','cleaning'])} {pay('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['mobile recharge','SIM top-up','phone credit','data bundle'])} {tim('en')} {pay('en')}",
    lambda: f"building service fees of {amt('en')} for the month of {random.choice(['January','February','March','April','May','June','July','August','September','October','November','December'])} {pay('en')}",
    lambda: f"paid {random.choice(['electricity','water','gas'])} bill of {amt('en')} for the apartment {loc('en')} {pay('en')}",
],
"ar": [
    lambda: f"دفعت فاتورة {random.choice(['الكهرباء','المياه','الغاز','الإنترنت','التليفون'])} بقيمة {amt('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"سددت اشتراك {random.choice(['الإنترنت','الهاتف','التليفزيون','خدمة بث'])} الشهري بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت فواتير {random.choice(['الكهرباء والمياه','الغاز والكهرباء','الهاتف والإنترنت'])} بقيمة {amt('ar')} {loc('ar')} {pay('ar')}",
    lambda: f"جددت {random.choice(['اشتراك الإنترنت','خط الهاتف','باقة الكابل','خدمة البث'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} مقابل {random.choice(['إصلاح سباكة','صيانة تكييف','دهان','خدمة تنظيف'])} {pay('ar')}",
    lambda: f"شحنت {random.choice(['رصيد الموبايل','بطاقة شحن','حزمة انترنت'])} بـ {amt('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"سددت خدمات المبنى لشهر {random.choice(['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"دفعت فاتورة {random.choice(['الكهرباء','المياه','الغاز'])} للشقة بـ {amt('ar')} {loc('ar')} {pay('ar')}",
],
"mix": [
    lambda: f"دفعت فاتورة {random.choice(['electricity','المياه','gas','internet'])} of {amt('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"monthly {random.choice(['اشتراك انترنت','phone plan','اشتراك كابل'])} of {amt('mix')} paid {pay('mix')} {tim('mix')}",
    lambda: f"سددت {random.choice(['utility bills','فاتورة كهرباء وميه','phone and internet'])} بقيمة {amt('mix')} {pay('mix')}",
    lambda: f"renewed {random.choice(['اشتراك الإنترنت','phone subscription','باقة كابل'])} for {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"home maintenance charge of {amt('mix')} for {random.choice(['إصلاح سباكة','AC service','تنظيف'])} {pay('mix')}",
    lambda: f"شحنت {random.choice(['mobile recharge','رصيد الموبايل','data bundle'])} بـ {amt('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"building fees for {random.choice(['January','فبراير','March'])} of {amt('mix')} {pay('mix')}",
    lambda: f"دفعت {random.choice(['electricity','gas'])} bill للشقة {amt('mix')} {pay('mix')}",
],
}

# ── 5. Healthcare & Medical ───────────────────────────────────
TEMPLATES["Healthcare & Medical"] = {
"en": [
    lambda: f"visited {random.choice(['the doctor','a specialist','the dentist','the GP','a clinic'])} and paid consultation fee of {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"bought {random.choice(['medicine','prescription drugs','vitamins','supplements','painkillers'])} from {random.choice(['the pharmacy','a drugstore','the hospital pharmacy'])} for {amt('en')} {pay('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['dental treatment','teeth cleaning','a filling','dental checkup'])} at {random.choice(['the dental clinic','my dentist','a dental center'])} {pay('en')}",
    lambda: f"hospital visit fees of {amt('en')} for {random.choice(['checkup','blood tests','X-ray','scan','emergency visit'])} {pay('en')} {tim('en')}",
    lambda: f"health insurance premium of {amt('en')} paid {pay('en')} {tim('en')}",
    lambda: f"physical therapy session {loc('en')} costing {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"bought {random.choice(['medical supplies','bandages','a thermometer','a blood pressure monitor'])} costing {amt('en')} {pay('en')}",
    lambda: f"eye checkup and {random.choice(['new glasses','contact lenses','lenses solution'])} costing {amt('en')} {pay('en')} {tim('en')}",
],
"ar": [
    lambda: f"زرت {random.choice(['الطبيب','طبيب متخصص','طبيب الأسنان','العيادة','المستشفى'])} ودفعت {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"اشتريت {random.choice(['دواء','أدوية','فيتامينات','مكملات غذائية','مسكن آلام'])} من {random.choice(['الصيدلية','صيدلية المستشفى','صيدلية قريبة'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"دفعت {amt('ar')} مقابل {random.choice(['علاج الأسنان','تنظيف الأسنان','حشو ضرس','كشف أسنان'])} {pay('ar')}",
    lambda: f"أجريت {random.choice(['تحاليل دم','أشعة','فحص طبي','كشف طوارئ','تصوير'])} بقيمة {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت قسط {random.choice(['التأمين الصحي','التأمين الطبي'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"جلسة {random.choice(['علاج طبيعي','علاج نفسي','تأهيل'])} {loc('ar')} بـ {amt('ar')} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['مستلزمات طبية','ضمادات','ميزان حرارة','جهاز ضغط'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"فحص النظر و{random.choice(['نظارة جديدة','عدسات لاصقة','محلول عدسات'])} بقيمة {amt('ar')} {pay('ar')} {tim('ar')}",
],
"mix": [
    lambda: f"زرت {random.choice(['the doctor','طبيب متخصص','dentist'])} ودفعت {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"bought {random.choice(['دواء','medicine','vitamins','مكملات'])} from {random.choice(['الصيدلية','the pharmacy'])} for {amt('mix')} {pay('mix')}",
    lambda: f"paid {amt('mix')} for {random.choice(['علاج الأسنان','dental treatment','تنظيف أسنان'])} {pay('mix')}",
    lambda: f"hospital {random.choice(['تحاليل دم','blood tests','أشعة','checkup'])} fees of {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"health insurance قسط of {amt('mix')} paid {pay('mix')} {tim('mix')}",
    lambda: f"physical therapy جلسة {loc('mix')} costing {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"bought {random.choice(['medical supplies','مستلزمات طبية','thermometer'])} costing {amt('mix')} {pay('mix')}",
    lambda: f"eye checkup و{random.choice(['نظارة جديدة','contact lenses'])} costing {amt('mix')} {pay('mix')}",
],
}

# ── 6. Entertainment & Recreation ────────────────────────────
TEMPLATES["Entertainment & Recreation"] = {
"en": [
    lambda: f"bought {random.choice(['movie tickets','cinema tickets','concert tickets','show tickets','event tickets'])} for {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['gym membership','fitness club subscription','yoga class','swimming lessons','sports club fees'])} {pay('en')} {tim('en')}",
    lambda: f"booked {random.choice(['a hotel room','vacation package','resort stay','Airbnb'])} costing {amt('en')} {pay('en')}",
    lambda: f"bought {random.choice(['a game','video game','PS5 game','Xbox game','board game'])} for {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['Netflix','Spotify','Disney+','Apple TV','a streaming subscription','an online gaming subscription'])} {tim('en')} {pay('en')}",
    lambda: f"went to {random.choice(['the amusement park','the zoo','a theme park','a waterpark','a museum','an art gallery'])} paid entry fee {amt('en')} {pay('en')}",
    lambda: f"sports event ticket for {random.choice(['a football match','a basketball game','a tennis match'])} costing {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"hobby supplies for {random.choice(['painting','photography','gaming','reading','music'])} worth {amt('en')} {loc('en')} {pay('en')}",
],
"ar": [
    lambda: f"اشتريت {random.choice(['تذاكر سينما','تذاكر حفلة','تذاكر فعالية','تذاكر عرض'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} مقابل {random.choice(['اشتراك نادي رياضي','عضوية الجيم','حصص يوغا','دروس سباحة'])} {pay('ar')} {tim('ar')}",
    lambda: f"حجزت {random.choice(['فندق','باقة سياحية','إقامة في منتجع','شقة مفروشة'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"اشتريت {random.choice(['لعبة فيديو','لعبة بورد','كنسول جديد'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} اشتراك {random.choice(['نتفليكس','سبوتيفاي','شاهد','ديزني بلس'])} {tim('ar')} {pay('ar')}",
    lambda: f"ذهبت إلى {random.choice(['مدينة الألعاب','حديقة الحيوانات','متحف','ملعب ترفيهي'])} ودفعت {amt('ar')} {pay('ar')}",
    lambda: f"تذكرة مباراة {random.choice(['كرة قدم','كرة سلة','تنس'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"اشتريت مستلزمات هواية {random.choice(['الرسم','التصوير','الألعاب','الموسيقى'])} بـ {amt('ar')} {loc('ar')} {pay('ar')}",
],
"mix": [
    lambda: f"اشتريت {random.choice(['cinema tickets','تذاكر حفلة','event tickets'])} for {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} for {random.choice(['اشتراك نادي','gym membership','حصص يوغا'])} {pay('mix')} {tim('mix')}",
    lambda: f"حجزت {random.choice(['hotel room','فندق','Airbnb'])} costing {amt('mix')} {pay('mix')}",
    lambda: f"اشتريت {random.choice(['video game','لعبة بورد','PS5 game'])} for {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} اشتراك {random.choice(['Netflix','Spotify','شاهد'])} {tim('mix')} {pay('mix')}",
    lambda: f"ذهبت to {random.choice(['the zoo','مدينة الألعاب','a museum'])} paid entry {amt('mix')} {pay('mix')}",
    lambda: f"sports event تذكرة {random.choice(['football match','مباراة كرة قدم'])} costing {amt('mix')} {pay('mix')}",
    lambda: f"hobby supplies for {random.choice(['الرسم','photography','gaming'])} worth {amt('mix')} {pay('mix')}",
],
}

# ── 7. Income ─────────────────────────────────────────────────
TEMPLATES["Income"] = {
"en": [
    lambda: f"received monthly salary of {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"freelance project payment of {amt('en')} received {tim('en')} via {random.choice(['bank transfer','PayPal','Wise','direct deposit'])}",
    lambda: f"bonus payment of {amt('en')} credited to account {tim('en')} {pay('en')}",
    lambda: f"part-time work income of {amt('en')} received {tim('en')}",
    lambda: f"client payment for {random.choice(['design work','consulting','coding','writing','translation'])} worth {amt('en')} received {pay('en')}",
    lambda: f"rental income of {amt('en')} received {tim('en')} {pay('en')}",
    lambda: f"investment returns of {amt('en')} credited {tim('en')}",
    lambda: f"sold {random.choice(['old phone','laptop','furniture','books','clothes'])} for {amt('en')} {pay('en')} {tim('en')}",
],
"ar": [
    lambda: f"استلمت الراتب الشهري {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"تحصلت على {amt('ar')} مقابل {random.choice(['مشروع فريلانس','عمل حر','خدمة مقدمة'])} {tim('ar')} {pay('ar')}",
    lambda: f"استلمت بونص بقيمة {amt('ar')} في {tim('ar')} {pay('ar')}",
    lambda: f"دخل من عمل {random.choice(['جزئي','إضافي','بدوام جزئي'])} بـ {amt('ar')} {tim('ar')}",
    lambda: f"استلمت {amt('ar')} من عميل مقابل {random.choice(['تصميم','استشارة','برمجة','كتابة','ترجمة'])} {pay('ar')}",
    lambda: f"إيراد إيجار بقيمة {amt('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"عائد استثمار بـ {amt('ar')} أضيف للحساب {tim('ar')}",
    lambda: f"بعت {random.choice(['موبايل قديم','لابتوب','أثاث','كتب','ملابس'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
],
"mix": [
    lambda: f"received الراتب الشهري of {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"freelance payment of {amt('mix')} received {tim('mix')} via {random.choice(['bank transfer','تحويل بنكي','PayPal'])}",
    lambda: f"استلمت bonus of {amt('mix')} credited {tim('mix')} {pay('mix')}",
    lambda: f"part-time دخل of {amt('mix')} received {tim('mix')}",
    lambda: f"client payment for {random.choice(['تصميم','coding','استشارة'])} worth {amt('mix')} {pay('mix')}",
    lambda: f"rental income إيجار of {amt('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"investment عائد استثمار of {amt('mix')} credited {tim('mix')}",
    lambda: f"بعت {random.choice(['old phone','laptop','أثاث'])} for {amt('mix')} {pay('mix')} {tim('mix')}",
],
}

# ── 8. Charity & Donations ────────────────────────────────────
TEMPLATES["Charity & Donations"] = {
"en": [
    lambda: f"donated {amt('en')} to {random.choice(['a charity organization','a local NGO','the mosque fund','a relief campaign','a food bank'])} {pay('en')} {tim('en')}",
    lambda: f"monthly charity contribution of {amt('en')} to {random.choice(['an orphan sponsorship program','a healthcare fund','an education charity'])} {pay('en')}",
    lambda: f"donated {amt('en')} for {random.choice(['flood relief','humanitarian aid','disaster response','a school building fund'])} {pay('en')} {tim('en')}",
    lambda: f"Zakat payment of {amt('en')} transferred {pay('en')} {tim('en')}",
    lambda: f"sponsored {random.choice(['an orphan','a student','a family'])} for {amt('en')} per month {pay('en')}",
    lambda: f"charity event contribution of {amt('en')} for {random.choice(['cancer research','children welfare','elderly care'])} {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} as sadaqah {pay('en')} {tim('en')}",
    lambda: f"fundraiser donation of {amt('en')} for {random.choice(['a local mosque','a hospital fund','a school'])} {pay('en')}",
],
"ar": [
    lambda: f"تبرعت بـ {amt('ar')} لـ {random.choice(['منظمة خيرية','جمعية أهلية','صندوق المسجد','حملة إغاثة','بنك طعام'])} {pay('ar')} {tim('ar')}",
    lambda: f"اشتراك شهري في {random.choice(['برنامج كفالة أيتام','صندوق رعاية صحية','جمعية تعليمية'])} بـ {amt('ar')} {pay('ar')}",
    lambda: f"تبرعت بـ {amt('ar')} لـ {random.choice(['إغاثة الفيضانات','مساعدات إنسانية','بناء مدرسة'])} {pay('ar')} {tim('ar')}",
    lambda: f"سددت الزكاة بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"كفلت {random.choice(['يتيماً','طالباً','أسرة محتاجة'])} بـ {amt('ar')} شهرياً {pay('ar')}",
    lambda: f"تبرعت بـ {amt('ar')} في فعالية خيرية لـ {random.choice(['أبحاث السرطان','رعاية الأطفال','رعاية كبار السن'])} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} صدقة {pay('ar')} {tim('ar')}",
    lambda: f"تبرعت بـ {amt('ar')} لـ {random.choice(['مسجد محلي','صندوق مستشفى','مدرسة'])} {pay('ar')}",
],
"mix": [
    lambda: f"تبرعت بـ {amt('mix')} to {random.choice(['charity organization','جمعية خيرية','a local NGO'])} {pay('mix')} {tim('mix')}",
    lambda: f"monthly charity اشتراك of {amt('mix')} to {random.choice(['orphan program','كفالة أيتام'])} {pay('mix')}",
    lambda: f"donated {amt('mix')} لـ {random.choice(['flood relief','إغاثة إنسانية','disaster response'])} {pay('mix')} {tim('mix')}",
    lambda: f"Zakat زكاة payment of {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"sponsored {random.choice(['يتيم','a student','أسرة'])} for {amt('mix')} per month {pay('mix')}",
    lambda: f"charity تبرع of {amt('mix')} for {random.choice(['cancer research','رعاية أطفال'])} {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} صدقة {pay('mix')} {tim('mix')}",
    lambda: f"fundraiser تبرع of {amt('mix')} for {random.choice(['مسجد محلي','a hospital fund'])} {pay('mix')}",
],
}

# ── 9. Financial Services ─────────────────────────────────────
TEMPLATES["Financial Services"] = {
"en": [
    lambda: f"bank transfer of {amt('en')} to {random.choice(['a family member','a friend','a business account','a supplier'])} {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} as {random.choice(['loan installment','mortgage payment','credit card bill','overdraft fee'])} {pay('en')} {tim('en')}",
    lambda: f"ATM withdrawal of {amt('en')} from {random.choice(['the bank branch','a nearby ATM','the airport ATM'])} {tim('en')}",
    lambda: f"currency exchange of {amt('en')} {loc('en')} {tim('en')} {pay('en')}",
    lambda: f"investment in {random.choice(['stocks','mutual funds','gold','crypto','a savings account'])} of {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"bank account fee of {amt('en')} deducted {tim('en')}",
    lambda: f"transferred {amt('en')} between accounts {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} as {random.choice(['processing fee','transaction fee','service charge'])} {pay('en')} {tim('en')}",
],
"ar": [
    lambda: f"حولت {amt('ar')} إلى {random.choice(['فرد من العائلة','صديق','حساب تجاري','مورد'])} {pay('ar')} {tim('ar')}",
    lambda: f"سددت {amt('ar')} كـ {random.choice(['قسط قرض','دفعة رهن','فاتورة بطاقة ائتمان'])} {pay('ar')} {tim('ar')}",
    lambda: f"سحبت {amt('ar')} من {random.choice(['ماكينة الصراف','فرع البنك','ماكينة ATM قريبة'])} {tim('ar')}",
    lambda: f"صرفت {amt('ar')} {loc('ar')} {tim('ar')} {pay('ar')}",
    lambda: f"استثمرت {amt('ar')} في {random.choice(['أسهم','صناديق استثمار','ذهب','ادخار'])} {pay('ar')} {tim('ar')}",
    lambda: f"خصم رسوم حساب بنكي بـ {amt('ar')} {tim('ar')}",
    lambda: f"حولت {amt('ar')} بين الحسابات {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} كـ {random.choice(['رسوم معالجة','رسوم معاملة','رسوم خدمة'])} {pay('ar')} {tim('ar')}",
],
"mix": [
    lambda: f"حولت {amt('mix')} to {random.choice(['family member','فرد من العائلة','a friend'])} {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} as {random.choice(['قسط قرض','loan installment','credit card bill'])} {pay('mix')} {tim('mix')}",
    lambda: f"ATM سحب of {amt('mix')} from {random.choice(['فرع البنك','a nearby ATM'])} {tim('mix')}",
    lambda: f"currency exchange صرف of {amt('mix')} {loc('mix')} {tim('mix')} {pay('mix')}",
    lambda: f"استثمرت {amt('mix')} in {random.choice(['stocks','ذهب','mutual funds'])} {pay('mix')} {tim('mix')}",
    lambda: f"bank fee رسوم of {amt('mix')} deducted {tim('mix')}",
    lambda: f"transferred {amt('mix')} بين الحسابات {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} as {random.choice(['رسوم خدمة','processing fee'])} {pay('mix')} {tim('mix')}",
],
}

# ── 10. Government & Legal ────────────────────────────────────
TEMPLATES["Government & Legal"] = {
"en": [
    lambda: f"paid {random.choice(['traffic fine','speeding ticket','parking violation','court fee'])} of {amt('en')} {pay('en')} {tim('en')}",
    lambda: f"government service fee of {amt('en')} for {random.choice(['passport renewal','ID renewal','visa application','driving license','vehicle registration'])} {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} as {random.choice(['income tax','property tax','annual tax','VAT payment'])} {pay('en')} {tim('en')}",
    lambda: f"legal service fee of {amt('en')} for {random.choice(['a lawyer consultation','document notarization','contract review','legal advice'])} {pay('en')}",
    lambda: f"municipal fees of {amt('en')} for {random.choice(['building permit','business license','annual renewal'])} {pay('en')} {tim('en')}",
    lambda: f"embassy appointment fee of {amt('en')} for {random.choice(['visa application','document attestation'])} {pay('en')} {tim('en')}",
    lambda: f"customs clearance fee of {amt('en')} for {random.choice(['imported goods','a package from abroad','a shipped order'])} {pay('en')} {tim('en')}",
    lambda: f"paid {amt('en')} for {random.choice(['an official translation','document stamping','certificate attestation'])} {pay('en')} {tim('en')}",
],
"ar": [
    lambda: f"دفعت {random.choice(['مخالفة مرورية','غرامة سرعة','مخالفة موقف','رسوم محكمة'])} بـ {amt('ar')} {pay('ar')} {tim('ar')}",
    lambda: f"رسوم خدمة حكومية بقيمة {amt('ar')} مقابل {random.choice(['تجديد جواز السفر','تجديد البطاقة','طلب تأشيرة','رخصة قيادة','تسجيل سيارة'])} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} كـ {random.choice(['ضريبة دخل','ضريبة عقارية','ضريبة سنوية','ضريبة قيمة مضافة'])} {pay('ar')} {tim('ar')}",
    lambda: f"رسوم خدمة قانونية بـ {amt('ar')} مقابل {random.choice(['استشارة محامي','توثيق وثائق','مراجعة عقد','نصيحة قانونية'])} {pay('ar')}",
    lambda: f"رسوم بلدية بـ {amt('ar')} مقابل {random.choice(['ترخيص بناء','رخصة تجارية','تجديد سنوي'])} {pay('ar')} {tim('ar')}",
    lambda: f"رسوم موعد سفارة بـ {amt('ar')} لـ {random.choice(['طلب تأشيرة','تصديق وثائق'])} {pay('ar')} {tim('ar')}",
    lambda: f"رسوم جمركية بـ {amt('ar')} مقابل {random.choice(['بضائع مستوردة','طرد من الخارج','طلب شحن'])} {pay('ar')} {tim('ar')}",
    lambda: f"دفعت {amt('ar')} مقابل {random.choice(['ترجمة رسمية','ختم وثائق','تصديق شهادة'])} {pay('ar')} {tim('ar')}",
],
"mix": [
    lambda: f"دفعت {random.choice(['traffic fine','مخالفة مرورية','speeding ticket'])} of {amt('mix')} {pay('mix')} {tim('mix')}",
    lambda: f"government service fee بـ {amt('mix')} for {random.choice(['passport renewal','تجديد البطاقة','visa application'])} {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} as {random.choice(['ضريبة','income tax','VAT payment'])} {pay('mix')} {tim('mix')}",
    lambda: f"legal رسوم of {amt('mix')} for {random.choice(['استشارة محامي','lawyer consultation','contract review'])} {pay('mix')}",
    lambda: f"municipal رسوم بلدية of {amt('mix')} for {random.choice(['building permit','رخصة تجارية'])} {pay('mix')} {tim('mix')}",
    lambda: f"embassy fee رسوم سفارة of {amt('mix')} for {random.choice(['visa','تأشيرة'])} {pay('mix')} {tim('mix')}",
    lambda: f"customs رسوم جمركية of {amt('mix')} for {random.choice(['imported goods','طرد من الخارج'])} {pay('mix')} {tim('mix')}",
    lambda: f"paid {amt('mix')} for {random.choice(['ترجمة رسمية','official translation'])} {pay('mix')} {tim('mix')}",
],
}

# ══════════════════════════════════════════════════════════════
# GENERATION LOGIC
# ══════════════════════════════════════════════════════════════

CATEGORIES = list(TEMPLATES.keys())

# Realistic language distribution — reflects actual usage in Arabic finance apps
# English dominates (global finance terminology), Arabic is native users,
# code-switched is a real but smaller group
# Also: category weights reflect real spending — Food is most common, Govt least
LANG_RATIOS = {
    "en":  0.45,   # 45% — English dominant
    "ar":  0.30,   # 30% — Arabic native
    "mix": 0.25,   # 25% — code-switched
}

# Category weights — Food/Transport/Shopping are most frequent in real life
# Govt/Legal and Charity are rare
CATEGORY_WEIGHTS = {
    "Food & Dining"              : 0.17,
    "Transportation"             : 0.15,
    "Shopping & Retail"          : 0.14,
    "Utilities & Services"       : 0.13,
    "Healthcare & Medical"       : 0.10,
    "Entertainment & Recreation" : 0.09,
    "Income"                     : 0.08,
    "Financial Services"         : 0.07,
    "Charity & Donations"        : 0.04,
    "Government & Legal"         : 0.03,
}

TOTAL_TARGET = 540_000

def generate_row(category: str, lang: str) -> str:
    templates = TEMPLATES[category][lang]
    fn = random.choice(templates)
    text = fn()
    text = re.sub(r"\s{2,}", " ", text).strip()
    return text

# Build the full row plan
# For each language: total_lang rows split by category weights
row_plan = []  # list of (category, lang_key, lang_label)
for lang_key, lang_ratio in LANG_RATIOS.items():
    lang_label = {"en": "english", "ar": "arabic", "mix": "code-switched"}[lang_key]
    lang_total = int(TOTAL_TARGET * lang_ratio)
    for cat, cat_weight in CATEGORY_WEIGHTS.items():
        n = int(lang_total * cat_weight)
        row_plan.extend([(cat, lang_key, lang_label)] * n)

# shuffle so languages and categories are interleaved
random.shuffle(row_plan)
TOTAL_ACTUAL = len(row_plan)

print(f"Target rows : {TOTAL_TARGET:,}")
print(f"Actual rows : {TOTAL_ACTUAL:,}  (rounding from weights)")
print(f"\nLanguage targets:")
for lang_key, ratio in LANG_RATIOS.items():
    print(f"  {lang_key:4s}: {int(TOTAL_TARGET * ratio):>7,}  ({ratio*100:.0f}%)")
print(f"\nCategory targets (english slice as example):")
for cat, w in CATEGORY_WEIGHTS.items():
    print(f"  {cat:<35}: ~{int(TOTAL_TARGET * 0.45 * w):>5,}  ({w*100:.0f}%)")

print(f"\nGenerating {TOTAL_ACTUAL:,} rows...")
rows_written = 0
with open(OUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["transaction_description", "category", "language"])

    for cat, lang_key, lang_label in row_plan:
        text = generate_row(cat, lang_key)
        writer.writerow([text, cat, lang_label])
        rows_written += 1
        if rows_written % 50000 == 0:
            print(f"  {rows_written:,} rows written...")

print(f"\nDone. {rows_written:,} rows written to:\n  {OUT}")

# verify
import os
size_mb = os.path.getsize(OUT) / (1024 * 1024)
print(f"File size: {size_mb:.1f} MB")

# quick stats
from collections import Counter
with open(OUT, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

lengths = [len(r["transaction_description"]) for r in rows]
print(f"\nText length: min={min(lengths)}  avg={int(sum(lengths)/len(lengths))}  max={max(lengths)}")

cats = Counter(r["category"] for r in rows)
langs = Counter(r["language"] for r in rows)
print("\nCategory distribution:")
for c, n in sorted(cats.items()):
    print(f"  {c}: {n:,}")
print("\nLanguage distribution:")
for l, n in sorted(langs.items()):
    print(f"  {l}: {n:,}")
