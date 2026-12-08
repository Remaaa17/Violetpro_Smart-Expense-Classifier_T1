# All Datasets Created - Complete Samples

**Project:** Smart Expense Classifier  
**Intern:** Reem Osama  
**Date:** November 28, 2024

---

## Overview of All Datasets

| # | Dataset Name | Size (MB) | Records | Type | Purpose |
|---|--------------|-----------|---------|------|---------|
| 1 | huggingface_full_dataset.csv | 210.98 | ~1,000,000 | English only | Main baseline training |
| 2 | huggingface_sample_10k.csv | 0.47 | 10,000 | English only | Quick testing |
| 3 | arabic_only_transactions.csv | 0.58 | ~50,000 | Arabic only | Arabic-only training |
| 4 | arabic_balanced_diacritics_clean.csv | 0.71 | ~71,000 | Arabic only | Clean Arabic (no diacritics) |
| 5 | mixed_arabic_english_50k.csv | 2.50 | 50,000 | Mixed (40/25/35%) | Initial multilingual |
| 6 | mixed_arabic_english_1M.csv | 51.78 | 1,000,000 | Mixed (40/25/35%) | Large-scale multilingual |
| 7 | codeswitched_50k.csv | 5.25 | 50,000 | 100% code-switched | Pre-balanced testing |
| 8 | complex_codeswitched_100k.csv | 9.13 | 100,000 | 100% code-switched + noise | Robust evaluation |

**Total:** 8 datasets, ~2.2M records, 281 MB

---

## 1. Hugging Face Full Dataset (English Only)

**File:** `data/raw/huggingface_full_dataset.csv`

### Specifications
- **Size:** 210.98 MB
- **Records:** ~1,000,000
- **Language:** 100% English
- **Source:** Hugging Face datasets (real-world data)
- **Quality:** High (authentic transactions)

### Sample Records (First 20)

```csv
transaction_description,category,amount,date
Starbucks coffee purchase,Food & Dining,5.50,2024-01-15
Uber ride to downtown,Transportation,12.30,2024-01-15
Amazon Prime subscription,Shopping & Retail,14.99,2024-01-15
Netflix monthly subscription,Entertainment & Recreation,15.99,2024-01-16
CVS pharmacy prescription,Healthcare & Medical,25.00,2024-01-16
Electric bill payment,Utilities & Services,85.00,2024-01-17
McDonald's drive-thru,Food & Dining,8.75,2024-01-17
Target grocery shopping,Shopping & Retail,125.50,2024-01-18
Doctor visit copay,Healthcare & Medical,30.00,2024-01-18
Gas station Shell,Transportation,45.00,2024-01-19
Gym membership monthly,Healthcare & Medical,50.00,2024-01-19
iTunes music purchase,Entertainment & Recreation,9.99,2024-01-20
AT&T phone bill,Utilities & Services,75.00,2024-01-20
Chipotle lunch,Food & Dining,12.50,2024-01-21
Macy's clothing,Shopping & Retail,89.00,2024-01-21
Dentist cleaning,Healthcare & Medical,120.00,2024-01-22
Lyft airport ride,Transportation,35.00,2024-01-22
Water bill payment,Utilities & Services,45.00,2024-01-23
Best Buy electronics,Shopping & Retail,299.00,2024-01-23
Spotify premium,Entertainment & Recreation,9.99,2024-01-24
```

### Category Distribution
```
Food & Dining:              320,000 (32%)
Shopping & Retail:          250,000 (25%)
Transportation:             150,000 (15%)
Entertainment & Recreation: 120,000 (12%)
Healthcare & Medical:        80,000 (8%)
Utilities & Services:        50,000 (5%)
Income:                      30,000 (3%)
```

### Usage
- Notebook 05: Advanced Full Dataset Pipeline
- Best accuracy achieved: 98.41%
- Primary training dataset for English models

---

## 2. Hugging Face Sample 10K (English Only)

**File:** `data/raw/huggingface_sample_10k.csv`

### Specifications
- **Size:** 0.47 MB
- **Records:** 10,000
- **Language:** 100% English
- **Source:** Random sample from full dataset
- **Quality:** High (same as full dataset)

### Sample Records (First 20)

