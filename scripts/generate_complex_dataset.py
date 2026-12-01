"""
Generate Complex 100K Code-Switched Dataset
- Increased complexity with ambiguous transactions
- Noise and typos
- Similar patterns across categories
- Realistic imbalance
"""

import pandas as pd
import random
import os

# More complex templates with overlapping patterns and ambiguity
COMPLEX_TEMPLATES = {
    "Food & Dining": [
        # Clear food transactions
        "دفعت في McDonald's امبارح وجبة كاملة مع extra fries و large drink",
        "اشتريت من Carrefour مشتريات grocery كبيرة vegetables و meat و dairy products",
        "طلبت delivery من KFC family bucket مع coleslaw و garlic bread و pepsi",
        "رحت Starbucks الصبح واشتريت venti cappuccino مع blueberry muffin",
        # Ambiguous - could be shopping or food
        "دفعت في supermarket حوالي 500 جنيه على items مختلفة",
        "اشتريت products من store كتيرة household و food",
        "جبت حاجات من المحل امبارح payment بالكاش",
        # With typos and noise
        "دفعتت فلوس ل Pizza Hutt ديلفري امس بليل",
        "اشتريت fod items من markeet مع frends",
    ],
    "Shopping & Retail": [
        # Clear shopping
        "اشتريت laptop جديد Dell Inspiron 15 من Amazon مع 16GB RAM و 512GB SSD",
        "جبت Nike running shoes من online store مع discount code و free shipping",
        "دفعت في Zara على winter collection clothes جديدة pants و jackets",
        # Ambiguous - electronics or household
        "اشتريت items من Best Buy على sale حاجات electronic",
        "دفعت في store على products متنوعة household و personal",
        "جبت stuff من mall shopping spree حاجات كتير",
        # With typos
        "اشتريتت mobile phne جديد Samung Galxy من shop",
        "دفعت في shopp على cloths و accesorries",
    ],
    "Transportation": [
        # Clear transportation
        "دفعت Uber ride من البيت للمطار الصبح حوالي 300 جنيه مع traffic",
        "ملأت tank السيارة full في Shell station benzene 95 حوالي 650 جنيه",
        "دفعت parking fee في mall underground three hours بـ 50 جنيه",
        # Ambiguous - service or transport
        "دفعت فلوس على maintenance للعربية service و oil change",
        "دفعت fee على حاجة related لل car و transport",
        "جددت subscription شهري للtransport و rides",
        # With typos
        "دفعتت Careem ride للshop مع surje pricing",
        "ملأتت benzin من staion امبارح",
    ],
    "Entertainment & Recreation": [
        # Clear entertainment
        "دفعت Netflix subscription monthly premium plan مع 4K streaming و download",
        "اشتريت PlayStation 5 game new release FIFA 24 من PS Store",
        "رحت cinema واشتريت IMAX tickets مع popcorn combo و drinks",
        # Ambiguous - could be utilities or entertainment
        "دفعت subscription monthly على service streaming content",
        "جددت membership سنوي في platform online",
        "اشتريت access لل content و services",
        # With typos
        "دفعتت Spotify premiun subscriptin للموسيقى",
        "رحتت gym و دفعت fees للmembrship",
    ],
    "Healthcare & Medical": [
        # Clear medical
        "دفعت consultation fee للdoctor specialist checkup و prescription drugs",
        "اشتريت medicine من pharmacy antibiotics course و painkillers",
        "عملت lab tests blood work complete panel و X-rays و ultrasound",
        # Ambiguous - health or shopping
        "اشتريت products من pharmacy health و personal care items",
        "دفعت على services medical و health related stuff",
        "جبت items من store health supplements و vitamins",
        # With typos
        "دفعتت للدكتور fees للchekup و precription",
        "اشتريتت medicin من farmacy امبارح",
    ],
    "Utilities & Services": [
        # Clear utilities
        "دفعت electricity bill الشهر ده high consumption AC usage summer",
        "جددت internet subscription fiber 200 Mbps unlimited data monthly",
        "دفعت mobile phone bill monthly مع device installment و data package",
        # Ambiguous - could overlap with entertainment
        "دفعت subscription monthly لل service provider",
        "جددت plan سنوي على services و utilities",
        "دفعت bills متعددة على services مختلفة",
        # With typos
        "دفعتت electricty bil للشهر مع watter",
        "جددتت intrnet و mobile pln",
    ],
    "Income": [
        # Clear income
        "استلمت salary الشهر ده bank transfer direct deposit net amount بعد tax",
        "وصلني freelance payment project completion milestone full amount",
        "دخلني bonus من company annual performance review merit increase",
        # Ambiguous - refund or income
        "وصلني transfer amount من source مختلف",
        "استلمت payment على حاجة transaction deposit",
        "دخلني funds من different source و account",
        # With typos
        "استلمتت salry الشهر directt depositt",
        "وصلني paycheck biweekly paymnt",
    ]
}

