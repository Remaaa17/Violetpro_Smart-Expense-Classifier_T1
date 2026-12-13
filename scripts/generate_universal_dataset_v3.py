"""
Universal Dataset Generator v3
================================
Goals vs v2:
  - Duplication < 20%  (via large combinatorial pools)
  - 150,000+ rows
  - Longer varied text: EN avg 30-45, AR avg 20-30, MIX avg 45-65
  - Variable length within each language (short / medium / long templates)
  - Same 3 languages, 10 categories, realistic imbalance
  - Zero keyword leakage

Output: data/raw/universal_dataset_v3.csv
"""

import csv, random, re, os
from pathlib import Path
from itertools import product

random.seed(99)
BASE = Path(__file__).parent.parent
OUT  = BASE / "data" / "raw" / "universal_dataset_v3.csv"

# ═══════════════════════════════════════════════════════════
# LARGE POOL BUILDING BLOCKS  (key to low duplication)
# ═══════════════════════════════════════════════════════════

IDS_SHORT = [f"#{n}" for n in random.sample(range(100, 9999), 500)]

AMOUNTS_EN = [
    "$8","$12","$15","$18","$22","$27","$30","$35","$42","$48",
    "$55","$60","$70","$80","$90","$95","$110","$125","$140","$160",
    "$175","$200","$220","$250","$300","$350","$400","$500",
    "10 USD","20 USD","35 USD","45 USD","60 USD","75 USD","90 USD","120 USD",
    "50 SAR","75 SAR","100 SAR","150 SAR","200 SAR","250 SAR","300 SAR",
    "30 AED","50 AED","80 AED","120 AED","200 AED",
    "100 EGP","200 EGP","300 EGP","500 EGP","750 EGP","1000 EGP",
    "15 KWD","25 KWD","40 KWD","60 KWD",
    "20 BHD","35 BHD",
]

AMOUNTS_AR = [
    "١٠ جنيه","١٥ جنيه","٢٠ جنيه","٢٥ جنيه","٣٠ جنيه","٣٥ جنيه",
    "٤٠ جنيه","٥٠ جنيه","٦٠ جنيه","٧٠ جنيه","٨٠ جنيه","١٠٠ جنيه",
    "١٥٠ جنيه","٢٠٠ جنيه","٢٥٠ جنيه","٣٠٠ جنيه","٥٠٠ جنيه",
    "١٠ ريال","٢٠ ريال","٢٥ ريال","٣٠ ريال","٤٠ ريال","٥٠ ريال",
    "٧٥ ريال","١٠٠ ريال","١٢٥ ريال","١٥٠ ريال","٢٠٠ ريال","٢٥٠ ريال",
    "١٠ درهم","٢٠ درهم","٣٠ درهم","٥٠ درهم","٧٥ درهم","١٠٠ درهم",
    "١٠ دينار","١٥ دينار","٢٠ دينار","٣٠ دينار",
]

AMOUNTS_MX = [
    "50 ريال","75 SAR","100 جنيه","25 USD","200 EGP","30 AED",
    "150 SAR","500 جنيه","60 USD","80 ريال","300 EGP","45 AED",
    "120 SAR","250 جنيه","35 USD","90 ريال","400 EGP","55 AED",
    "175 SAR","20 USD","110 ريال","600 EGP","15 KWD","25 BHD",
]

COUNTRIES = [
    "USA","UK","CANADA","UAE","KSA","EGYPT","JORDAN","KUWAIT",
    "BAHRAIN","QATAR","OMAN","INDIA","AUSTRALIA","GERMANY","FRANCE"
]

LOCATIONS_EN = [
    "Branch","Store","Center","Mall","Online","Campus","Downtown",
    "Strip Mall","Business District","Residential","Station","Plaza",
    "Avenue","Square","Park","Junction","Gateway","Hub","Point","Corner"
]

LOCATIONS_AR = [
    "فرع","متجر","مركز","مول","أونلاين","وسط البلد","محل","سوق",
    "شارع","حي","منطقة","ميدان","بوابة","ساحة","مجمع"
]