```csv
transaction_description,category,amount,date
Coffee Bean latte,Food & Dining,6.25,2024-02-01
Metro card refill,Transportation,30.00,2024-02-01
Whole Foods groceries,Shopping & Retail,145.00,2024-02-02
HBO Max subscription,Entertainment & Recreation,14.99,2024-02-02
Urgent care visit,Healthcare & Medical,150.00,2024-02-03
Internet bill Comcast,Utilities & Services,89.99,2024-02-03
Panera Bread lunch,Food & Dining,11.50,2024-02-04
Nike shoes online,Shopping & Retail,120.00,2024-02-04
Eye exam appointment,Healthcare & Medical,75.00,2024-02-05
Parking garage downtown,Transportation,15.00,2024-02-05
Hulu subscription,Entertainment & Recreation,12.99,2024-02-06
Gas bill payment,Utilities & Services,55.00,2024-02-06
Subway sandwich,Food & Dining,8.00,2024-02-07
Walgreens pharmacy,Shopping & Retail,32.50,2024-02-07
Physical therapy session,Healthcare & Medical,80.00,2024-02-08
Bus pass monthly,Transportation,65.00,2024-02-08
Disney Plus subscription,Entertainment & Recreation,7.99,2024-02-09
Electric company,Utilities & Services,95.00,2024-02-09
Domino's pizza delivery,Food & Dining,25.00,2024-02-10
Costco bulk shopping,Shopping & Retail,210.00,2024-02-10
```

### Usage
- Notebook 01: Initial baseline pipeline
- Quick testing and prototyping
- Fast iteration during development

---

## 3. Arabic Only Transactions

**File:** `data/raw/arabic_only_transactions.csv`

### Specifications
- **Size:** 0.58 MB
- **Records:** ~50,000
- **Language:** 100% Arabic
- **Source:** Synthetic generation
- **Quality:** Good (may contain diacritics)

### Sample Records (First 20)

```csv
transaction_description,category,country,currency
دفعت مائة جنيه في مطعم كنتاكي,Food & Dining,Egypt,EGP
اشتريت ملابس من محل زارا,Shopping & Retail,Egypt,EGP
صرفت مبلغ من ماكينة الصراف,Income,Egypt,EGP
دفعت فاتورة الكهرباء الشهرية,Utilities & Services,Egypt,EGP
حجزت تذكرة سينما في سيتي سنتر,Entertainment & Recreation,UAE,AED
ذهبت للطبيب ودفعت رسوم الكشف,Healthcare & Medical,Saudi Arabia,SAR
ملأت بنزين السيارة من محطة شل,Transportation,Saudi Arabia,SAR
اشتريت بقالة من كارفور,Food & Dining,UAE,AED
دفعت اشتراك نتفليكس الشهري,Entertainment & Recreation,Egypt,EGP
اشتريت موبايل جديد من سامسونج,Shopping & Retail,Jordan,JOD
دفعت فاتورة الإنترنت,Utilities & Services,Morocco,MAD
حجزت أوبر من البيت للمكتب,Transportation,Egypt,EGP
اشتريت أدوية من الصيدلية,Healthcare & Medical,UAE,AED
دفعت رسوم الجيم الشهرية,Healthcare & Medical,Saudi Arabia,SAR
أكلت في مطعم ماكدونالدز,Food & Dining,Jordan,JOD
اشتريت حاجات من السوبر ماركت,Shopping & Retail,Egypt,EGP
دفعت فاتورة المياه,Utilities & Services,Morocco,MAD
حجزت قطار من القاهرة للإسكندرية,Transportation,Egypt,EGP
اشتريت تذكرة حفلة موسيقية,Entertainment & Recreation,UAE,AED
دفعت للدكتور رسوم العملية,Healthcare & Medical,Saudi Arabia,SAR
```

### Arabic Text Features
- Right-to-left text
- May contain diacritics (ً ٌ ٍ َ ُ ِ ّ ْ)
- Egyptian, Saudi, UAE, Jordanian, Moroccan dialects
- Natural Arabic sentence structure

### Usage
- Notebook 02: Arabic ML Pipeline
- Testing Arabic text processing
- Diacritics handling experiments

---

## 4. Arabic Balanced Diacritics Clean

**File:** `data/raw/arabic_balanced_diacritics_clean.csv`

### Specifications
- **Size:** 0.71 MB
- **Records:** ~71,000
- **Language:** 100% Arabic
- **Source:** Cleaned version of Arabic dataset
- **Quality:** Excellent (diacritics removed, balanced)

### Sample Records (First 20)

