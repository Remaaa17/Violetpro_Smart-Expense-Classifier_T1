"""
Generate Large Mixed Arabic-English Transaction Dataset
Realistic distribution with imbalanced categories
"""

import pandas as pd
import random
import os
from datetime import datetime, timedelta

# English transaction templates by category
ENGLISH_TEMPLATES = {
    "Food & Dining": [
        "Starbucks coffee purchase", "McDonald's lunch meal", "Pizza Hut delivery",
        "Subway sandwich", "KFC family meal", "Burger King order",
        "Domino's Pizza online", "Dunkin' Donuts breakfast", "Chili's dinner",
        "Olive Garden reservation", "Panera Bread bakery", "Chipotle burrito bowl",
        "Wendy's drive-thru", "Taco Bell late night", "Arby's roast beef",
        "Five Guys burger", "Buffalo Wild Wings", "Cheesecake Factory",
        "Carrefour grocery shopping", "Walmart grocery", "Kroger weekly shopping",
        "Target food section", "Whole Foods organic", "Trader Joe's",
        "Local restaurant payment", "Food truck purchase", "Coffee shop",
        "Bakery fresh bread", "Ice cream parlor", "Juice bar"
    ],
    "Shopping & Retail": [
        "Amazon electronics purchase", "Nike shoes online", "Zara clothing shopping",
        "H&M fashion store", "IKEA furniture", "Best Buy electronics",
        "Target store purchase", "Walmart shopping", "Costco wholesale",
        "Home Depot tools", "Lowe's hardware", "Macy's department store",
        "Nordstrom clothing", "Gap store", "Old Navy apparel",
        "Apple Store product", "Samsung Galaxy phone", "Dell laptop purchase",
        "ASOS online fashion", "eBay auction win", "Etsy handmade item",
        "Sephora cosmetics", "Ulta beauty products", "Bath & Body Works",
        "GameStop video games", "Barnes & Noble books", "Office Depot supplies",
        "Staples stationery", "PetSmart pet supplies", "Michael's crafts"
    ],
    "Transportation": [
        "Uber ride to airport", "Lyft downtown trip", "Taxi cab fare",
        "Shell gas station fuel", "BP petrol purchase", "Chevron gasoline",
        "ExxonMobil fuel", "Metro card refill", "Bus ticket purchase",
        "Train fare payment", "Parking fee downtown", "Airport parking",
        "Toll road payment", "Car wash service", "Oil change maintenance",
        "Tire rotation service", "Vehicle registration", "Insurance premium",
        "Uber Eats delivery fee", "Careem ride", "Bolt taxi service",
        "Bike rental fee", "Scooter sharing", "Car rental - Hertz",
        "Enterprise rent-a-car", "Budget car rental", "Zipcar hourly rental"
    ],
    "Entertainment & Recreation": [
        "Netflix monthly subscription", "Spotify Premium payment", "Disney+ streaming",
        "HBO Max subscription", "Amazon Prime Video", "Hulu subscription",
        "Cinema tickets AMC", "Movie theater popcorn", "IMAX ticket",
        "PlayStation Store game", "Xbox Game Pass", "Steam game purchase",
        "Nintendo eShop", "Concert tickets Ticketmaster", "Sports event ticket",
        "Gym membership Planet Fitness", "Yoga class payment", "Swimming pool fee",
        "Tennis court booking", "Golf club membership", "Bowling alley",
        "Escape room experience", "Amusement park entry", "Zoo admission",
        "Museum ticket", "Theater play tickets", "Comedy show entry",
        "Book club subscription", "Audible audiobooks", "Kindle Unlimited"
    ],
    "Healthcare & Medical": [
        "CVS Pharmacy prescription", "Walgreens medication", "Rite Aid pharmacy",
        "Doctor consultation fee", "Dentist appointment", "Eye exam optometrist",
        "Lab test Quest Diagnostics", "X-ray imaging center", "MRI scan",
        "Physical therapy session", "Chiropractor appointment", "Mental health counseling",
        "Hospital emergency visit", "Urgent care clinic", "Telemedicine consultation",
        "Vaccination shot", "Blood test laboratory", "Annual checkup",
        "Dermatologist visit", "Cardiologist consultation", "Pediatrician appointment",
        "Orthopedic surgeon", "Health insurance premium", "Medical equipment",
        "Wheelchair purchase", "Hearing aid", "CPAP machine", "Glucose monitor"
    ],
    "Utilities & Services": [
        "Electricity bill payment", "Water bill quarterly", "Gas utility bill",
        "Internet service Comcast", "AT&T mobile phone bill", "Verizon wireless",
        "T-Mobile monthly plan", "Cable TV subscription", "Satellite TV",
        "Home security system", "Trash collection fee", "Sewage service",
        "HOA monthly dues", "Property tax payment", "Homeowners insurance",
        "Renter's insurance", "Pest control service", "Lawn care maintenance",
        "Plumbing repair service", "Electrical work", "HVAC maintenance",
        "House cleaning service", "Laundry service", "Dry cleaning",
        "Storage unit rental", "Post office shipping", "FedEx delivery",
        "UPS package shipping", "Notary service", "Legal consultation"
    ],
    "Income": [
        "Monthly salary deposit", "Bi-weekly paycheck", "Freelance project payment",
        "Consulting fee received", "Bonus payment", "Commission earned",
        "Dividend received", "Stock dividend payout", "Interest income",
        "Rental income deposit", "Airbnb guest payment", "Side hustle revenue",
        "Tax refund received", "Social security payment", "Pension deposit",
        "Investment return", "Capital gains", "Royalty payment",
        "Gift money received", "Cashback reward", "Rebate received",
        "Contest prize winning", "Lottery ticket win", "Reimbursement received",
        "Scholarship deposit", "Grant funding", "Sponsorship payment",
        "Affiliate commission", "YouTube ad revenue", "Blog income"
    ]
}