TIMES_EN = [
    "Morning","Evening","Night","Afternoon","Weekday","Weekend",
    "Dinner Time","Lunch Time","Early Morning","Late Night",
    "Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday",
    "this week","last week","yesterday","today"
]

TIMES_AR = [
    "الصبح","المساء","الليل","الظهر","يوم الأسبوع","الويكند",
    "الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد",
    "امبارح","النهارده","الأسبوع اللي فات","هذا الأسبوع"
]

PAYMENTS_EN = [
    "Cash","App","Contactless","Card","ACH","Bank Transfer",
    "Online","Visa","Mastercard","Apple Pay","Google Pay","Tap to Pay"
]

PAYMENTS_AR = [
    "كاش","تطبيق","كارت","أونلاين","تحويل","فيزا","ماستر كارت",
    "آبل باي","جوجل باي","تلمس"
]

DESCRIPTORS_EN = [
    "Quick","Express","Premium","Standard","Regular","Special",
    "Annual","Monthly","Weekly","One-time","Recurring"
]

PURPOSES_EN = [
    "for work","for personal use","for home","for the family",
    "for a friend","for the office","for the trip","for the event"
]

NOTES_AR = [
    "للعمل","للبيت","للعائلة","لصديق","للرحلة","للحفلة",
    "الشهري","الأسبوعي","السنوي","مرة واحدة"
]

def p(lst): return random.choice(lst)   # pick one from list
def pid():  return p(IDS_SHORT)
def ploc(): return p(LOCATIONS_EN)
def pctr(): return p(COUNTRIES)
def ptme(): return p(TIMES_EN)
def ppay(): return f"({p(PAYMENTS_EN)})"
def ptme_ar(): return p(TIMES_AR)
def ploc_ar(): return p(LOCATIONS_AR)
def ppay_ar(): return p(PAYMENTS_AR)
def pamt_en(): return p(AMOUNTS_EN)
def pamt_ar(): return p(AMOUNTS_AR)
def pamt_mx(): return p(AMOUNTS_MX)
def pdesc():   return p(DESCRIPTORS_EN)
def ppur():    return p(PURPOSES_EN)
def pnote_ar():return p(NOTES_AR)

# ═══════════════════════════════════════════════════════════
# MERCHANT POOLS — large and varied, NO category keywords
# ═══════════════════════════════════════════════════════════

M = {}   # M[category][language] = list of merchant strings

# ── Food & Dining ───────────────────────────────────────────
M["Food & Dining"] = {
"en": [
    "Dunkin' Donuts","Subway","Panera Bread","In-N-Out","Popeyes","Panda Express",
    "Jersey Mike's","Dairy Queen","Chick-fil-A","Five Guys","Shake Shack",
    "Raising Cane's","Wingstop","Zaxby's","Culver's","Whataburger","Del Taco",
    "Jack in the Box","Steak n Shake","Hardee's","Starbucks","Dunkin",
    "Costa Coffee","Tim Hortons","Dutch Bros","Jamba Juice","Smoothie King",
    "Tropical Smoothie","Waffle House","IHOP","Denny's","Cracker Barrel",
    "Olive Garden","Applebee's","Chili's","TGI Fridays","Red Robin",
    "Buffalo Wild Wings","Outback Steakhouse","Cheesecake Factory",
    "P.F. Chang's","McDonald's","Burger King","Wendy's","KFC","Pizza Hut",
    "Domino's","Papa John's","Little Caesars","Sbarro","Round Table",
    "Talabat","Uber Eats","Jahez","HungerStation","Careem Food",
    "Noon Food","Mrsool","Bakemart","Sweet Factory","Cinnabon",
    "Nando's","Shake Shack KSA","Kudu","Al Baik","Herfy","Mos Burger",
],
"ar": [
    "بيك","هارديز","ماكدونالدز","كنتاكي","ستاربكس","كوستا","مطعم الركن",
    "مطعم البيت","كافيه التحرير","فرن الشام","مطعم نانا","فطار بيه",
    "أكل بيتي","مطعم الحاج","كشري التحرير","مطعم الأمين","سلطة بار",
    "بيتزا ستريت","برجر فاكتوري","مطعم كان زمان","مطعم الطازج",
    "مطعم الوسيم","كافيه ريترو","مطعم الليمون","مطعم الصندوق",
    "مقهى النجوم","الفطير المشلتت","مطعم الدلتا","فول وطعمية",
    "البيتزا الإيطالية","المندي الأصيل","مطعم الشرق","مطعم أم كلثوم",
    "كافيه سقارة","مطعم التراث","شاورما الملك","برجر الشارع",
],
}