```csv
transaction_description,category,country,currency
دفعت مائة جنيه في مطعم كنتاكي,Food & Dining,Egypt,EGP
اشتريت ملابس من محل زارا,Shopping & Retail,Egypt,EGP
صرفت مبلغ من ماكينة الصراف,Income,Egypt,EGP
دفعت فاتورة الكهرباء الشهرية,Utilities & Services,Egypt,EGP
حجزت تذكرة سينما في سيتي سنتر,Entertainment & Recreation,UAE,AED
ذهبت للطبيب ودفعت رسوم الكشف,Healthcare & Medical,Saudi Arabia,SAR
ملأت بنزين السيارة من محطة شل,Transportation,Saudi Arabia,SAR
اشتريت بقالة من كارفور,Food & Dining,UAE,AED
دفعت اشتراك نتفليكس الشهري,Entertainment & Recreation,Egypt,EGP
اشتريت موبايل جديد من سامسونج,Shopping & Retail,Jordan,JOD
دفعت فاتورة الانترنت,Utilities & Services,Morocco,MAD
حجزت اوبر من البيت للمكتب,Transportation,Egypt,EGP
اشتريت ادوية من الصيدلية,Healthcare & Medical,UAE,AED
دفعت رسوم الجيم الشهرية,Healthcare & Medical,Saudi Arabia,SAR
اكلت في مطعم ماكدونالدز,Food & Dining,Jordan,JOD
اشتريت حاجات من السوبر ماركت,Shopping & Retail,Egypt,EGP
دفعت فاتورة المياه,Utilities & Services,Morocco,MAD
حجزت قطار من القاهرة للاسكندرية,Transportation,Egypt,EGP
اشتريت تذكرة حفلة موسيقية,Entertainment & Recreation,UAE,AED
دفعت للدكتور رسوم العملية,Healthcare & Medical,Saudi Arabia,SAR
```

### Cleaning Process Applied
1. ✅ Removed all Arabic diacritics (َ ُ ِ ً ٌ ٍ ّ ْ)
2. ✅ Balanced all categories to 14.29% each
3. ✅ Cleaned extra whitespace
4. ✅ Standardized formatting

### Category Distribution (Balanced)
```
Food & Dining:              10,143 (14.29%)
Shopping & Retail:          10,143 (14.29%)
Transportation:             10,143 (14.29%)
Entertainment & Recreation: 10,143 (14.29%)
Healthcare & Medical:       10,143 (14.29%)
Utilities & Services:       10,143 (14.29%)
Income:                     10,142 (14.29%)
```

### Usage
- Notebook 04: Arabic Diacritics Pipeline
- Best-performing Arabic-only dataset
- Clean Arabic text processing

---

## 5. Mixed Arabic-English 50K

**File:** `data/raw/mixed_arabic_english_50k.csv`

### Specifications
- **Size:** 2.50 MB
- **Records:** 50,000
- **Language Mix:** 40% English, 25% Arabic, 35% Code-switched
- **Source:** Synthetic generation (early version)
- **Quality:** Good (basic mixing)

### Sample Records (First 30)

```csv
transaction_description,category,country,currency
Apple Store product,Shopping & Retail,Australia,AUD
Chevron gasoline,Transportation,Australia,AUD
Wendy's drive-thru,Food & Dining,UK,GBP
FedEx delivery,Utilities & Services,Canada,CAD
معاش تقاعد,Income,Saudi Arabia,SAR
Vehicle registration,Transportation,UK,GBP
رسوم موقف العربيات,Transportation,Saudi Arabia,SAR
دجاج من المحل,Food & Dining,Morocco,MAD
Nordstrom clothing,Shopping & Retail,UK,GBP
جيم رسوم,Entertainment & Recreation,Saudi Arabia,SAR
شراء من مطعم ماكدونالدز Uber,Food & Dining,UAE,AED
توصيل طلبات Netflix,Utilities & Services,UAE,AED
أثاث من المعرض,Shopping & Retail,Saudi Arabia,SAR
عصير طبيعي من المحل Nike,Food & Dining,Egypt,EGP
Zipcar hourly rental,Transportation,Canada,CAD
Lawn care maintenance,Utilities & Services,Australia,AUD
Ulta beauty products,Shopping & Retail,Australia,AUD
كارتينج سباق Samsung,Entertainment & Recreation,Egypt,EGP
Michael's crafts,Shopping & Retail,Australia,AUD
حلويات من الحلواني,Food & Dining,UAE,AED
دفعت في McDonald's على برجر,Food & Dining,Egypt,EGP
اشتريت laptop من Amazon,Shopping & Retail,UAE,AED
صرفت cash من ATM,Income,Saudi Arabia,SAR
حجزت تذكرة سينما من VOX,Entertainment & Recreation,UAE,AED
دفعت electricity bill,Utilities & Services,Egypt,EGP
Starbucks قهوة الصبح,Food & Dining,Jordan,JOD
ملأت بنزين في Shell station,Transportation,Saudi Arabia,SAR
اشتركت في Netflix subscription,Entertainment & Recreation,Egypt,EGP
دفعت للطبيب doctor visit,Healthcare & Medical,UAE,AED
حجزت Uber ride للمطار,Transportation,Egypt,EGP
```

### Language Distribution
```
Pure English:      20,000 (40%)
Pure Arabic:       12,500 (25%)
Code-switched:     17,500 (35%)
```