# Arabic transaction templates by category
ARABIC_TEMPLATES = {
    "Food & Dining": [
        "شراء من مطعم ماكدونالدز", "كنتاكي وجبة عائلية", "بيتزا هت توصيل",
        "كوفي شوب كافيه", "مطعم البيك وجبة", "كشري أبو طارق",
        "فول وطعمية من المحل", "مشتريات من السوبر ماركت", "خبز من المخبز",
        "عصير طبيعي من المحل", "حلويات من الحلواني", "لحمة من الجزار",
        "خضار من السوق", "فواكه طازجة", "سمك من السوق",
        "دجاج من المحل", "أرز وزيت من البقالة", "مكرونة ومعلبات",
        "جبنة ولبن من السوبر", "شاي وقهوة", "سكر وملح",
        "توابل ومواد غذائية", "وجبة في مطعم شعبي", "مشاوي من المطعم",
        "كبدة ومخ", "كباب وكفتة", "فراخ مشوية", "بطاطس محمرة",
        "شاورما من المحل", "فطور من الكافتيريا"
    ],
    "Shopping & Retail": [
        "ملابس من محل الملابس", "حذاء من متجر الأحذية", "موبايل جديد",
        "لابتوب من محل الكمبيوتر", "شنطة من المحل", "نضارة شمس",
        "ساعة يد", "إكسسوارات نسائية", "عطور ومستحضرات",
        "أدوات منزلية", "أجهزة كهربائية", "ثلاجة جديدة",
        "غسالة أطباق", "مكنسة كهربائية", "مروحة", "تكييف",
        "أثاث من المعرض", "كنب وترابيزة", "سرير جديد",
        "دولاب ملابس", "مفروشات للبيت", "ستائر وسجاد",
        "أدوات مطبخ", "حلل وطناجر", "أطباق وأكواب",
        "كتب من المكتبة", "أدوات مدرسية", "شنطة مدرسية",
        "ألعاب أطفال من محل الألعاب", "لعبة إلكترونية"
    ],
    "Transportation": [
        "بنزين من المحطة", "سولار للعربية", "غاز طبيعي للسيارة",
        "أوبر رحلة للمطار", "كريم توصيلة", "تاكسي من الموقف",
        "تكت مترو", "أتوبيس من المحطة", "ميكروباص للشغل",
        "رسوم موقف العربيات", "باركينج المول", "جراج السيارة",
        "تأمين العربية", "ترخيص السيارة السنوي", "فحص دوري",
        "صيانة العربية", "تغيير زيت الموتور", "غسيل السيارة",
        "إطارات جديدة", "بطارية للعربية", "فرامل وتيل",
        "توصيلة بالعربية", "مشوار خاص", "رحلة للمصيف",
        "بنزينة على الطريق", "رسوم الطريق السريع", "كوبري",
        "نفق أحمد حمدي", "عبارة نقل السيارات"
    ],
    "Entertainment & Recreation": [
        "نتفليكس إشتراك شهري", "شاهد في آي بي", "OSN رسوم",
        "سينما تذكرة فيلم", "فشار ومشروبات", "ملاهي دخول",
        "نادي إشتراك شهري", "جيم رسوم", "حمام سباحة",
        "ملعب كورة حجز", "ملعب تنس", "بلياردو ساعة",
        "بلاي ستيشن لعبة", "ستيم ألعاب", "يوتيوب بريميوم",
        "سبوتيفاي موسيقى", "حفلة موسيقية تذكرة", "مباراة كرة قدم",
        "تذكرة مسرح", "معرض فني دخول", "متحف زيارة",
        "حديقة الحيوان", "أكوا بارك", "كافيه شيشة",
        "بوكس ليلة", "بولينج جيم", "كارتينج سباق",
        "رحلة سفاري", "غوص في البحر", "رحلة بحرية"
    ],
    "Healthcare & Medical": [
        "صيدلية أدوية", "روشتة من الدكتور", "كشف طبي",
        "دكتور أسنان", "تنضيف الأسنان", "حشو ضرس",
        "تحاليل طبية", "أشعة سينية", "سونار",
        "معمل تحاليل دم", "رسم قلب", "ضغط وسكر فحص",
        "مستشفى خاص كشف", "عملية جراحية", "علاج طبيعي جلسة",
        "نضارة طبية", "عدسات لاصقة", "فحص نظر",
        "تطعيمات للأطفال", "كشف نساء وتوليد", "متابعة حمل",
        "تأمين صحي إشتراك", "أدوية مزمنة شهرية", "أنسولين",
        "جبيرة أو جبس", "كرسي متحرك", "عكاز طبي",
        "جهاز ضغط منزلي", "جهاز سكر", "كمامات طبية"
    ],
    "Utilities & Services": [
        "فاتورة الكهرباء", "فاتورة المياه", "فاتورة الغاز الطبيعي",
        "إنترنت منزلي فاتورة", "موبايل فودافون فاتورة", "اتصالات رصيد",
        "أورانج باقة", "وي WE رسوم", "رسيفر بين سبورت",
        "صيانة المنزل", "كهربائي تصليح", "سباك أعمال",
        "نجار تصليح", "دهان شقة", "نقاش أعمال",
        "تنضيف المنزل عاملة", "مكوى ملابس", "غسيل سجاد",
        "مبيد حشرات", "تصليح تكييف", "صيانة ثلاجة",
        "بواب إكرامية", "حارس العمارة", "جمعية الملاك",
        "رسوم إدارية", "خدمة عملاء", "توصيل طلبات",
        "بريد مصري", "شحن بضاعة", "نقل أثاث"
    ],
    "Income": [
        "مرتب الشهر", "راتب نص الشهر", "دخل إضافي",
        "مشروع فريلانس", "عمولة مبيعات", "بونص من الشركة",
        "حوافز شهرية", "أرباح مشروع", "دخل من تجارة",
        "فوائد بنكية", "أرباح أسهم", "توزيعات أرباح",
        "إيجار شقة", "دخل من عقار", "ريع أرض",
        "مكافأة مالية", "جائزة مسابقة", "هدية نقدية",
        "فلوس من الوالد", "مساعدة مالية", "منحة دراسية",
        "مكافأة نهاية الخدمة", "معاش تقاعد", "دعم حكومي",
        "استرداد ضريبة", "تعويض تأمين", "رد فلوس مشتريات",
        "بيع حاجة قديمة", "يوتيوب أرباح", "فيسبوك دخل"
    ]
}

