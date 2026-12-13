"""
Universal Dataset Generator v2
================================
English  : HuggingFace style — MerchantName #ID - Country Location (Payment)
           avg ~25-30 chars, NO category keywords in text
Arabic   : Colloquial short style — avg ~18-22 chars
Mixed    : Arabic verb + English merchant/amount — avg ~40-55 chars
           Both follow same rule: NO category keywords

Language ratio : EN 45% / AR 30% / MX 25%
Category ratio : realistic weights (Food 17% ... Govt 3%)
Total          : ~540,000 rows
Output         : data/raw/universal_dataset_v2.csv
"""

import csv
import random
import re
from pathlib import Path

random.seed(42)
BASE = Path(__file__).parent.parent
OUT  = BASE / "data" / "raw" / "universal_dataset_v2.csv"

# ═══════════════════════════════════════════════════════════
# SHARED BUILDING BLOCKS
# ═══════════════════════════════════════════════════════════

IDS = [f"#{random.randint(1000,9999)}" for _ in range(300)]

COUNTRIES    = ["USA","UK","CANADA","INDIA","AUSTRALIA","UAE","KSA","EGYPT","JORDAN","KUWAIT"]
COUNTRIES_AR = ["أمريكا","بريطانيا","كندا","الإمارات","السعودية","مصر","الكويت","الأردن"]
LOCATIONS_EN = ["Branch","Store","Center","Mall","Online","Campus","Downtown","Strip Mall",
                "Business District","Residential","Station"]
LOCATIONS_AR = ["فرع","متجر","مركز","مول","أونلاين","وسط البلد","محل","سوق"]
TIMES_EN     = ["Morning","Evening","Night","Afternoon","Weekday","Weekend","Dinner Time","Lunch Time"]
TIMES_AR     = ["الصبح","المساء","الليل","الظهر","يوم الأسبوع","الويكند"]
PAYMENTS_EN  = ["Cash","App","Contactless","Card","ACH","Bank Transfer","Online"]
PAYMENTS_AR  = ["كاش","تطبيق","كارت","أونلاين","تحويل"]

AMOUNTS_EN   = ["$10","$25","$50","$75","$100","$150","$200","$300",
                "50 SAR","100 SAR","200 SAR","75 AED","30 USD","500 EGP"]
AMOUNTS_AR   = ["١٠ جنيه","٢٥ ريال","٥٠ جنيه","١٠٠ ريال","٢٠٠ جنيه","٧٥ درهم","٣٠٠ جنيه"]
AMOUNTS_MX   = ["50 ريال","100 SAR","25 جنيه","200 EGP","75 SAR","500 جنيه","30 USD"]

def r_id():    return random.choice(IDS)
def r_ctr():   return random.choice(COUNTRIES)
def r_loc():   return random.choice(LOCATIONS_EN)
def r_time():  return random.choice(TIMES_EN)
def r_pay():   return f"({random.choice(PAYMENTS_EN)})"
def r_amt_en():return random.choice(AMOUNTS_EN)
def r_amt_ar():return random.choice(AMOUNTS_AR)
def r_amt_mx():return random.choice(AMOUNTS_MX)
def r_loc_ar():return random.choice(LOCATIONS_AR)
def r_time_ar():return random.choice(TIMES_AR)
def r_pay_ar():return random.choice(PAYMENTS_AR)

# Optional suffix patterns — added randomly to vary length
def en_suffix():
    opts = [
        "",
        f" - {r_ctr()}",
        f" {r_id()}",
        f" - {r_time()}",
        f" {r_loc()}",
        f" {r_pay()}",
        f" {r_id()} - {r_ctr()}",
        f" - {r_ctr()} {r_loc()}",
        f" {r_id()} {r_loc()} - {r_time()}",
        f" - {r_ctr()} {r_pay()}",
        f" {r_id()} {r_pay()}",
        f" {r_loc()} {r_pay()}",
        f" - {r_ctr()} {r_loc()} {r_pay()}",
    ]
    return random.choice(opts)