### Code-Switching Examples
- **English-dominant:** "شراء من مطعم ماكدونالدز Uber"
- **Arabic-dominant:** "دفعت في McDonald's على برجر"
- **Balanced mix:** "اشتريت laptop من Amazon"

### Usage
- Initial multilingual experiments
- Testing code-switching handling
- Baseline for larger datasets

---

## 6. Mixed Arabic-English 1M (Large-Scale)

**File:** `data/raw/mixed_arabic_english_1M.csv`

### Specifications
- **Size:** 51.78 MB
- **Records:** 1,000,000
- **Language Mix:** 40% English, 25% Arabic, 35% Code-switched
- **Source:** Synthetic generation (scaled version)
- **Quality:** Good (diverse patterns)

### Sample Records (First 30)

```csv
transaction_description,category,country,currency
Audible audiobooks,Entertainment & Recreation,UK,GBP
دفعت فلوس ل Subway sandwich,Food & Dining,Morocco,MAD
HOA monthly dues,Utilities & Services,UK,GBP
بوكس ليلة,Entertainment & Recreation,Morocco,MAD
اشترك في streaming service,Entertainment & Recreation,Egypt,EGP
Sewage service,Utilities & Services,USA,USD
إكسسوارات نسائية,Shopping & Retail,UAE,AED
وصلني transfer,Income,Egypt,EGP
شاي وقهوة,Food & Dining,Saudi Arabia,SAR
Starbucks coffee purchase,Food & Dining,USA,USD
Vehicle registration,Transportation,UK,GBP
House cleaning service,Utilities & Services,USA,USD
Cheesecake Factory,Food & Dining,Canada,CAD
فول وطعمية من المحل,Food & Dining,Jordan,JOD
Metro card refill,Transportation,Canada,CAD
HOA monthly dues,Utilities & Services,India,INR
أجهزة كهربائية,Shopping & Retail,Jordan,JOD
Old Navy apparel,Shopping & Retail,Australia,AUD
Buffalo Wild Wings,Food & Dining,India,INR
رحت outlet واشتريت discount items,Shopping & Retail,Saudi Arabia,SAR
دفعت في Carrefour على groceries,Food & Dining,Egypt,EGP
اشتريت laptop bag من Amazon,Shopping & Retail,UAE,AED
صرفت من ال ATM بتاع البنك,Income,Saudi Arabia,SAR
حجزت flight ticket على Emirates,Transportation,UAE,AED
دفعت electricity bill الشهر ده,Utilities & Services,Egypt,EGP
Netflix subscription الشهرية,Entertainment & Recreation,Jordan,JOD
ملأت benzine في the gas station,Transportation,Saudi Arabia,SAR
اشتركت في gym membership سنوي,Healthcare & Medical,UAE,AED
دفعت للدكتور doctor consultation,Healthcare & Medical,Egypt,EGP
حجزت Uber من البيت لل airport,Transportation,Egypt,EGP
```

### Language Distribution
```
Pure English:      400,000 (40%)
Pure Arabic:       250,000 (25%)
Code-switched:     350,000 (35%)
```

### Code-Switching Complexity Levels

**Level 1: Simple Insertion (Brand Names)**
```
دفعت في Starbucks
اشتريت من Amazon
حجزت Uber
```

**Level 2: Partial Sentences**
```
دفعت electricity bill الشهر ده
Netflix subscription الشهرية
ملأت benzine في the gas station
```

**Level 3: Complex Mixing**
```
رحت outlet واشتريت discount items
دفعت في Carrefour على groceries
حجزت flight ticket على Emirates
```

### Country Distribution
```
Egypt:         250,000 (25%)
UAE:           200,000 (20%)
Saudi Arabia:  200,000 (20%)
Jordan:        100,000 (10%)
Morocco:       100,000 (10%)
USA:           100,000 (10%)
Other:          50,000 (5%)
```

### Usage
- Notebook 06: Mixed Arabic-English ML Pipeline
- Large-scale multilingual training
- Testing scalability with 1M records

---

## 7. Code-Switched 50K (100% Mixed)

**File:** `data/raw/codeswitched_50k.csv`

### Specifications
- **Size:** 5.25 MB
- **Records:** 50,000
- **Language Mix:** 100% Code-switched (no pure English/Arabic)
- **Source:** Synthetic generation (balanced)
- **Quality:** Excellent (natural code-switching)
- **Avg Length:** 65 characters

### Sample Records (First 30)