# ── Transportation ──────────────────────────────────────────
M["Transportation"] = {
"en": [
    "Lyft","Uber","Via","Zipcar","Hertz","Avis","Enterprise","Budget Rental",
    "SEPTA","MARTA","WMATA","CTA","MTA","BART","PATH","NJ Transit",
    "Amtrak","Greyhound","FlixBus","Megabus","Hawaiian Airlines","Southwest",
    "JetBlue","Spirit","Frontier","Delta","United","American Airlines",
    "Alaska Airlines","Exxon","Chevron","Shell","BP","Valero","Mobil",
    "Careem","inDrive","Swvl","Hala","Jeeny","Bolt","TADA","Grab",
    "Saudi Railways","Haramain","RTA Dubai","Cairo Metro","Makkah Metro",
    "GO Train","TTC","Translink","STM Montreal","OC Transpo",
],
"ar": [
    "أوبر","كريم","إنdrive","سويفل","تاكسي النزهة","تاكسي الأمل",
    "باص الخط","الميكروباص","القطار","مترو المدينة","تاكسي الفرح",
    "خط السوبر","أوتوبيس","سرفيس","ريكشا","عربية أجرة",
    "محطة الوقود","بنزين ستيشن","بترول مصر","Total Egypt",
    "الخطوط السعودية","فلاي دبي","إير عربيا","الاتحاد",
    "هلا تاكسي","باص الحرمين","مترو الرياض","تاكسي الدولي",
],
}

# ── Shopping & Retail ───────────────────────────────────────
M["Shopping & Retail"] = {
"en": [
    "Walmart","Target","Costco","Kroger","Safeway","Meijer","Publix",
    "Whole Foods","Trader Joe's","Aldi","Amazon","eBay","Etsy","Wayfair",
    "Best Buy","B&H Photo","Zara","H&M","Uniqlo","Mango","Forever 21",
    "SHEIN","Nike","Adidas","Under Armour","Lululemon","Nordstrom",
    "Macy's","Bloomingdale's","HomeGoods","TJ Maxx","Marshalls","Burlington",
    "IKEA","Crate and Barrel","Pottery Barn","Noon","Namshi","6th Street",
    "Sivvi","Ounass","Carrefour","LuLu Hypermarket","Panda","Othaim",
    "Bindawood","Harvey Nichols","Marks and Spencer","Next","Primark",
],
"ar": [
    "كارفور","لولو","بنده","العثيم","هايبر ون","سبينيس","فتح الله",
    "مكتبة جرير","مكتبة العبيكان","سوق الجملة","محلات الذهب",
    "باتا","شوز مارت","مول العرب","سيتي ستارز","مدينة نصر",
    "نمشي","سادس ستريت","أوناس","متجر الكل","أبو عوف",
    "متجر الكمبيوتر","متجر الجوالات","محل البناء","سوق العتبة",
    "مجمع التسوق","متجر الإلكترونيات","محل الأثاث","الصيدلية الأمريكية",
],
}