# Add more variation - generic ambiguous templates
AMBIGUOUS_TEMPLATES = [
    "دفعت amount على transaction من account",
    "اشتريت items متنوعة من different places",
    "دفعت payment على services و products",
    "جبت stuff من store و online",
    "دفعت fees على subscription و membership",
    "استلمت transfer من source مختلف",
    "دفعت bill للشهر على services",
    "اشتريت products من providers متعددة",
]

ARABIC_COUNTRIES = ["Egypt", "Saudi Arabia", "UAE", "Jordan", "Morocco"]

CURRENCIES = {
    "Egypt": "EGP",
    "Saudi Arabia": "SAR",
    "UAE": "AED",
    "Jordan": "JOD",
    "Morocco": "MAD"
}

# Realistic imbalance
CATEGORY_WEIGHTS = {
    "Food & Dining": 0.28,
    "Shopping & Retail": 0.22,
    "Transportation": 0.16,
    "Utilities & Services": 0.14,
    "Entertainment & Recreation": 0.11,
    "Healthcare & Medical": 0.06,
    "Income": 0.03
}

def add_noise(text, noise_prob=0.1):
    """Add typos and variations"""
    if random.random() > noise_prob:
        return text
    
    # Common typos
    typos = {
        'و': 'وو', 'من': 'mn', 'في': 'fi', 'على': 'ala',
        'the': 'teh', 'payment': 'payemnt', 'store': 'stor',
        'subscription': 'subscriptin', 'service': 'servce'
    }
    
    for word, typo in typos.items():
        if word in text and random.random() < 0.3:
            text = text.replace(word, typo, 1)
    
    return text

def generate_complex_dataset(num_records=100000):
    """Generate complex dataset with ambiguity and imbalance"""
    
    print(f"Generating {num_records:,} complex transactions...")
    print("Adding ambiguity, noise, and realistic imbalance...\n")
    
    transactions = []
    categories = list(CATEGORY_WEIGHTS.keys())
    category_probs = list(CATEGORY_WEIGHTS.values())
    
    for i in range(num_records):
        category = random.choices(categories, weights=category_probs, k=1)[0]
        
        # 80% category-specific, 20% ambiguous
        if random.random() < 0.8:
            description = random.choice(COMPLEX_TEMPLATES[category])
        else:
            # Use ambiguous template (harder to classify)
            description = random.choice(AMBIGUOUS_TEMPLATES)
        
        # Add noise (typos, variations)
        description = add_noise(description, noise_prob=0.15)
        
        country = random.choice(ARABIC_COUNTRIES)
        currency = CURRENCIES[country]
        
        transactions.append({
            "transaction_description": description,
            "category": category,
            "country": country,
            "currency": currency
        })
        
        if (i + 1) % 20000 == 0:
            print(f"  Generated {i+1:,} records ({(i+1)/num_records*100:.0f}%)")
    
    df = pd.DataFrame(transactions)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

def print_stats(df):
    """Print dataset statistics"""
    print(f"\n{'='*70}")
    print("DATASET STATISTICS")
    print(f"{'='*70}")
    
    print(f"\nTotal Records: {len(df):,}")
    
    print(f"\nCategory Distribution (Imbalanced):")
    for cat, count in df['category'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"  {cat:30s}: {count:7,} ({pct:5.2f}%)")
    
    print(f"\nCountry Distribution:")
    for country, count in df['country'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"  {country:15s}: {count:7,} ({pct:5.2f}%)")
    
    # Complexity indicators
    df['length'] = df['transaction_description'].str.len()
    print(f"\nSentence Complexity:")
    print(f"  Average length: {df['length'].mean():.0f} characters")
    print(f"  Min length: {df['length'].min()} characters")
    print(f"  Max length: {df['length'].max()} characters")
    
    # Noise detection
    noise_indicators = df['transaction_description'].str.contains('teh|mn|fi|ala|payemnt', regex=True).sum()
    print(f"\nNoise & Typos: ~{noise_indicators:,} records ({noise_indicators/len(df)*100:.1f}%)")
    
    print(f"\n{'='*70}")

if __name__ == "__main__":
    # Generate 100K complex dataset
    df = generate_complex_dataset(num_records=100000)
    
    print_stats(df)
    
    # Save
    output_path = "data/raw/complex_codeswitched_100k.csv"
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    print(f"\nDataset saved: {output_path}")
    print(f"File size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
    
    # Sample
    print(f"\n{'='*70}")
    print("SAMPLE RECORDS")
    print(f"{'='*70}")
    print(df.head(15)[['transaction_description', 'category']].to_string(index=False))
    
    print(f"\n{'='*70}")
    print("COMPLEXITY FEATURES")
    print(f"{'='*70}")
    print("- Ambiguous templates (20% of data)")
    print("- Noise and typos (15% probability)")
    print("- Overlapping patterns across categories")
    print("- Realistic imbalance (Food 28%, Income 3%)")
    print("- 100K records for better model evaluation")
    print(f"{'='*70}")