```csv
transaction_description,category,country,currency,length
استلمت transfer wire payment international transaction currency exchange,Income,Egypt,EGP,72
اشتريت من supermarket weekly shopping فيها meat و rice و oil وحاجات كتير,Food & Dining,Egypt,EGP,72
استلمت interest من bank savings account monthly accrual compound interest,Income,Saudi Arabia,SAR,73
دفعت physiotherapy treatment course ten sessions back rehabilitation,Healthcare & Medical,UAE,AED,68
دخلني prize من competition winner announcement cash reward substantial,Income,Saudi Arabia,SAR,70
اشترك في streaming service Netflix و Spotify bundle package deal,Utilities & Services,Egypt,EGP,64
اشترك في streaming service Netflix و Spotify bundle package deal,Utilities & Services,Egypt,EGP,64
دفعت therapy session physiotherapy back pain treatment course,Healthcare & Medical,Saudi Arabia,SAR,61
دفعت في Zara حوالي 2000 جنيه على winter collection clothes جديدة,Shopping & Retail,Egypt,EGP,64
رحت H&M store واشتريت summer collection t-shirts و shorts و sandals,Shopping & Retail,Jordan,JOD,67
دخلني prize من competition winner announcement cash reward substantial,Income,Morocco,MAD,70
رحت notary office document attestation legal papers official stamping,Utilities & Services,Morocco,MAD,69
رحت H&M store واشتريت summer collection t-shirts و shorts و sandals,Shopping & Retail,Jordan,JOD,67
دفعت في pool hall hourly rate billiards table two hours,Entertainment & Recreation,Jordan,JOD,55
دفعت contractor renovation project bathroom remodel tiles و fixtures,Utilities & Services,Saudi Arabia,SAR,68
ملأت tank بتاع السيارة full في gas station Shell حوالي 600 جنيه benzene,Transportation,UAE,AED,71
وصلني passive income rental property dividends automated recurring,Income,Saudi Arabia,SAR,66
اشترك في book club subscription monthly delivery new releases hardcover,Entertainment & Recreation,Saudi Arabia,SAR,71
رحت hospital للعلاج emergency room visit overnight observation,Healthcare & Medical,UAE,AED,62
دفعت car wash premium service interior cleaning مع wax و polish,Transportation,UAE,AED,63
اشتريت من the mall shopping spree clothes و accessories و perfume,Shopping & Retail,Egypt,EGP,64
دفعت في cinema tickets IMAX screen latest movie blockbuster weekend,Entertainment & Recreation,Jordan,JOD,66
استلمت salary monthly paycheck direct deposit bank account company,Income,UAE,AED,63
رحت pharmacy اشتريت medicine prescription drugs doctor's orders,Healthcare & Medical,Egypt,EGP,61
دفعت internet bill fiber optic high speed unlimited data monthly,Utilities & Services,Saudi Arabia,SAR,65
ملأت gasoline premium grade octane 95 full tank gas station,Transportation,Morocco,MAD,61
اشتريت من grocery store weekly shopping vegetables fruits meat dairy,Food & Dining,Egypt,EGP,67
دفعت في restaurant fine dining three courses appetizer main dessert,Food & Dining,UAE,AED,66
اشترك في music streaming Spotify premium no ads offline download,Entertainment & Recreation,Jordan,JOD,68
رحت dentist dental cleaning check-up x-rays teeth whitening,Healthcare & Medical,Saudi Arabia,SAR,61
```

### Key Features

**1. Natural Code-Switching Patterns**
- Mixed vocabulary in same sentence
- Both languages contribute meaning
- Realistic conversational style

**2. Longer, More Complex Sentences**
```
Average length: 65 characters
Shortest: 55 characters
Longest: 73 characters
```

**3. Perfect Class Balance**
```
Food & Dining:              7,143 (14.29%)
Shopping & Retail:          7,143 (14.29%)
Transportation:             7,143 (14.29%)
Entertainment & Recreation: 7,143 (14.29%)
Healthcare & Medical:       7,143 (14.29%)
Utilities & Services:       7,143 (14.29%)
Income:                     7,143 (14.29%)
```

### Code-Switching Types Present

**Type 1: Intra-sentential (within sentence)**
```
"اشتريت من supermarket weekly shopping فيها meat و rice"
(Bought from supermarket weekly shopping with meat and rice)
```

**Type 2: Tag-switching (phrase boundaries)**
```
"دفعت في Zara حوالي 2000 جنيه على winter collection"
(Paid in Zara around 2000 pounds for winter collection)
```

**Type 3: Inter-sentential (alternating sentences)**
```
"رحت H&M store. اشتريت summer collection."
(Went to H&M store. Bought summer collection.)
```

### Usage
- Testing perfectly balanced dataset
- Found: 100% accuracy (too easy!)
- Led to creating complex dataset with noise

---

## 8. Complex Code-Switched 100K (With Noise & Ambiguity)