# Code-switched templates (natural Arabic-English mixing)
CODE_SWITCHED_TEMPLATES = {
    "Food & Dining": [
        "انا دفعت فاتورة Pizza Hut امبارح", "جبت وجبة من McDonald's النهاردة",
        "اشتريت coffee من Starbucks الصبح", "طلبت delivery من KFC",
        "رحت Carrefour واشتريت grocery", "دفعت فلوس ل Subway sandwich",
        "أكلت lunch في Chili's", "اشتريت fresh juice من المحل",
        "دفعت bill بتاع المطعم", "جبت breakfast من Dunkin Donuts",
        "طلبت online order من Domino's", "رحت restaurant مع صحابي",
        "دفعت في grocery store", "اشتريت items من supermarket",
        "جبت وجبة عائلية family meal", "دفعت checkout في cashier",
        "اشتريت organic vegetables", "جبت fresh bread من bakery",
        "دفعت payment لل waiter", "أخدت menu وطلبت order",
        "دفعت cash في counter", "استخدمت credit card للدفع",
        "أكلت dinner في dining room", "طلبت takeaway order",
        "دفعت tip للعامل", "جبت snacks من المحل"
    ],
    "Shopping & Retail": [
        "اشتريت laptop من Amazon", "جبت mobile جديد online",
        "دفعت فلوس ل Nike shoes", "اشتريت clothes من Zara",
        "رحت IKEA واشتريت furniture", "جبت electronics من Best Buy",
        "طلبت items من website", "دفعت بال credit card",
        "اشتريت fashion من H&M store", "جبت accessories جديدة",
        "رحت mall واشتريت shopping", "دفعت في cashier",
        "اشتريت products من online store", "استلمت delivery امبارح",
        "دفعت invoice الشهر ده", "جبت items من retail store",
        "اشتريت brand جديد", "دفعت payment بتاع orders",
        "رحت outlet واشتريت discount items", "جبت offers من sale",
        "دفعت checkout في store", "استخدمت voucher للخصم",
        "اشتريت premium quality", "جبت collection كاملة",
        "دفعت installments شهرية", "رحت showroom واشتريت",
        "جبت spare parts", "اشتريت warranty extended"
    ],
    "Transportation": [
        "دفعت فلوس ل Uber ride", "أخدت taxi للشغل",
        "ملأت بنزين fuel من station", "دفعت parking fee",
        "رحت بال metro النهاردة", "أخدت bus للبيت",
        "دفعت toll على highway", "ملأت tank بتاع car",
        "استخدمت Careem للتوصيل", "دفعت driver النهاردة",
        "رحت gas station", "دفعت maintenance للعربية",
        "عملت oil change", "اشتريت tires جديدة",
        "دفعت insurance premium", "جددت license السنة دي",
        "دفعت registration fees", "عملت checkup للعربية",
        "رحت service center", "دفعت mechanic للتصليح",
        "ملأت gasoline regular", "دفعت car wash",
        "أخدت ride share", "استخدمت app للحجز",
        "دفعت airport transfer", "رحت بال taxi cab",
        "دفعت meter النهاردة", "أخدت trip طويلة"
    ],
    "Entertainment & Recreation": [
        "دفعت subscription ل Netflix", "اشتريت premium في Spotify",
        "رحت cinema واشتريت ticket", "دفعت popcorn و drinks",
        "اشتغلت membership في gym", "دفعت monthly fees",
        "اشتريت game من PlayStation Store", "دفعت subscription ل Xbox",
        "رحت concert امبارح", "اشتريت tickets online",
        "دفعت entry لل club", "اشترك في streaming service",
        "رحت amusement park", "دفعت admission fees",
        "لعبت bowling مع friends", "دفعت session في pool",
        "اشتريت premium account", "دفعت annual membership",
        "رحت theater واشتريت seats", "دفعت booking online",
        "اشترك في fitness class", "دفعت trainer fees",
        "رحت sports event", "اشتريت VIP tickets",
        "دفعت access لل lounge", "استخدمت subscription benefits",
        "رحت event النهاردة", "دفعت cover charge"
    ],
    "Healthcare & Medical": [
        "اشتريت medicine من pharmacy", "دفعت prescription drugs",
        "رحت doctor للكشف", "دفعت consultation fee",
        "عملت checkup طبي", "دفعت lab tests",
        "رحت dentist النهاردة", "عملت cleaning للأسنان",
        "دفعت X-ray imaging", "عملت blood test",
        "اشتريت medical supplies", "دفعت insurance premium",
        "رحت clinic للمتابعة", "دفعت specialist doctor",
        "عملت ultrasound scan", "اشتريت vitamins من store",
        "دفعت therapy session", "رحت emergency room",
        "عملت vaccination shot", "دفعت medical bills",
        "اشتريت equipment طبي", "دفعت surgery costs",
        "رحت hospital للعلاج", "عملت MRI scan",
        "دفعت physiotherapy", "اشتريت prescription glasses",
        "عملت annual physical", "دفعت copay للتأمين"
    ],
    "Utilities & Services": [
        "دفعت electricity bill الشهر ده", "دفعت water فاتورة",
        "دفعت internet bill", "جددت mobile plan",
        "دفعت WiFi subscription", "جددت data package",
        "دفعت cable TV", "اشترك في streaming",
        "دفعت maintenance للشقة", "رحت plumber للتصليح",
        "دفعت electrician fees", "عملت AC maintenance",
        "دفعت cleaning service", "رحت laundry",
        "دفعت utilities الشهرية", "جددت insurance policy",
        "دفعت home security", "اشترك في service",
        "دفعت delivery fees", "استخدمت courier service",
        "رحت post office", "دفعت shipping costs",
        "عملت repairs للبيت", "دفعت contractor",
        "جددت subscription", "دفعت monthly bill",
        "استخدمت premium service", "دفعت installation fees"
    ],
    "Income": [
        "استلمت salary الشهر ده", "وصلني paycheck النهاردة",
        "دخلني freelance payment", "استلمت project fees",
        "وصلني bonus من company", "دخلني commission",
        "استلمت dividend من stocks", "وصلني interest من bank",
        "دخلني rental income", "استلمت rent الشهر ده",
        "وصلني refund من taxes", "دخلني cashback",
        "استلمت reimbursement", "وصلني transfer",
        "دخلني side hustle income", "استلمت gig payment",
        "وصلني scholarship", "دخلني grant money",
        "استلمت prize من competition", "وصلني gift money",
        "دخلني investment returns", "استلمت capital gains",
        "وصلني royalty payment", "دخلني passive income",
        "استلمت pension deposit", "وصلني social security"
    ]
}