# ── Utilities & Services ────────────────────────────────────
M["Utilities & Services"] = {
"en": [
    "Comcast","Xfinity","AT&T","Verizon","T-Mobile","Sprint","Spectrum",
    "Dish Network","DirecTV","Cox Communications","CenturyLink","Frontier",
    "Con Edison","Pacific Gas","Duke Energy","Southern Company","Dominion",
    "National Grid","Eversource","Ameren","Entergy","FirstEnergy",
    "STC","Mobily","Zain","Etisalat","du","Ooredoo","Jawwal","Umniah",
    "Egypt Telecom","We Telecom","Vodafone EG","Orange EG",
    "Water Authority","Gas Network","Electric Grid","Municipal Services",
    "Stc Pay","Jawwy","Virgin Mobile","Lebara",
],
"ar": [
    "فاتورة النت","الغاز المنزلي","شركة المياه","الكهرباء","اتصالات",
    "STC","موبايلي","زين","دو","اورنج","فودافون","etisalat","we",
    "النظافة","الصرف الصحي","فاتورة الموبايل","فاتورة اللاند لاين",
    "خدمة التنظيف","الكابل","الستلايت","فاتورة الميه",
    "نت الفايبر","الانترنت المنزلي","خط ثابت","رصيد الموبايل",
],
}

# ── Healthcare & Medical ────────────────────────────────────
M["Healthcare & Medical"] = {
"en": [
    "Stanford Medical","Mayo Clinic","Johns Hopkins","Cleveland Clinic","Kaiser",
    "CVS Pharmacy","Walgreens","Rite Aid","Walmart Pharmacy","Costco Pharmacy",
    "Quest Diagnostics","LabCorp","Urgent Care","MinuteClinic","CityMD",
    "Blood Test Lab","X-Ray Clinic","MRI Associates","Radiology Center",
    "Dermatologist Office","Gynecologist Office","Cardiologist Center",
    "Orthopedic Clinic","Neurologist Associates","Dental Associates",
    "Bright Now Dental","Aspen Dental","Castle Dental","LensCrafters",
    "Pearle Vision","For Eyes","Cohen Optical","NMC Dubai","Aster Clinics",
    "Mediclinic","American Hospital","Nahdi","Al Dawaa","Whites Pharmacy",
    "Boots Pharmacy","Bin Sina Pharmacy","Life Pharmacy","Aster Pharmacy",
],
"ar": [
    "صيدلية الدواء","عيادة الدكتور","مستشفى السلامة","مركز الأشعة",
    "تحاليل السريعة","عيادة الأسنان","الصيدلية المركزية","مستشفى النور",
    "النهدي","الدواء","صيدلية رائد","مستشفى الحمادي","عيادة الرياض",
    "صيدلية سيف","صيدلية التميزي","مستشفى الولادة","مركز العلاج",
    "النظارات المركزية","عيادة العيون","طوارئ المستشفى",
    "مستوصف الحي","عيادة الأسنان المركزية","مركز التحاليل",
    "مختبر الحياة","مستشفى الملك","عيادة القلب","مركز العظام",
],
}

# ── Entertainment & Recreation ──────────────────────────────
M["Entertainment & Recreation"] = {
"en": [
    "Netflix","Spotify","Disney+","Apple TV+","HBO Max","Hulu","Amazon Prime",
    "YouTube Premium","Twitch","Steam","PlayStation Network","Xbox Game Pass",
    "AMC Theatres","Regal Cinemas","Cinemark","Alamo Drafthouse",
    "Escape Room","Bowling Alley","Topgolf","Dave and Buster's","Round1",
    "Zoo","Aquarium","Museum of Art","Science Center","Planetarium",
    "Six Flags","Cedar Point","Universal Studios","Busch Gardens",
    "Gold's Gym","Planet Fitness","LA Fitness","Equinox","Anytime Fitness",
    "StubHub","Ticketmaster","SeatGeek","Vivid Seats",
    "VOX Cinemas","Reel Cinemas","Muvi Cinemas","Novo Cinemas",
    "Shahid","Anghami","Deezer","OSN","beIN Sports",
],
"ar": [
    "نتفليكس","شاهد","ويفر","سبوتيفاي","ديزني بلس","أبل تي في",
    "نادي الجيم","سينما نوفو","سينما موفي","فاكس سينما","الملعب",
    "ملعب كرة القدم","نادي الرياضة","حديقة الحيوان","متحف الفن",
    "منتزه الألعاب","البلياردو","البولينج","مركز الألعاب","ملاهي",
    "بلاي ستيشن","اكس بوكس","بلاي زون","تذكرة الحفلة",
    "دار الأوبرا","مسرح الكوميديا","مركز الترفيه","نادي السباحة",
],
}