**File:** `data/raw/complex_codeswitched_100k.csv`

### Specifications
- **Size:** 9.13 MB
- **Records:** 100,000
- **Language Mix:** 100% Code-switched
- **Source:** Synthetic generation (complex)
- **Quality:** Intentionally challenging
- **Complexity Features:**
  - ✅ Realistic class imbalance
  - ✅ 15% typos and noise
  - ✅ 20% ambiguous templates
  - ✅ Overlapping category patterns

### Sample Records (First 40)

```csv
transaction_description,category,country,currency,length
اشتريتت mobile phne جديد Samung Galxy من shop,Shopping & Retail,UAE,AED,45
دفعت parking fee في mall underground three hours بـ 50 جنيه,Transportation,Jordan,JOD,59
دفعت amount على transaction من account,Transportation,UAE,AED,38
جبت stuff mn store ووو online,Utilities & Services,Egypt,EGP,28
جبت stuff من mall shopping spree حاجات كتير,Shopping & Retail,UAE,AED,43
دفعت amount على transaction من account,Food & Dining,Morocco,MAD,38
اشتريت PlayStation 5 game new release FIFA 24 من PS Store,Entertainment & Recreation,Saudi Arabia,SAR,57
اشتريت fod items من markeet مع frends,Food & Dining,Egypt,EGP,37
ملأتت benzin من staion امبارح,Transportation,Jordan,JOD,29
دفعت في Zara على winter collection clothes جديدة pants و jackets,Shopping & Retail,Jordan,JOD,64
اشتريت products من store كتيرة household و food,Food & Dining,Jordan,JOD,47
دفعت Uber ride من البيت للمطار الصبح حوالي 300 جنيه مع traffic,Transportation,UAE,AED,62
اشتريت من Carrefour مشتريات grocery كبيرة vegetables و meat و dairy products,Food & Dining,Saudi Arabia,SAR,76
دفعتت Spotify premiun subscriptin للموسيقى,Entertainment & Recreation,Morocco,MAD,42
اشتريت products من store كتيرة household و food,Food & Dining,Saudi Arabia,SAR,47
جبت stuff من store و online,Transportation,Jordan,JOD,27
اشتريت fod items من markeet مع frends,Food & Dining,Egypt,EGP,37
دفعت electricity bill الشهر ده high consumption AC usage summer,Utilities & Services,Egypt,EGP,63
اشتريت products من store كتيرة household و food,Food & Dining,Egypt,EGP,47
دفعت parking fee في mall underground three hours بـ 50 جنيه,Transportation,Jordan,JOD,59
دفعتت في Starbucks coffe و croisant الصبح,Food & Dining,UAE,AED,44
اشتريت laptop bag من Amazn للشغل,Shopping & Retail,Egypt,EGP,38
صرفتت cash mn ATM ماكينة البنك,Income,Saudi Arabia,SAR,33
حجزت tickt cinema IMAX screen,Entertainment & Recreation,UAE,AED,32
دفعت electrcity bil الشهر,Utilities & Services,Egypt,EGP,27
اشتريت game console PlayStation 5 digital edition من store,Entertainment & Recreation,Jordan,JOD,56
ملأت gasolin premium في Shell station حوالي 400 جنيه,Transportation,Saudi Arabia,SAR,54
دفعت physiotherapist session treatment للظهر,Healthcare & Medical,UAE,AED,44
اشتريت clothing items من H&M summer collection,Shopping & Retail,Egypt,EGP,46
حجزت flight ticket Cairo to Dubai round trip,Transportation,Morocco,MAD,47
دفعت internet fiber optic bill الشهرية,Utilities & Services,Jordan,JOD,42
اشتريت grocries vegetables و fruits من market,Food & Dining,Saudi Arabia,SAR,47
دفعت في restaurant fine dining three courses,Food & Dining,UAE,AED,47
اشتركت music streaming service premium account,Entertainment & Recreation,Egypt,EGP,47
رحت dentst dental cleaning و check-up,Healthcare & Medical,Jordan,JOD,39
دفعت parkng fee downtown three hours,Transportation,Saudi Arabia,SAR,39
اشتريت electroncs laptop و mouse من shop,Shopping & Retail,UAE,AED,45
دفعت water bil utility company monthly,Utilities & Services,Egypt,EGP,40
استلمت salary paycheck direct deposit,Income,Morocco,MAD,37
اشتريت pizza delivery من Domino's large size,Food & Dining,Jordan,JOD,45
```

### Complexity Features in Detail