# Countries and currencies
ARABIC_COUNTRIES = ["Egypt", "Saudi Arabia", "UAE", "Jordan", "Morocco"]
ENGLISH_COUNTRIES = ["USA", "UK", "Canada", "Australia", "India"]

CURRENCIES = {
    "Egypt": "EGP", "Saudi Arabia": "SAR", "UAE": "AED", "Jordan": "JOD", "Morocco": "MAD",
    "USA": "USD", "UK": "GBP", "Canada": "CAD", "Australia": "AUD", "India": "INR"
}

# Realistic category distribution (imbalanced)
# Food & Shopping are most common, Income less frequent
CATEGORY_WEIGHTS = {
    "Food & Dining": 0.30,          # 30% - Most frequent
    "Shopping & Retail": 0.25,      # 25%
    "Transportation": 0.15,         # 15%
    "Utilities & Services": 0.12,   # 12%
    "Entertainment & Recreation": 0.10,  # 10%
    "Healthcare & Medical": 0.05,   # 5%
    "Income": 0.03                  # 3% - Least frequent (realistic)
}

# Language distribution (balanced for realistic code-switching)
LANGUAGE_WEIGHTS = {
    "English": 0.40,        # 40% pure English
    "Arabic": 0.25,         # 25% pure Arabic  
    "Code-Switched": 0.35   # 35% natural code-switching
}