def ar_suffix():
    opts = [
        "",
        f" {r_loc_ar()}",
        f" - {r_time_ar()}",
        f" {r_pay_ar()}",
        f" {r_loc_ar()} {r_pay_ar()}",
        f" - {r_time_ar()} {r_pay_ar()}",
    ]
    return random.choice(opts)

# ═══════════════════════════════════════════════════════════
# MERCHANT POOLS — NO category keywords
# Each pool is a list of merchant/place names only
# ═══════════════════════════════════════════════════════════

MERCHANTS = {

"Food & Dining": {
"en": [
    "Dunkin' Donuts","Subway","Panera Bread","In-N-Out","Popeyes","Panda Express",
    "Jersey Mike's","Dairy Queen","Chick-fil-A","Five Guys","Shake Shack",
    "Raising Cane's","Wingstop","Zaxby's","Culver's","Whataburger",
    "Del Taco","Jack in the Box","Steak n Shake","Hardee's",
    "Starbucks","Dunkin","Costa Coffee","Tim Hortons","Dutch Bros",
    "Jamba Juice","Smoothie King","Tropical Smoothie","Orange Julius",
    "Waffle House","IHOP","Denny's","Cracker Barrel","Bob Evans",
    "Olive Garden","Applebee's","Chili's","TGI Fridays","Red Robin",
    "Buffalo Wild Wings","Outback Steakhouse","LongHorn Steakhouse",
    "Cheesecake Factory","P.F. Chang's","Benihana","Ruth's Chris",
    "McDonald's","Burger King","Wendy's","KFC","Pizza Hut",
    "Domino's","Papa John's","Little Caesars","Sbarro","Round Table",
    "Talabat","Uber Eats","Jahez","HungerStation","Careem Food",
    "Noon Food","Mrsool","Bakemart","Sweet Factory","Cinnabon",
],
"ar": [
    "بيك","هارديز","ماكدونالدز","كنتاكي","ستاربكس","كوستا","مطعم الركن",
    "مطعم البيت","كافيه التحرير","فرن الشام","مطعم نانا","فطار بيه",
    "أكل بيتي","مطعم الحاج","كشري التحرير","مطعم الأمين","سلطة بار",
    "بيتزا ستريت","برجر فاكتوري","مطعم كان زمان","مطعم الطازج",
    "مطعم الوسيم","كافيه ريترو","مطعم الليمون","مطعم الصندوق",
    "مقهى النجوم","الفطير المشلتت","مطعم الدلتا","فول وطعمية",
],
"mix": [
    ("اشتريت من","Starbucks"),("اكلت في","McDonald's"),("طلبت من","Talabat"),
    ("دفعت في","KFC"),("اكلت في","Pizza Hut"),("طلبت من","Uber Eats"),
    ("اشتريت من","Domino's"),("دفعت في","Burger King"),("طلبت من","Jahez"),
    ("اكلت في","Panera Bread"),("دفعت في","Hardee's"),("طلبت من","HungerStation"),
    ("اشتريت من","Costa Coffee"),("اكلت في","Chili's"),("دفعت في","Cinnabon"),
],
},

"Transportation": {
"en": [
    "Lyft","Uber","Via","Zipcar","Hertz","Avis","Enterprise","Budget Rental",
    "SEPTA","MARTA","WMATA","CTA","MTA","BART","PATH","NJ Transit",
    "Amtrak","Greyhound","FlixBus","Megabus",
    "Hawaiian Airlines","Southwest","JetBlue","Spirit","Frontier",
    "Delta","United","American Airlines","Alaska Airlines","Sun Country",
    "Exxon","Chevron","Shell","BP","Valero","Mobil","76 Gas",
    "EasyJet","Ryanair","Wizz Air","Vueling","Transavia",
    "Careem","inDrive","Swvl","Hala","Jeeny","Bolt",
    "Saudi Railways","Haramain","RTA Dubai","Nol Card","Cairo Metro",
],
"ar": [
    "أوبر","كريم","إنdrive","سويفل","تاكسي النزهة","تاكسي الأمل",
    "باص الخط","الميكروباص","القطار","مترو المدينة","تاكسي الفرح",
    "خط السوبر","أوتوبيس","سرفيس","ريكشا","عربية أجرة",
    "محطة الوقود","بنزين ستيشن","بترول مصر","Total Egypt",
    "الخطوط السعودية","فلاي دبي","إير عربيا","الاتحاد",
],
"mix": [
    ("ركبت","Uber"),("دفعت","Lyft"),("اخدت","Careem"),("ركبت","inDrive"),
    ("حجزت","Amtrak"),("دفعت","Delta"),("ركبت","Swvl"),("حجزت","Ryanair"),
    ("دفعت","Chevron"),("ملأت بنزين من","Shell"),("ركبت","Bolt"),("حجزت","JetBlue"),
    ("دفعت","Saudi Railways"),("اخدت","Haramain"),("ركبت","MTA"),
],
},

"Shopping & Retail": {
"en": [
    "Walmart","Target","Costco","Kroger","Safeway","Meijer","Publix",
    "Whole Foods","Trader Joe's","Aldi","Lidl","Aldi US",
    "Amazon","eBay","Etsy","Wayfair","Chewy","Zappos",
    "Best Buy","Fry's Electronics","B&H Photo","Micro Center",
    "Zara","H&M","Uniqlo","Mango","Forever 21","SHEIN",
    "Nike","Adidas","Under Armour","Lululemon","Fabletics",
    "Nordstrom","Macy's","Bloomingdale's","Saks Fifth Avenue",
    "HomeGoods","TJ Maxx","Marshalls","Burlington","Ross",
    "IKEA","Crate and Barrel","Pottery Barn","Williams Sonoma",
    "Noon","Namshi","6th Street","Sivvi","Ounass","Brands4less",
    "Carrefour","LuLu Hypermarket","Panda","Othaim","Bindawood",
],
"ar": [
    "كارفور","لولو","بنده","العثيم","هايبر ون","سبينيس","فتح الله",
    "مكتبة جرير","مكتبة العبيكان","سوق الجملة","محلات الذهب",
    "باتا","شوز مارت","مول العرب","سيتي ستارز","مدينة نصر",
    "نمشي","سادس ستريت","أوناس","برانדز فور ليس",
    "متجر الكل","الصيدلية الأمريكية","أبو عوف","فاتح الله",
    "متجر الكمبيوتر","متجر الجوالات","محل البناء",
],
"mix": [
    ("اشتريت من","Zara"),("اشتريت من","H&M"),("اشتريت من","Nike"),
    ("اشتريت من","Adidas"),("طلبت من","Amazon"),("اشتريت من","Noon"),
    ("اشتريت من","IKEA"),("اشتريت من","Namshi"),("طلبت من","Carrefour"),
    ("اشتريت من","Walmart"),("طلبت من","eBay"),("اشتريت من","Uniqlo"),
    ("اشتريت من","Mango"),("طلبت من","Wayfair"),("اشتريت من","SHEIN"),
],
},

"Utilities & Services": {
"en": [
    "Comcast","Xfinity","AT&T","Verizon","T-Mobile","Sprint","Spectrum",
    "Dish Network","DirecTV","Cox Communications","CenturyLink","Frontier",
    "Con Edison","Pacific Gas","Duke Energy","Southern Company","Dominion",
    "National Grid","Eversource","Ameren","Entergy","FirstEnergy",
    "DSL Provider","Broadband Co","Cable Network","Public WiFi","Mobile Hotspot",
    "STC","Mobily","Zain","Etisalat","du","Ooredoo","Jawwal","Umniah",
    "Egypt Telecom","We Telecom","Vodafone EG","Orange EG",
    "Water Authority","Gas Network","Electric Grid","Municipal Services",
],
"ar": [
    "فاتورة النت","الغاز المنزلي","شركة المياه","الكهرباء","اتصالات",
    "STC","موبايلي","زين","دو","اورنج","فودافون","etisalat","we",
    "النظافة","الصرف الصحي","فاتورة الموبايل","فاتورة اللاند لاين",
    "خدمة التنظيف","الكابل","الستلايت","فاتورة الميه",
],
"mix": [
    ("دفعت فاتورة","Comcast"),("دفعت","AT&T"),("دفعت فاتورة","Verizon"),
    ("دفعت","STC"),("دفعت فاتورة","Mobily"),("دفعت","Zain"),
    ("دفعت فاتورة","Spectrum"),("دفعت","Etisalat"),("دفعت فاتورة","du"),
    ("دفعت","Orange EG"),("دفعت فاتورة","Vodafone EG"),("دفعت","we"),
    ("دفعت فاتورة","Cox Communications"),("دفعت","T-Mobile"),("دفعت فاتورة","DirecTV"),
],
},

"Healthcare & Medical": {
"en": [
    "Stanford Medical","Mayo Clinic","Johns Hopkins","Cleveland Clinic","Kaiser",
    "CVS Pharmacy","Walgreens","Rite Aid","Walmart Pharmacy","Costco Pharmacy",
    "Quest Diagnostics","LabCorp","Urgent Care","MinuteClinic","CityMD",
    "Blood Test","X-Ray Center","MRI Center","Radiology Associates",
    "Dermatologist","Gynecologist","Cardiologist","Orthopedic","Neurologist",
    "Dental Associates","Bright Now Dental","Aspen Dental","Castle Dental",
    "LensCrafters","Pearle Vision","For Eyes","Cohen Fashion Optical",
    "NMC Dubai","Aster Clinics","Mediclinic","American Hospital Dubai",
    "Nahdi","Al Dawaa","Whites Pharmacy","Boots Pharmacy",
],
"ar": [
    "صيدلية الدواء","عيادة الدكتور","مستشفى السلامة","مركز الأشعة",
    "تحاليل السريعة","عيادة الأسنان","الصيدلية المركزية","مستشفى النور",
    "النهدي","الدواء","صيدلية رائد","مستشفى الحمادي","عيادة الرياض",
    "صيدلية سيف","صيدلية التميزي","مستشفى الولادة","مركز العلاج",
    "النظارات المركزية","عيادة العيون","طوارئ المستشفى",
],
"mix": [
    ("راحت","CVS Pharmacy"),("دفعت في","Walgreens"),("زرت","Mayo Clinic"),
    ("راحت","Urgent Care"),("دفعت في","Quest Diagnostics"),("زرت","MinuteClinic"),
    ("راحت","Dental Associates"),("دفعت في","Nahdi"),("زرت","Aster Clinics"),
    ("راحت","Kaiser"),("دفعت في","NMC Health"),("زرت","LensCrafters"),
    ("راحت","Walgreens"),("دفعت في","Al Dawaa"),("زرت","Stanford Health"),
],
},

"Entertainment & Recreation": {
"en": [
    "Netflix","Spotify","Disney+","Apple TV+","HBO Max","Hulu","Amazon Prime",
    "YouTube Premium","Twitch","Steam","PlayStation Network","Xbox Game Pass",
    "AMC Theatres","Regal Cinemas","Cinemark","Alamo Drafthouse","Marcus Theatres",
    "Escape Room","Bowling Alley","Topgolf","Dave and Buster's","Round1",
    "Zoo","Aquarium","Museum of Art","Science Center","Planetarium",
    "Six Flags","Cedar Point","Universal Studios","Busch Gardens",
    "Gold's Gym","Planet Fitness","LA Fitness","Equinox","Anytime Fitness",
    "StubHub","Ticketmaster","SeatGeek","Vivid Seats","AXS",
    "VOX Cinemas","Reel Cinemas","Muvi Cinemas","Novo Cinemas",
],
"ar": [
    "نتفليكس","شاهد","ويفر","سبوتيفاي","ديزني بلس","أبل تي في",
    "نادي الجيم","سينما نوفو","سينما موفي","فاكس سينما","الملعب",
    "ملعب كرة القدم","نادي الرياضة","حديقة الحيوان","متحف الفن",
    "منتزه الألعاب","البلياردو","البولينج","مركز الألعاب","ملاهي",
    "بلاي ستيشن","اكس بوكس","بلاي زون","تذكرة الحفلة","فيلم",
],
"mix": [
    ("اشتركت في","Netflix"),("دفعت","Spotify"),("اشتركت في","Disney+"),
    ("دفعت","PlayStation Network"),("اشتركت في","HBO Max"),("دفعت","Hulu"),
    ("رحت","VOX Cinemas"),("دفعت في","Topgolf"),("رحت","Escape Room"),
    ("دفعت","Xbox Game Pass"),("رحت","Gold's Gym"),("اشتركت في","YouTube Premium"),
    ("دفعت","Ticketmaster"),("رحت","Bowling Alley"),("اشتركت في","Twitch"),
],
},

"Income": {
"en": [
    "Full-time Salary","Part-time Pay","Freelance Payment","Contract Work",
    "Consulting Fee","Commission Pay","Overtime Pay","Bonus Payment",
    "Rental Income","Dividend Payment","Interest Credit","Refund Credit",
    "Payroll Direct Deposit","Wire Transfer Received","ACH Credit",
    "Maternity Leave Pay","Paternity Leave Pay","Unemployment Benefit",
    "Pension Credit","Social Security","Tax Refund","Cashback Credit",
    "Side Hustle Pay","Tutoring Fee","Design Invoice","Writing Invoice",
],
"ar": [
    "راتب الشهر","مكافأة الأداء","عمولة البيع","راتب جزئي","أجر يومي",
    "تحويل مستلم","إيداع مباشر","عائد الإيجار","فائدة البنك",
    "مكافأة نهاية الخدمة","بدل إجازة","أرباح الأسهم","رد مبلغ",
    "أجر العمل الحر","مستحقات العمل","إيداع الراتب","بونص",
],
"mix": [
    ("استلمت","Freelance Payment"),("وصل","Payroll Direct Deposit"),
    ("استلمت","Consulting Fee"),("وصل","Wire Transfer Received"),
    ("استلمت","Overtime Pay"),("وصل","Commission Pay"),
    ("استلمت","Bonus Payment"),("وصل","ACH Credit"),
    ("استلمت","Rental Income"),("وصل","Tax Refund"),
    ("استلمت","Dividend Payment"),("وصل","Cashback Credit"),
    ("استلمت","Design Invoice"),("وصل","Part-time Pay"),("استلمت","Tutoring Fee"),
],
},

"Charity & Donations": {
"en": [
    "Humane Society","SPCA","Red Cross","Salvation Army","Goodwill",
    "Habitat for Humanity","United Way","World Vision","UNICEF","CARE",
    "Doctors Without Borders","Oxfam","Save the Children","WWF","Amnesty",
    "Local Food Bank","Feeding America","St. Jude","American Cancer Society",
    "Religious Organization","Mosque Fund","Church Tithe","Temple Donation",
    "GoFundMe","JustGiving","Kickstarter","Indiegogo","Patreon",
    "Al Birr","Zakat Foundation","Islamic Relief","Edhi Foundation","Aga Khan",
],
"ar": [
    "جمعية الخير","جمعية الأمل","صندوق الزكاة","دار الأيتام","جمعية البر",
    "إغاثة الإسلامية","مؤسسة الوقف","صدقة جارية","كفالة يتيم",
    "جمعية الإحسان","هيئة الهلال","صندوق التبرعات","مشروع خير",
    "جمعية رعاية","صندوق الأيتام","تبرع مسجد","مشروع إنساني",
],
"mix": [
    ("تبرعت لـ","Humane Society"),("تبرعت لـ","Red Cross"),
    ("تبرعت لـ","Goodwill"),("تبرعت لـ","UNICEF"),
    ("تبرعت لـ","World Vision"),("تبرعت لـ","Zakat Foundation"),
    ("تبرعت لـ","Islamic Relief"),("تبرعت لـ","Al Birr"),
    ("تبرعت لـ","GoFundMe"),("تبرعت لـ","Local Food Bank"),
    ("تبرعت لـ","Oxfam"),("تبرعت لـ","Doctors Without Borders"),
    ("تبرعت لـ","Save the Children"),("تبرعت لـ","Patreon"),("تبرعت لـ","Feeding America"),
],
},

"Financial Services": {
"en": [
    "Chase Bank","Bank of America","Wells Fargo","Citibank","US Bancorp",
    "PNC Bank","Truist","Capital One","TD Bank","Santander",
    "HSBC","Barclays","Lloyds","NatWest","Halifax",
    "PayPal","Venmo","Zelle","Cash App","Wise","Revolut","Remitly",
    "Fidelity","Charles Schwab","Vanguard","E*TRADE","Robinhood",
    "American Express","Discover","Mastercard","Visa Services",
    "Al Rajhi","SNB","Riyad Bank","NCB","ANB","SAIB",
    "CIB Egypt","NBE","QNB","Emirates NBD","FAB","ADCB",
    "Investment Advisor","Investment Account","ATM Withdrawal","Wire Fee",
],
"ar": [
    "الراجحي","البنك الأهلي","رياض بنك","بنك الجزيرة","البنك العربي",
    "CIB","البنك الأهلي المصري","قطر الوطني","بنك مصر","الفجر",
    "باي بال","فيزا","ماستر كارد","حوالة","رسوم التحويل",
    "صرافة","سحب من ATM","فاتورة البطاقة","رسوم الحساب",
    "أرامكو ترست","تداول","فروة","منصة الاستثمار",
],
"mix": [
    ("حولت عبر","PayPal"),("دفعت لـ","Wise"),("حولت عبر","Venmo"),
    ("دفعت لـ","Cash App"),("حولت عبر","Zelle"),("دفعت لـ","Revolut"),
    ("دفعت في","Chase Bank"),("حولت لـ","Al Rajhi"),("دفعت في","Riyad Bank"),
    ("سحبت من","ATM Withdrawal"),("دفعت","Fidelity"),("حولت عبر","Remitly"),
    ("دفعت لـ","Robinhood"),("حولت عبر","Western Union"),("دفعت في","HSBC"),
],
},

"Government & Legal": {
"en": [
    "DMV","Capitol","Federal Building","County Clerk","City Hall",
    "Post Office","Social Security Office","Immigration Office","Passport Agency",
    "IRS Payment","State Revenue","Tax Authority","Customs Office",
    "Court Clerk","Law Office","Attorney","Legal Aid","Notary",
    "Embassy","Consulate","Visa Application Center","USCIS",
    "Police Department","Fire Department","Public Library","City Services",
    "Municipality","Traffic Authority","Licensing Office","Permit Office",
    "MOI Saudi","ABSHER","Jawazat","Muqeem","Absher Services",
],
"ar": [
    "وزارة الداخلية","إدارة المرور","البلدية","الجوازات","الأحوال المدنية",
    "مكتب العمل","الضرائب","الجمارك","المحكمة","كاتب العدل",
    "السفارة","القنصلية","مركز الخدمات","المركبات","الترخيص",
    "خدمات حكومية","أبشر","مقيم","وزارة المالية","هيئة الزكاة",
],
"mix": [
    ("دفعت في","DMV"),("زرت","Embassy"),("دفعت في","IRS Payment"),
    ("زرت","City Hall"),("دفعت في","Passport Agency"),("زرت","Consulate"),
    ("دفعت في","Customs Office"),("زرت","County Clerk"),("دفعت في","MOI Saudi"),
    ("زرت","USCIS"),("دفعت في","Traffic Authority"),("زرت","Jawazat"),
    ("دفعت في","Municipality"),("زرت","Law Office"),("دفعت في","Notary"),
],
},

}