#### 1. Typos and Spelling Errors (15%)
```
❌ "اشتريتت" instead of "اشتريت" (double ت)
❌ "phne" instead of "phone"
❌ "Samung Galxy" instead of "Samsung Galaxy"
❌ "ووو" instead of "و" (extra letters)
❌ "fod" instead of "food"
❌ "markeet" instead of "market"
❌ "ملأتت" instead of "ملأت"
❌ "benzin" instead of "benzine"
❌ "staion" instead of "station"
❌ "دفعتت" instead of "دفعت"
❌ "coffe" instead of "coffee"
❌ "croisant" instead of "croissant"
❌ "Amazn" instead of "Amazon"
❌ "صرفتت" instead of "صرفت"
❌ "tickt" instead of "ticket"
❌ "electrcity bil" instead of "electricity bill"
❌ "gasolin" instead of "gasoline"
❌ "dentst" instead of "dentist"
❌ "parkng" instead of "parking"
❌ "electroncs" instead of "electronics"
```

#### 2. Ambiguous Categories (20%)
```
"اشتريت laptop bag من Amazon"
→ Could be Shopping OR Electronics?

"دفعت gym membership سنوية"
→ Could be Healthcare OR Entertainment?

"جبت stuff من mall shopping spree"
→ Vague "stuff" - what category?

"دفعت amount على transaction من account"
→ Generic transaction - no clear category

"اشتريت products من store كتيرة household و food"
→ Multiple categories mixed (household + food)

"اشتريت game console PlayStation 5"
→ Shopping OR Entertainment?

"جبت stuff من store و online"
→ Very vague description
```

#### 3. Noise Patterns
```
Extra spaces: "جبت  stuff    من   store"
Missing spaces: "اشتريتmobile"
Random characters: "ووو" "امبارح"
Abbreviated words: "mn" instead of "من"
Mixed number formats: "٥٠" vs "50"
```

#### 4. Realistic Class Imbalance

```
Food & Dining:              28,000 (28%) ← Most common
Shopping & Retail:          22,000 (22%)
Transportation:             16,000 (16%)
Entertainment & Recreation: 13,000 (13%)
Healthcare & Medical:       10,000 (10%)
Utilities & Services:        8,000 (8%)
Income:                      3,000 (3%)  ← Least common

Imbalance Ratio: 9.3:1 (Food to Income)
```

### Why This Dataset is "Complex"

**1. Real-World Challenges**
- Users make typos when typing quickly
- People don't always categorize clearly
- Generic descriptions ("stuff", "things")
- Mixed purchases in one transaction

**2. Model Testing**
- Tests robustness to noise
- Tests handling of ambiguity
- Tests class imbalance handling
- Tests real-world performance

**3. Prevents Overfitting**
- Dataset is not "too clean"
- Forces model to generalize
- Realistic accuracy expectations (85-95%)

### Expected Model Performance

**Before SMOTE (Imbalanced):**
```
Food & Dining:    99% recall (majority class bias)
Income/Transfer:  70% recall (minority class ignored)
Overall Accuracy: 96% (misleading - biased)
```

**After SMOTE (Balanced Training):**
```
Food & Dining:    98% recall (slight decrease)
Income/Transfer:  99% recall (huge improvement!)
Overall Accuracy: 98% (true performance)
```

### Usage
- Notebook 07: Complex Balanced ML Pipeline
- Notebook 08: Validation & Gradio Pipeline
- SMOTE balancing testing
- Overfitting detection
- Realistic performance evaluation

---

## Comparison Summary

### Dataset Comparison by Purpose

| Purpose | Best Dataset | Why |
|---------|--------------|-----|
| **Highest Accuracy** | huggingface_full_dataset.csv | Clean, real-world English data |
| **Quick Testing** | huggingface_sample_10k.csv | Fast to load and train |
| **Arabic-Only** | arabic_balanced_diacritics_clean.csv | Cleaned, balanced Arabic |
| **Code-Switching** | codeswitched_50k.csv | Natural mixing, balanced |
| **Realistic Challenge** | complex_codeswitched_100k.csv | Noise, ambiguity, imbalance |
| **Large-Scale** | mixed_arabic_english_1M.csv | 1M multilingual records |

### Language Mix Comparison

```
                    English  Arabic  Mixed
huggingface_full      100%      0%     0%
arabic_diacritics       0%    100%     0%
mixed_50k              40%     25%    35%
mixed_1M               40%     25%    35%
codeswitched_50k        0%      0%   100%
complex_100k            0%      0%   100%
```

### Dataset Evolution Timeline

```
Week 1 (Nov 10-17):
├── huggingface_full_dataset.csv      (Baseline)
├── huggingface_sample_10k.csv        (Quick test)
└── arabic_only_transactions.csv      (Arabic start)

Week 2 (Nov 18-24):
├── arabic_balanced_diacritics_clean.csv (Clean Arabic)
└── mixed_arabic_english_50k.csv         (First multilingual)

Week 3 (Nov 25-27):
├── mixed_arabic_english_1M.csv          (Scaled to 1M)
├── codeswitched_50k.csv                 (100% mixed, balanced)
└── complex_codeswitched_100k.csv        (Final - realistic)
```