def generate_mixed_transaction(category, language_type):
    """Generate a single transaction based on category and language"""
    
    if language_type == "English":
        description = random.choice(ENGLISH_TEMPLATES[category])
        country = random.choice(ENGLISH_COUNTRIES)
        
    elif language_type == "Arabic":
        description = random.choice(ARABIC_TEMPLATES[category])
        country = random.choice(ARABIC_COUNTRIES)
        
    else:  # Code-Switched
        description = random.choice(CODE_SWITCHED_TEMPLATES[category])
        country = random.choice(ARABIC_COUNTRIES)
    
    currency = CURRENCIES[country]
    
    return {
        "transaction_description": description,
        "category": category,
        "country": country,
        "currency": currency
    }

def generate_large_dataset(num_records=1000000):
    """Generate large realistic mixed dataset"""
    
    print(f"🚀 Generating {num_records:,} mixed Arabic-English transactions...")
    print(f"⏱️  Estimated time: {num_records//10000} seconds (~{num_records//600000} minutes)")
    
    transactions = []
    
    # Create weighted lists for sampling
    categories = list(CATEGORY_WEIGHTS.keys())
    category_probs = list(CATEGORY_WEIGHTS.values())
    
    languages = list(LANGUAGE_WEIGHTS.keys())
    language_probs = list(LANGUAGE_WEIGHTS.values())
    
    for i in range(num_records):
        # Select category and language based on weights
        category = random.choices(categories, weights=category_probs, k=1)[0]
        language = random.choices(languages, weights=language_probs, k=1)[0]
        
        # Generate transaction
        transaction = generate_mixed_transaction(category, language)
        transactions.append(transaction)
        
        # Progress indicator every 50K records
        if (i + 1) % 50000 == 0:
            pct = ((i + 1) / num_records) * 100
            print(f"  ✓ Generated {i+1:,} records... ({pct:.1f}%)")
    
    # Create DataFrame
    df = pd.DataFrame(transactions)
    
    # Shuffle to mix categories
    print(f"  🔀 Shuffling records...")
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