# ═══════════════════════════════════════════════════════════
# TEXT BUILDERS — length guided by real data
# EN:  avg ~25-30  (HuggingFace style)
# AR:  avg ~18-22  (colloquial short)
# MIX: avg ~40-50  (Arabic verb + EN merchant + amount)
# ═══════════════════════════════════════════════════════════

def build_en(cat):
    merchant = random.choice(MERCHANTS[cat]["en"])
    # Random suffix that keeps avg around 25-30
    suf = en_suffix()
    text = merchant + suf
    # Trim if too long (keep under 55 chars)
    return text[:55].strip()

def build_ar(cat):
    merchant = random.choice(MERCHANTS[cat]["ar"])
    suf = ar_suffix()
    text = merchant + suf
    return text[:40].strip()

def build_mix(cat):
    pair    = random.choice(MERCHANTS[cat]["mix"])
    verb    = pair[0]
    merchant= pair[1]
    amount  = r_amt_mx()
    # Vary structure slightly
    patterns = [
        f"{verb} {merchant} {amount}",
        f"{verb} {merchant} بـ {amount}",
        f"{verb} {merchant} {r_time_ar()} {amount}",
        f"{verb} {merchant} {amount} {r_pay_ar()}",
        f"{verb} {merchant} من {r_loc_ar()} {amount}",
        f"{verb} {merchant} {amount} {r_time_ar()}",
    ]
    text = random.choice(patterns)
    return text[:70].strip()