# ── Income ──────────────────────────────────────────────────
M["Income"] = {
"en": [
    "Payroll Direct Deposit","Wire Transfer Received","ACH Credit",
    "Full-time Salary","Part-time Pay","Freelance Payment","Contract Work",
    "Consulting Fee","Commission Pay","Overtime Pay","Bonus Payment",
    "Rental Income","Dividend Payment","Interest Credit","Refund Credit",
    "Maternity Leave Pay","Paternity Leave Pay","Unemployment Benefit",
    "Pension Credit","Social Security","Tax Refund","Cashback Credit",
    "Side Hustle Pay","Tutoring Fee","Design Invoice","Writing Invoice",
    "Photography Invoice","Translation Fee","Editing Invoice","Coaching Fee",
],
"ar": [
    "راتب الشهر","مكافأة الأداء","عمولة البيع","راتب جزئي","أجر يومي",
    "تحويل مستلم","إيداع مباشر","عائد الإيجار","فائدة البنك",
    "مكافأة نهاية الخدمة","بدل إجازة","أرباح الأسهم","رد مبلغ",
    "أجر العمل الحر","مستحقات العمل","إيداع الراتب","بونص",
    "عائد الاستثمار","أرباح المشروع","دخل إضافي","مكافأة المبيعات",
],
}

# ── Charity & Donations ─────────────────────────────────────
M["Charity & Donations"] = {
"en": [
    "Humane Society","SPCA","Red Cross","Salvation Army","Goodwill",
    "Habitat for Humanity","United Way","World Vision","UNICEF","CARE",
    "Doctors Without Borders","Oxfam","Save the Children","WWF","Amnesty",
    "Local Food Bank","Feeding America","St. Jude","American Cancer Society",
    "Religious Organization","GoFundMe","JustGiving","Kickstarter","Patreon",
    "Al Birr","Zakat Foundation","Islamic Relief","Edhi Foundation","Aga Khan",
    "Qatar Charity","Kuwait Zakat","UAE Red Crescent","Saudi Relief",
],
"ar": [
    "جمعية الخير","جمعية الأمل","صندوق الزكاة","دار الأيتام","جمعية البر",
    "إغاثة الإسلامية","مؤسسة الوقف","صدقة جارية","كفالة يتيم",
    "جمعية الإحسان","هيئة الهلال","صندوق التبرعات","مشروع خير",
    "جمعية رعاية","صندوق الأيتام","مشروع إنساني","الهلال الأحمر",
    "جمعية التضامن","مبادرة الخير","صندوق الإغاثة","قافلة العطاء",
],
}

# ── Financial Services ──────────────────────────────────────
M["Financial Services"] = {
"en": [
    "Chase Bank","Bank of America","Wells Fargo","Citibank","US Bancorp",
    "PNC Bank","Truist","Capital One","TD Bank","Santander",
    "HSBC","Barclays","Lloyds","NatWest","Halifax",
    "PayPal","Venmo","Zelle","Cash App","Wise","Revolut","Remitly",
    "Fidelity","Charles Schwab","Vanguard","E*TRADE","Robinhood",
    "Al Rajhi","SNB","Riyad Bank","NCB","ANB","SAIB",
    "CIB Egypt","NBE","QNB","Emirates NBD","FAB","ADCB",
    "Western Union","MoneyGram","Ria Money Transfer","OFX",
],
"ar": [
    "الراجحي","البنك الأهلي","رياض بنك","بنك الجزيرة","البنك العربي",
    "CIB","البنك الأهلي المصري","قطر الوطني","بنك مصر",
    "باي بال","فيزا","ماستر كارد","حوالة","رسوم التحويل",
    "صرافة","سحب من ATM","فاتورة البطاقة","رسوم الحساب",
    "منصة الاستثمار","سداد","تحويل سريع","خدمة صرف العملة",
],
}