def print_dataset_stats(df):
    """Print dataset statistics"""
    print("\n📊 Dataset Statistics:")
    print(f"  Total Records: {len(df):,}")
    print(f"\n  Category Distribution:")
    for cat, count in df['category'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"    {cat:30s}: {count:6,} ({pct:5.2f}%)")
    
    print(f"\n  Language Distribution:")
    arabic_count = df['transaction_description'].str.contains('[\u0600-\u06FF]', regex=True).sum()
    english_only = len(df) - arabic_count
    print(f"    Contains Arabic: {arabic_count:,} ({(arabic_count/len(df)*100):.2f}%)")
    print(f"    English Only:    {english_only:,} ({(english_only/len(df)*100):.2f}%)")
    
    print(f"\n  Country Distribution:")
    for country, count in df['country'].value_counts().head(10).items():
        pct = (count / len(df)) * 100
        print(f"    {country:15s}: {count:6,} ({pct:5.2f}%)")

if __name__ == "__main__":
    # Generate dataset - 1 MILLION RECORDS
    df = generate_large_dataset(num_records=1000000)
    
    # Print statistics
    print_dataset_stats(df)
    
    # Save to CSV
    output_path = "data/raw/mixed_arabic_english_1M.csv"
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\n✅ Dataset saved to: {output_path}")
    
    # Show sample
    print(f"\n📋 Sample Records:")
    print(df.head(10).to_string(index=False))
    
    print(f"\n✨ Generation complete!")
    print(f"📦 Final file size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
