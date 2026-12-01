"""
Generate 50K fully code-switched Arabic-English dataset
Natural mixing with longer, conversational sentences
"""

import pandas as pd
import random
import os

# Extended code-switched templates with longer, natural sentences
CODE_SWITCHED_TEMPLATES = {
    "Food & Dining": [
        "انا امبارح رحت McDonald's واشتريت Big Mac meal مع fries و Coke الكبير",
        "دفعت الصبح في Starbucks حوالي 150 جنيه عشان cappuccino و croissant",
        "طلبت delivery من Pizza Hut النهاردة large pizza مع extra cheese و garlic bread",
        "رحت مع صحابي Chili's وأكلنا dinner ودفعت bill كامل حوالي 800 جنيه",
        "اشتريت من Carrefour grocery shopping فيها vegetables و fruits و dairy products",
        "جبت breakfast من Dunkin Donuts فيها dozen donuts مع iced coffee",
        "طلبت online order من KFC family meal فيها 12 pieces chicken مع coleslaw",
        "دفعت في restaurant local حوالي 500 جنيه على seafood platter مع appetizers",
        "رحت Subway واشتريت footlong sandwich مع chips و soda combo",
        "اشتريت من supermarket weekly shopping فيها meat و rice و oil وحاجات كتير",
        "جبت lunch من Burger King Whopper meal مع onion rings بدل fries",
        "طلبت من food delivery app pizza مع pasta و salad للعيلة كلها",
        "دفعت في coffee shop حوالي 200 جنيه على cappuccino و cake slice",
        "رحت grocery store واشتريت household items و cleaning supplies مع food",
        "اشتريت fresh juice من المحل orange juice مع carrot كوباية كبيرة",
        "جبت من bakery fresh bread و croissants و pastries للفطار",
        "طلبت takeaway من Chinese restaurant fried rice مع sweet and sour chicken",
        "دفعت tip للwaiter حوالي 50 جنيه عشان service كان excellent",
        "رحت fast food restaurant واشتريت combo meal مع upgrade ل large size",
        "اشتريت من organic store healthy snacks و protein bars و nuts",
        "جبت ice cream من parlor three scoops مع toppings و waffle cone",
        "طلبت breakfast combo من cafe scrambled eggs مع toast و coffee",
        "دفعت في dining room bill بتاع family dinner كان around 1200 جنيه",
        "رحت buffet restaurant و أكلت all you can eat ودفعت per person",
        "اشتريت meal prep containers عشان أحضر weekly meals من supermarket"
    ],
    "Shopping & Retail": [
        "اشتريت laptop جديد من Amazon Dell Inspiron 15 مع 16GB RAM و SSD",
        "جبت Nike shoes من online store running shoes مع discount code",
        "دفعت في Zara حوالي 2000 جنيه على winter collection clothes جديدة",
        "رحت IKEA واشتريت bedroom furniture set فيها bed و dresser و nightstand",
        "اشتريت من Best Buy Samsung TV 55 inch 4K مع soundbar و mounting bracket",
        "جبت iPhone 15 Pro Max من Apple Store مع AppleCare insurance",
        "طلبت من website fashion items fيها dresses و tops و accessories",
        "دفعت بال credit card في mall shopping spree حوالي 5000 جنيه",
        "رحت H&M store واشتريت summer collection t-shirts و shorts و sandals",
        "اشتريت gaming console PlayStation 5 مع extra controller و three games",
        "جبت من Sephora makeup products foundation و lipstick و eyeshadow palette",
        "طلبت online من eBay vintage camera Nikon D850 مع lens kit",
        "دفعت installments شهرية على laptop three months بدون فوائد",
        "رحت electronics store واشتريت smart home devices Alexa و smart bulbs",
        "اشتريت من bookstore novel collection five books مع bookmark و tote bag",
        "جبت office supplies من Staples printer paper و pens و folders كتير",
        "طلبت من Amazon Prime delivery next day shipping على order كبير",
        "دفعت checkout في store ب gift card balance plus cash للباقي",
        "رحت outlet mall واشتريت discounted items من brands مختلفة",
        "اشتريت warranty extended على appliances ثلاجة و غسالة three years",
        "جبت premium quality headphones Sony WH-1000XM5 noise cancelling",
        "طلبت custom order من website personalized gifts مع engraving",
        "دفعت في showroom down payment على furniture set والباقي أقساط",
        "رحت department store واشتريت home decor items curtains و rugs و cushions",
        "اشتريت subscription box monthly delivery beauty products و skincare"
    ],
    "Transportation": [
        "دفعت Uber ride من البيت للمطار حوالي 250 جنيه مع surge pricing",
        "أخدت taxi للشغل الصبح ودفعت meter plus tip للdriver حوالي 80 جنيه",
        "ملأت tank بتاع السيارة full في gas station Shell حوالي 600 جنيه benzene",
        "دفعت parking fee في mall underground parking three hours بـ 45 جنيه",
        "رحت بال metro من downtown ل suburbs ودفعت fare و top up بتاع card",
        "أخدت bus للجامعة ودفعت monthly pass subscription بـ 200 جنيه",
        "دفعت toll fee على highway رايح المصيف two tolls بـ 50 جنيه",
        "استخدمت Careem للتوصيل من party late night ودفعت premium rate",
        "رحت service center وعملت car maintenance oil change و filter replacement",
        "دفعت mechanic للتصليح brake pads و battery replacement حوالي 1500 جنيه",
        "ملأت gasoline regular grade في station مع car wash combo deal",
        "أخدت ride share مع colleagues للشغل split fare بينا three people",
        "دفعت airport transfer service pickup من terminal مع luggage assistance",
        "رحت بال taxi cab downtown ودفعت flat rate plus tip good service",
        "استخدمت app للحجز rental car three days مع insurance coverage",
        "دفعت registration fees للعربية annual renewal في traffic department",
        "جددت insurance policy السيارة comprehensive coverage full year",
        "عملت checkup دوري للعربية inspection و emission test passed",
        "دفعت في valet parking restaurant entrance plus tip للvalet guy",
        "أخدت train للمدينة التانية first class ticket مع meal service",
        "استخدمت bike rental للتنزه downtown hourly rate بـ 30 جنيه",
        "دفعت car wash premium service interior cleaning مع wax و polish",
        "رحت tire shop واشتريت four new tires brand name مع alignment service",
        "دفعت scooter sharing app multiple trips في downtown area",
        "استخدمت airport parking long term five days ودفعت discounted rate"
    ],
    "Entertainment & Recreation": [
        "دفعت Netflix subscription monthly premium plan مع 4K streaming option",
        "اشتريت Spotify Premium family plan six accounts بـ 150 جنيه monthly",
        "رحت cinema واشتريت IMAX tickets مع popcorn و drinks combo large",
        "دفعت في PlayStation Store new game release FIFA 24 بـ 1200 جنيه",
        "اشتغلت gym membership annual subscription مع personal trainer sessions",
        "جبت Xbox Game Pass subscription three months مع access لل games library",
        "رحت concert امبارح VIP tickets مع meet and greet backstage pass",
        "دفعت في club entrance fee plus drinks minimum spend 500 جنيه",
        "اشترك في streaming service Disney Plus annual plan مع download option",
        "رحت amusement park مع العيلة all day pass plus fast track rides",
        "لعبت bowling مع friends three games plus shoe rental و food",
        "دفعت في pool hall hourly rate billiards table two hours",
        "اشتريت premium account LinkedIn subscription professional plan",
        "رحت theater واشتريت play tickets orchestra seats front row expensive",
        "دفعت annual membership في sports club tennis court access unlimited",
        "اشترك في fitness class package yoga sessions twenty classes",
        "رحت sports event football match stadium seats مع merchandise purchase",
        "دفعت في lounge access airport premium lounge food و drinks included",
        "استخدمت subscription benefits streaming multiple devices simultaneously",
        "رحت escape room experience group booking six people team building",
        "دفعت cover charge nightclub entrance fee plus coat check service",
        "اشتريت Steam games على sale summer discount three AAA titles",
        "رحت museum exhibition special tickets guided tour مع audio guide",
        "دفعت في karaoke room rental three hours private room unlimited songs",
        "اشترك في book club subscription monthly delivery new releases hardcover"
    ],
    "Healthcare & Medical": [
        "اشتريت medicine من pharmacy prescription drugs antibiotics course full",
        "دفعت consultation fee للdoctor specialist checkup follow up visit",
        "عملت lab tests blood work complete panel مع lipid profile و glucose",
        "رحت dentist النهاردة teeth cleaning مع fluoride treatment و X-rays",
        "دفعت في clinic dermatologist skin treatment acne prescription و cream",
        "عملت ultrasound scan imaging center abdominal مع radiologist report",
        "اشتريت medical supplies pharmacy blood pressure monitor digital",
        "دفعت insurance premium health coverage family plan annual payment",
        "رحت hospital للعلاج emergency room visit overnight observation",
        "عملت MRI scan diagnostic imaging knee injury مع contrast dye",
        "دفعت therapy session physiotherapy back pain treatment course",
        "اشتريت prescription glasses optical store progressive lenses anti-glare",
        "عملت annual physical complete checkup wellness visit preventive care",
        "دفعت في emergency room copay insurance coverage partial payment",
        "رحت specialist doctor cardiologist heart check ECG و stress test",
        "عملت vaccination shot flu vaccine annual plus tetanus booster",
        "دفعت medical bills hospital stay two nights surgery recovery",
        "اشتريت vitamins من store multivitamin supplements و omega 3 fish oil",
        "رحت clinic للمتابعة chronic condition medication refill monthly",
        "دفعت surgery costs procedure outpatient day surgery center",
        "عملت blood test laboratory glucose tolerance test fasting required",
        "اشتريت medical equipment home use nebulizer machine respiratory treatment",
        "دفعت physiotherapy treatment course ten sessions back rehabilitation",
        "رحت ophthalmologist eye exam prescription update contact lenses fitting",
        "عملت diagnostic tests allergy testing panel multiple allergens screening"
    ],
    "Utilities & Services": [
        "دفعت electricity bill الشهر ده high consumption summer AC usage heavy",
        "جددت internet subscription fiber optic 100 Mbps unlimited data plan",
        "دفعت mobile phone bill monthly installment device payment plus data",
        "اشترك في streaming service Netflix و Spotify bundle package deal",
        "دفعت WiFi router upgrade mesh system whole home coverage better signal",
        "جددت data package mobile unlimited calls و messages premium tier",
        "دفعت cable TV subscription sports channels package plus movie channels",
        "رحت plumber للتصليح leak repair kitchen sink مع parts replacement",
        "دفعت electrician fees wiring work circuit breaker installation safety check",
        "عملت AC maintenance service cleaning و gas refill summer season",
        "دفعت cleaning service deep clean whole house three bedroom apartment",
        "رحت laundry service dry cleaning suits مع express service same day",
        "دفعت utilities الشهرية electricity و water و gas combined bill",
        "جددت insurance policy home coverage comprehensive protection full value",
        "دفعت home security system monitoring monthly subscription alarm service",
        "اشترك في cloud storage service 2TB backup automatic sync devices",
        "رحت post office international shipping package overseas express delivery",
        "دفعت courier service same day delivery urgent document important",
        "عملت repairs للبيت painting work two rooms مع supplies included",
        "دفعت contractor renovation project bathroom remodel tiles و fixtures",
        "جددت subscription annual plan software license business use multiple users",
        "دفعت monthly bill water consumption و sewage charges combined invoice",
        "استخدمت premium service VIP treatment priority handling faster processing",
        "رحت notary office document attestation legal papers official stamping",
        "دفعت installation fees new appliance setup dishwasher connection plumbing"
    ],
    "Income": [
        "استلمت salary الشهر ده bank transfer direct deposit net pay after tax",
        "وصلني paycheck النهاردة biweekly payment regular wages gross amount",
        "دخلني freelance payment project completion milestone delivery final installment",
        "استلمت bonus من company annual performance review merit increase",
        "وصلني commission sales achievement target exceeded quarterly earnings",
        "دخلني dividend من stocks portfolio investment returns capital gains",
        "استلمت interest من bank savings account monthly accrual compound interest",
        "وصلني rental income property lease monthly payment tenant deposit",
        "دخلني side hustle income online business revenue multiple streams",
        "استلمت refund من taxes overpayment return government processing",
        "وصلني cashback rewards credit card points redemption statement credit",
        "دخلني reimbursement expense report company policy business travel",
        "استلمت transfer wire payment international transaction currency exchange",
        "وصلني scholarship grant award education funding tuition coverage full",
        "دخلني prize من competition winner announcement cash reward substantial",
        "استلمت gift money birthday celebration family contribution generous amount",
        "وصلني investment returns portfolio growth stock market gains realized",
        "دخلني capital gains sale proceeds asset liquidation profit margin high",
        "استلمت royalty payment intellectual property licensing agreement quarterly",
        "وصلني passive income rental property dividends automated recurring",
        "دخلني pension deposit retirement account monthly distribution fixed amount",
        "استلمت social security benefits government payment direct deposit regular",
        "وصلني consulting fee professional services contract work project based",
        "دخلني affiliate commission online marketing referral program earnings",
        "استلمت YouTube revenue monetization ad revenue monthly payout threshold"
    ]
}