# ── Government & Legal ──────────────────────────────────────
M["Government & Legal"] = {
"en": [
    "DMV","Capitol","Federal Building","County Clerk","City Hall",
    "Post Office","Social Security Office","Immigration Office","Passport Agency",
    "IRS Payment","State Revenue","Tax Authority","Customs Office",
    "Court Clerk","Law Office","Attorney","Legal Aid","Notary Public",
    "Embassy","Consulate","Visa Application Center","USCIS",
    "Police Department","Public Library","City Services","Municipality",
    "Traffic Authority","Licensing Office","Permit Office",
    "MOI Saudi","Jawazat","Muqeem","Absher Services","Baladiya",
],
"ar": [
    "وزارة الداخلية","إدارة المرور","البلدية","الجوازات","الأحوال المدنية",
    "مكتب العمل","الضرائب","الجمارك","المحكمة","كاتب العدل",
    "السفارة","القنصلية","مركز الخدمات","المركبات","الترخيص",
    "خدمات حكومية","أبشر","مقيم","وزارة المالية","هيئة الزكاة",
    "بوابة الحكومة","مجلس البلدي","مكتب الجوازات","سجل تجاري",
],
}

# ═══════════════════════════════════════════════════════════
# TEMPLATE BUILDERS — multiple length tiers per language
# Short  / Medium / Long — chosen randomly per row
# ═══════════════════════════════════════════════════════════

def build_en(cat: str) -> str:
    merchant = p(M[cat]["en"])
    tier = random.choices(["short","medium","long"], weights=[25,45,30])[0]

    if tier == "short":
        opts = [
            merchant,
            f"{merchant} {pid()}",
            f"{merchant} - {pctr()}",
            f"{merchant} {ppay()}",
            f"{pdesc()} {merchant}",
            f"{merchant} - {ptme()}",
            f"{merchant} {ploc()}",
        ]
    elif tier == "medium":
        opts = [
            f"{merchant} {pid()} - {pctr()}",
            f"{merchant} - {pctr()} {ploc()}",
            f"{merchant} {pid()} {ppay()}",
            f"{merchant} {ploc()} - {ptme()}",
            f"{pdesc()} {merchant} - {pctr()} {ppay()}",
            f"{merchant} {pid()} {ploc()}",
            f"{merchant} - {ptme()} {ppay()}",
            f"{merchant} {pamt_en()} {ploc()}",
            f"{merchant} {pid()} - {pctr()} {ppay()}",
        ]
    else:  # long
        opts = [
            f"{merchant} {pid()} - {pctr()} {ploc()} {ppay()}",
            f"{pdesc()} {merchant} {pid()} - {pctr()} {ploc()}",
            f"{merchant} - {pctr()} {ploc()} - {ptme()} {ppay()}",
            f"{merchant} {pid()} {pamt_en()} - {pctr()} {ppay()}",
            f"{merchant} {pid()} - {pctr()} {ploc()} - {ptme()}",
            f"{pdesc()} {merchant} {pamt_en()} {ploc()} {ppay()}",
            f"{merchant} {pid()} {ploc()} - {ptme()} {ppur()}",
            f"{merchant} - {pctr()} {ploc()} {pamt_en()} {ppay()}",
        ]
    return p(opts)[:60].strip()