BUILDERS = {"en": build_en, "ar": build_ar, "mix": build_mix}

# ═══════════════════════════════════════════════════════════
# GENERATION CONFIG — same imbalanced ratios as before
# ═══════════════════════════════════════════════════════════

CATEGORIES = list(MERCHANTS.keys())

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

TOTAL_TARGET = 540_000

# Build row plan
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
for k, r in LANG_RATIOS.items():
    print(f"  {k}: {int(TOTAL_TARGET*r):,}  ({r*100:.0f}%)")
print(f"\nCategory targets:")
for c, w in CATEGORY_WEIGHTS.items():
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
        if rows_written % 100000 == 0:
            print(f"  {rows_written:,} rows...")

print(f"\nDone. {rows_written:,} rows -> {OUT}")

# ═══════════════════════════════════════════════════════════
# VERIFY
# ═══════════════════════════════════════════════════════════
import os
print(f"File size : {os.path.getsize(OUT)/1024/1024:.1f} MB")

import pandas as pd
df = pd.read_csv(OUT)
df['len'] = df['transaction_description'].str.len()

print(f"\nLength by language:")
for lang, grp in df.groupby('language'):
    print(f"  {lang:<15}: avg={grp['len'].mean():.0f}  min={grp['len'].min()}  max={grp['len'].max()}")