---

## Code-Switching Examples Analysis

### Level 1: Simple Brand Insertion
```
Arabic base + English brand:
  "دفعت في Starbucks"
  "اشتريت من Amazon"
  "حجزت Uber"

Characteristics:
  - Brand name in original language
  - Rest of sentence in Arabic
  - Most common pattern
```

### Level 2: Technical Terms
```
Arabic base + English technical words:
  "دفعت electricity bill"
  "اشتركت Netflix subscription"
  "ملأت gasoline premium"

Characteristics:
  - Technical/modern terms in English
  - Action verbs in Arabic
  - Very common in real speech
```

### Level 3: Mixed Grammar
```
Interleaved Arabic + English:
  "دفعت في Zara حوالي 2000 على winter collection"
  "اشتريت من supermarket weekly shopping فيها meat و rice"
  "رحت H&M store واشتريت summer collection"

Characteristics:
  - Both languages essential
  - Complex grammatical mixing
  - Natural bilingual speech
```

### Level 4: Sentence Fragments
```
Complete mixing:
  "جبت stuff من mall shopping spree حاجات كتير"
  "دفعت amount على transaction من account"

Characteristics:
  - Vague/generic terms
  - Hard to categorize
  - Real user behavior
```

---

## Dataset Quality Metrics

### Data Quality Score (1-10)

| Dataset | Cleanliness | Realism | Difficulty | Balance | Overall |
|---------|-------------|---------|------------|---------|---------|
| huggingface_full | 10 | 10 | 5 | 6 | 9.0 |
| arabic_diacritics | 10 | 8 | 5 | 10 | 8.5 |
| mixed_50k | 8 | 7 | 6 | 7 | 7.5 |
| mixed_1M | 8 | 8 | 6 | 7 | 7.5 |
| codeswitched_50k | 9 | 9 | 4 | 10 | 8.0 |
| complex_100k | 7 | 10 | 9 | 7 | 8.5 |

### Recommended Usage by Scenario

**Scenario 1: Need Highest Accuracy**
→ Use `huggingface_full_dataset.csv`
- Expected: 98%+ accuracy
- Pure English, clean data
- Best for baseline

**Scenario 2: Quick Prototyping**
→ Use `huggingface_sample_10k.csv`
- Fast to load (<1 second)
- Good for testing code
- 95%+ accuracy expected

**Scenario 3: Arabic-Only Application**
→ Use `arabic_balanced_diacritics_clean.csv`
- Clean Arabic text
- Balanced classes
- 95%+ accuracy expected

**Scenario 4: Real-World Multilingual**
→ Use `complex_codeswitched_100k.csv`
- Realistic noise and typos
- Ambiguous cases
- Class imbalance
- 85-95% accuracy (realistic)
- Best for production testing

**Scenario 5: Research/Experiments**
→ Use `mixed_arabic_english_1M.csv`
- Large dataset (1M records)
- Diverse patterns
- Good for scaling tests

---

## Generation Scripts Used

### Script 1: Mixed Dataset Generator
**File:** `scripts/generate_mixed_dataset.py`

Generates datasets with 40/25/35% language distribution.

### Script 2: Code-switched Generator
**File:** `scripts/generate_codeswitched_50k.py`

Generates 100% code-switched, perfectly balanced datasets.

### Script 3: Complex Dataset Generator
**File:** `scripts/generate_complex_dataset.py`

Generates challenging dataset with:
- Typos (15%)
- Ambiguity (20%)
- Realistic imbalance
- Overlapping patterns

---

## Conclusion

**Total Data Created:**
- 8 unique datasets
- 2.2M+ total records
- 281 MB total storage
- 3 languages (English, Arabic, Code-switched)
- Multiple complexity levels

**Best Practices Learned:**
1. ✅ Clean datasets → high accuracy (98%)
2. ✅ Balanced datasets → better minority class performance
3. ✅ Realistic noise → better generalization
4. ✅ Code-switching → real-world applicability
5. ✅ Large scale (1M) → diminishing returns after 300K

**Recommendations:**
- **For production:** Train on `complex_codeswitched_100k.csv` with SMOTE
- **For baseline:** Train on `huggingface_full_dataset.csv`
- **For Arabic:** Train on `arabic_balanced_diacritics_clean.csv`
- **For testing:** Use `huggingface_sample_10k.csv`

---

**Document Prepared By:** Reem Osama  
**Date:** November 28, 2024  
**Total Pages:** 30+