def build_ar(cat: str) -> str:
    merchant = p(M[cat]["ar"])
    tier = random.choices(["short","medium","long"], weights=[30,45,25])[0]

    if tier == "short":
        opts = [
            merchant,
            f"{merchant} {ploc_ar()}",
            f"{merchant} {ppay_ar()}",
            f"{merchant} - {ptme_ar()}",
        ]
    elif tier == "medium":
        opts = [
            f"{merchant} {ploc_ar()} {ppay_ar()}",
            f"{merchant} - {ptme_ar()} {ppay_ar()}",
            f"{merchant} {pamt_ar()} {ppay_ar()}",
            f"{merchant} {ploc_ar()} - {ptme_ar()}",
            f"{merchant} {pamt_ar()} {ploc_ar()}",
            f"{merchant} {ppay_ar()} {pnote_ar()}",
        ]
    else:  # long
        opts = [
            f"{merchant} {pamt_ar()} {ploc_ar()} {ppay_ar()}",
            f"{merchant} {ploc_ar()} {pamt_ar()} - {ptme_ar()}",
            f"{merchant} {pamt_ar()} {ppay_ar()} {pnote_ar()}",
            f"{merchant} {ploc_ar()} {ppay_ar()} {ptme_ar()}",
            f"{merchant} {pamt_ar()} {ploc_ar()} {pnote_ar()}",
        ]
    return p(opts)[:55].strip()


def build_mix(cat: str) -> str:
    merchant_en = p(M[cat]["en"])
    merchant_ar = p(M[cat]["ar"])
    tier = random.choices(["short","medium","long"], weights=[15,45,40])[0]

    # Arabic verbs / action words per category
    VERBS = {
        "Food & Dining"              : ["اكلت في","طلبت من","دفعت في","اشتريت من","جربت"],
        "Transportation"             : ["ركبت","دفعت","حجزت","اخدت","سافرت مع"],
        "Shopping & Retail"          : ["اشتريت من","طلبت من","دفعت في","جبت من"],
        "Utilities & Services"       : ["دفعت","سددت","جددت","شحنت"],
        "Healthcare & Medical"       : ["راحت","زرت","دفعت في","راجعت"],
        "Entertainment & Recreation" : ["اشتركت في","دفعت","رحت","شاهدت في","لعبت في"],
        "Income"                     : ["استلمت","وصل","تحصلت على","دخل"],
        "Charity & Donations"        : ["تبرعت لـ","دفعت لـ","ساعدت في","دعمت"],
        "Financial Services"         : ["حولت عبر","دفعت لـ","سحبت من","استثمرت في"],
        "Government & Legal"         : ["دفعت في","زرت","راجعت","سددت في"],
    }
    verb = p(VERBS.get(cat, ["دفعت في"]))

    if tier == "short":
        opts = [
            f"{verb} {merchant_en}",
            f"{verb} {merchant_en} {pamt_mx()}",
            f"{merchant_en} {ploc_ar()}",
        ]
    elif tier == "medium":
        opts = [
            f"{verb} {merchant_en} {pamt_mx()} {ppay_ar()}",
            f"{verb} {merchant_en} {ploc_ar()} {pamt_mx()}",
            f"{verb} {merchant_en} - {ptme_ar()} {pamt_mx()}",
            f"{verb} {merchant_en} {pamt_mx()} {ploc_ar()}",
            f"{verb} {merchant_ar} {pamt_mx()} {ppay_ar()}",
            f"{merchant_en} {pid()} {ploc_ar()} {pamt_mx()}",
        ]
    else:  # long
        opts = [
            f"{verb} {merchant_en} {pamt_mx()} {ploc_ar()} {ppay_ar()}",
            f"{verb} {merchant_en} {pid()} {pamt_mx()} - {ptme_ar()}",
            f"{verb} {merchant_en} {ploc_ar()} {pamt_mx()} {pnote_ar()}",
            f"{verb} {merchant_en} - {pctr()} {pamt_mx()} {ppay_ar()}",
            f"{verb} {merchant_en} {pamt_mx()} {ppay_ar()} {pnote_ar()}",
            f"{verb} {merchant_ar} {pamt_mx()} {ploc_ar()} - {ptme_ar()}",
            f"{merchant_en} {pid()} {ploc_ar()} {pamt_mx()} {ppay_ar()}",
        ]
    return p(opts)[:70].strip()


BUILDERS = {"en": build_en, "ar": build_ar, "mix": build_mix}

# ═══════════════════════════════════════════════════════════
# GENERATION CONFIG
# ═══════════════════════════════════════════════════════════

LANG_RATIOS = {"en": 0.45, "ar": 0.30, "mix": 0.25}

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

TOTAL_TARGET = 150_000