print(f"\nCategory distribution:")
print(df['category'].value_counts().to_string())

print(f"\nLanguage distribution:")
print(df['language'].value_counts().to_string())

print(f"\nSample texts per category (3 each):")
for cat in sorted(df['category'].unique()):
    print(f"\n  {cat}:")
    for t in df[df['category']==cat]['transaction_description'].sample(3, random_state=1).tolist():
        print(f"    [{len(t):2d}] {t}")

# Check for keyword leakage
print("\nKeyword leak check:")
leaks = {
    "Food & Dining"       : ["food","dining","restaurant","meal","lunch","dinner"],
    "Transportation"      : ["transportation","taxi","transport"],
    "Shopping & Retail"   : ["shopping","retail"],
    "Utilities & Services": ["utility","utilities","service"],
    "Healthcare & Medical": ["healthcare","medical","health"],
    "Entertainment"       : ["entertainment","recreation"],
    "Income"              : [],
    "Charity & Donations" : ["charity","donation"],
    "Financial Services"  : ["financial","service"],
    "Government & Legal"  : ["government","legal"],
}
any_leak = False
for cat, words in leaks.items():
    if not words:
        continue
    subset = df[df['category']==cat]['transaction_description'].str.lower()
    for w in words:
        rate = subset.str.contains(r'\b'+w+r'\b', regex=True, na=False).mean()*100
        if rate > 5:
            print(f"  LEAK: '{w}' in {cat}: {rate:.1f}%")
            any_leak = True
if not any_leak:
    print("  No significant keyword leakage found.")