ARABIC_COUNTRIES = ["Egypt", "Saudi Arabia", "UAE", "Jordan", "Morocco"]

CURRENCIES = {
    "Egypt": "EGP",
    "Saudi Arabia": "SAR", 
    "UAE": "AED",
    "Jordan": "JOD",
    "Morocco": "MAD"
}

CATEGORY_WEIGHTS = {
    "Food & Dining": 0.1428,
    "Shopping & Retail": 0.1428,
    "Transportation": 0.1428,
    "Utilities & Services": 0.1428,
    "Entertainment & Recreation": 0.1428,
    "Healthcare & Medical": 0.1428,
    "Income": 0.1432
}

def generate_codeswitched_dataset(num_records=50000):
    """Generate fully code-switched dataset with longer sentences"""
    
    print(f"Generating {num_records:,} code-switched transactions...")
    
    transactions = []
    categories = list(CATEGORY_WEIGHTS.keys())
    category_probs = list(CATEGORY_WEIGHTS.values())
    
    for i in range(num_records):
        category = random.choices(categories, weights=category_probs, k=1)[0]
        description = random.choice(CODE_SWITCHED_TEMPLATES[category])
        country = random.choice(ARABIC_COUNTRIES)
        currency = CURRENCIES[country]
        
        transactions.append({
            "transaction_description": description,
            "category": category,
            "country": country,
            "currency": currency
        })
        
        if (i + 1) % 10000 == 0:
            print(f"  Generated {i+1:,} records ({(i+1)/num_records*100:.0f}%)")
    
    df = pd.DataFrame(transactions)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

def print_stats(df):
    """Print dataset statistics"""
    print(f"\nDataset Statistics:")
    print(f"  Total Records: {len(df):,}")
    print(f"\n  Category Distribution:")
    for cat, count in df['category'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"    {cat:30s}: {count:6,} ({pct:5.2f}%)")
    
    print(f"\n  Country Distribution:")
    for country, count in df['country'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"    {country:15s}: {count:6,} ({pct:5.2f}%)")
    
    # Sentence length statistics
    df['length'] = df['transaction_description'].str.len()
    print(f"\n  Sentence Length:")
    print(f"    Average: {df['length'].mean():.0f} characters")
    print(f"    Minimum: {df['length'].min()} characters")
    print(f"    Maximum: {df['length'].max()} characters")

if __name__ == "__main__":
    df = generate_codeswitched_dataset(num_records=50000)
    
    print_stats(df)
    
    output_path = "data/raw/codeswitched_50k.csv"
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\nDataset saved to: {output_path}")
    
    print(f"\nSample Records:")
    print(df.head(10)[['transaction_description', 'category']].to_string(index=False))
    
    print(f"\nFile size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