row_plan = []
for lang_key, lang_ratio in LANG_RATIOS.items():
    lang_label = {"en":"english","ar":"arabic","mix":"code-switched"}[lang_key]
    lang_total = int(TOTAL_TARGET * lang_ratio)
    for cat, cat_weight in CATEGORY_WEIGHTS.items():
        n = int(lang_total * cat_weight)
        row_plan.extend([(cat, lang_key, lang_label)] * n)

random.shuffle(row_plan)
TOTAL_ACTUAL = len(row_plan)

print(f"Target  : {TOTAL_TARGET:,}")
print(f"Actual  : {TOTAL_ACTUAL:,}")
print(f"\nLanguage targets:")
for k,r in LANG_RATIOS.items():
    print(f"  {k}: {int(TOTAL_TARGET*r):,}  ({r*100:.0f}%)")
print(f"\nCategory targets:")
for c,w in CATEGORY_WEIGHTS.items():
    print(f"  {c:<35}: {int(TOTAL_TARGET*w):,}  ({w*100:.0f}%)")

# ═══════════════════════════════════════════════════════════
# WRITE CSV
# ═══════════════════════════════════════════════════════════
print(f"\nGenerating...")
rows_written = 0
with open(OUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["transaction_description","category","language"])
    for cat, lang_key, lang_label in row_plan:
        text = BUILDERS[lang_key](cat)
        writer.writerow([text, cat, lang_label])
        rows_written += 1
        if rows_written % 50000 == 0:
            print(f"  {rows_written:,} rows...")

print(f"\nDone. {rows_written:,} rows -> {OUT}")

# ═══════════════════════════════════════════════════════════
# VERIFY
# ═══════════════════════════════════════════════════════════
import pandas as pd
df = pd.read_csv(OUT)
df["len"]  = df["transaction_description"].str.len()
df["wc"]   = df["transaction_description"].str.split().str.len()
n_uniq     = df["transaction_description"].nunique()
dup_rate   = (1 - n_uniq / len(df)) * 100

print(f"File size  : {os.path.getsize(OUT)/1024/1024:.1f} MB")
print(f"Total rows : {len(df):,}")
print(f"Unique     : {n_uniq:,}  ({100-dup_rate:.1f}%)")
print(f"Dup rate   : {dup_rate:.2f}%")

print(f"\nLength by language:")
for lang, grp in df.groupby("language"):
    l = grp["len"]
    w = grp["wc"]
    print(f"  {lang:<15}: chars avg={l.mean():.0f} med={l.median():.0f} "
          f"min={l.min()} max={l.max()} | words avg={w.mean():.1f} max={w.max()}")

print(f"\nCategory distribution:")
print(df["category"].value_counts().to_string())

print(f"\nSample texts (3 per category):")
for cat in sorted(df["category"].unique()):
    print(f"\n  {cat}:")
    for t in df[df["category"]==cat]["transaction_description"].sample(3, random_state=7).tolist():
        print(f"    [{len(t):2d}] {t}")

print("\nKeyword leak check:")
leaks_check = {
    "Food & Dining"       : ["food","dining","restaurant","meal"],
    "Transportation"      : ["transportation","taxi","transport"],
    "Shopping & Retail"   : ["shopping","retail"],
    "Utilities & Services": ["utility","utilities"],
    "Healthcare & Medical": ["healthcare","medical"],
    "Entertainment & Recreation": ["entertainment","recreation"],
    "Charity & Donations" : ["charity","donation"],
    "Financial Services"  : ["financial service"],
    "Government & Legal"  : ["government","legal"],
}
any_leak = False
for cat, words in leaks_check.items():
    subset = df[df["category"]==cat]["transaction_description"].str.lower()
    for w in words:
        rate = subset.str.contains(r"\b"+w+r"\b", regex=True, na=False).mean()*100
        if rate > 5:
            print(f"  LEAK: '{w}' in {cat}: {rate:.1f}%")
            any_leak = True
if not any_leak:
    print("  No keyword leakage.")

print("\nDONE")
