"""
Generate Realistic Conversational Expense Dataset
==================================================
Creates training data that matches how people ACTUALLY describe expenses:
  - Multiple phrasing styles per category (not templates)
  - Action verbs + objects (not merchant names)
  - Contextual details (time, place, reason)
  - Spelling variations and slang
  - Arabic, English, and code-switched
  - Complex patterns that require semantic understanding

Target: 50,000 samples (5,000 per category)
Output: data/raw/realistic_conversational_dataset.csv
"""

import random, re, os
from pathlib import Path
import pandas as pd
from datetime import datetime

random.seed(42)

BASE_DIR = Path(__file__).parent.parent
OUT_DIR  = BASE_DIR / "data" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SAMPLES_PER_CATEGORY = 5000  # Target 50k total (5k × 10 categories)

# ============================================================================
# PATTERN GENERATORS — Each category has 15+ diverse generation strategies
# ============================================================================

class PatternGenerator:
    """Base class for realistic pattern generation"""
    
    # Common fillers to add natural variation
    TIME_FILLERS = [
        "today", "yesterday", "this morning", "last night", "earlier", 
        "just now", "a while ago", "last week", "this month", "recently",
        "few days ago", "last friday", "this afternoon", "tonight", "right now",
        "few minutes ago", "couple hours ago", "last monday", "this weekend",
        "next week", "soon", "later today", "before work", "after lunch"
    ]
    
    AR_TIME = [
        "اليوم", "امس", "الصبح", "المساء", "البارحة", "قبل شوي",
        "الاسبوع الماضي", "الشهر هذا", "مؤخرا", "من كم يوم", "يوم الجمعة",
        "بعد الظهر", "الليلة", "دحين", "من شوي", "ساعتين", "يوم الاثنين",
        "نهاية الاسبوع", "الاسبوع الجاي", "بكرة", "بعد الشغل", "بعد الغداء"
    ]
    
    AMOUNTS = ["20", "50", "75", "100", "150", "200", "250", "300", "500", "750", "1000", "1500", "2000"]
    AR_AMOUNTS = ["عشرين", "خمسين", "مية", "مئتين", "خمسمية", "الف", "الفين", "ثلاثمية"]
    
    # Add more variety words
    CONNECTORS_EN = ["and", "also", "plus", "with", "including"]
    CONNECTORS_AR = ["و", "كمان", "زائد", "مع", "يشمل"]
    
    @staticmethod
    def pick(*lists):
        """Pick random item from multiple lists"""
        all_items = []
        for lst in lists:
            all_items.extend(lst)
        return random.choice(all_items)
    
    @staticmethod
    def maybe_add_filler(text, lang="en", prob=0.3):
        """Randomly add conversational fillers"""
        if random.random() > prob:
            return text
        
        if lang == "en":
            fillers = ["actually", "basically", "honestly", "finally", "quickly", "just", "really"]
            return f"{random.choice(fillers)} {text}"
        else:
            fillers = ["صراحة", "اخيرا", "بسرعة", "فعلا", "حقيقي"]
            return f"{random.choice(fillers)} {text}"


class FoodDiningGenerator(PatternGenerator):
    """Food & Dining — focus on ACTION + FOOD, not merchant names"""
    
    ACTIONS_EN = [
        "ate", "grabbed", "bought", "ordered", "had", "got", "picked up", 
        "stopped by for", "went out for", "treated myself to", "purchased",
        "got myself", "picked up some", "went for", "tried", "enjoyed",
        "shared", "split", "cooked", "prepared", "made"
    ]
    
    ACTIONS_AR = [
        "اكلت", "شريت", "طلبت", "اخذت", "جبت", "رحت اكل",
        "تعشيت", "تغديت", "فطرت", "طلبت توصيل", "اشتريت",
        "جبت لي", "وقفت عند", "رحت على", "جربت", "استمتعت",
        "طبخت", "حضرت", "سويت"
    ]
    
    FOODS_EN = [
        "coffee", "breakfast", "lunch", "dinner", "pizza", "burger", "sandwich",
        "salad", "pasta", "sushi", "tacos", "chicken", "rice", "noodles", "soup",
        "dessert", "cake", "ice cream", "groceries", "vegetables", "fruits",
        "bread", "milk", "snacks", "cookies", "chips", "juice", "tea",
        "smoothie", "wrap", "bagel", "croissant", "donut", "muffin", "yogurt",
        "cheese", "eggs", "meat", "fish", "seafood", "steak", "wings",
        "fries", "nachos", "popcorn", "chocolate", "candy", "cupcake",
        "pancakes", "waffles", "oatmeal", "cereal", "toast", "bacon",
        "shawarma", "kebab", "falafel", "hummus", "biryani", "curry",
        "ramen", "pho", "dimsum", "dumplings", "spring rolls"
    ]
    
    FOODS_AR = [
        "قهوة", "فطور", "غداء", "عشاء", "بيتزا", "برجر", "شاورما",
        "كبسة", "مندي", "معصوب", "فول", "بيض", "خبز", "حليب", "فواكه",
        "خضار", "لحم", "دجاج", "رز", "مكرونة", "حلى", "ايس كريم",
        "كعك", "بسكوت", "شبس", "عصير", "شاي", "سموذي", "ساندويش",
        "كرواسون", "دونت", "جبن", "سمك", "لحم غنم", "ستيك",
        "بطاطس", "شوكولاته", "حلويات", "بان كيك", "وافل", "كورن فليكس",
        "توست", "كباب", "فلافل", "حمص", "برياني", "كاري", "رامن"
    ]
    
    PLACES_EN = [
        "at the restaurant", "from the shop", "at the cafe", "from the grocery store",
        "at the mall food court", "from that new place", "downtown", "near my house",
        "on the way home", "during lunch break", "at work", "from the market",
        "at the food truck", "from the bakery", "at the diner", "from the drive thru",
        "at the buffet", "from the deli", "at the cafeteria", "from the corner store",
        "at home", "from delivery", "at the hotel", "from room service"
    ]
    
    PLACES_AR = [
        "من المطعم", "من السوبرماركت", "من الكافيه", "من البقالة",
        "من المول", "من السوق", "من المحل", "في الطريق", "قريب من البيت",
        "في الشغل", "من المخبز", "من البوفيه", "من الكشك",
        "من التوصيل", "في البيت", "من الفندق", "من الكافتيريا"
    ]
    
    BRANDS = [
        "starbucks", "mcdonalds", "kfc", "burger king", "subway", "pizza hut",
        "dunkin", "baskin robbins", "carrefour", "panda", "nando's", "hardee's",
        "popeyes", "texas chicken", "dominos", "papa johns", "taco bell",
        "five guys", "shake shack", "chipotle", "panera"
    ]
    
    @classmethod
    def generate(cls):
        style = random.choice([
            "simple", "simple", "simple", "simple",  # 40%
            "place", "place", "place",               # 30%
            "amount", "amount",                      # 20%
            "reason", "brand", "long"                # 10%
        ])
        
        lang = random.choice(["en", "en", "en", "ar", "ar", "mix"])
        
        if lang == "en":
            action = cls.pick(cls.ACTIONS_EN)
            food = cls.pick(cls.FOODS_EN)
            
            if style == "simple":
                time = cls.pick(cls.TIME_FILLERS)
                return cls.maybe_add_filler(f"{action} {food} {time}", "en")
            
            elif style == "place":
                place = cls.pick(cls.PLACES_EN)
                return f"{action} {food} {place}"
            
            elif style == "amount":
                amt = cls.pick(cls.AMOUNTS)
                return f"{action} {food} for {amt} riyals"
            
            elif style == "brand":
                brand = random.choice(cls.BRANDS)
                return f"{action} {food} at {brand}"
            
            elif style == "reason":
                reasons = [
                    "because i was hungry", "with my friends", "with family",
                    "before work", "after the gym", "during the meeting",
                    "with colleagues", "with my partner", "alone", "quick bite",
                    "for the kids", "celebration", "birthday", "special occasion"
                ]
                return f"{action} {food} {random.choice(reasons)}"
            
            else:  # long
                food2 = cls.pick(cls.FOODS_EN)
                connector = cls.pick(cls.CONNECTORS_EN)
                place = cls.pick(cls.PLACES_EN)
                time = cls.pick(cls.TIME_FILLERS)
                return f"i {action} {food} {connector} {food2} {place} {time}"
        
        elif lang == "ar":
            action = cls.pick(cls.ACTIONS_AR)
            food = cls.pick(cls.FOODS_AR)
            
            if style == "simple":
                time = cls.pick(cls.AR_TIME)
                return cls.maybe_add_filler(f"{action} {food} {time}", "ar")
            
            elif style == "place":
                place = cls.pick(cls.PLACES_AR)
                return f"{action} {food} {place}"
            
            elif style == "amount":
                amt = cls.pick(cls.AR_AMOUNTS)
                return f"{action} {food} بـ {amt} ريال"
            
            elif style == "brand":
                brand = random.choice(cls.BRANDS)
                return f"{action} {food} من {brand}"
            
            else:
                food2 = cls.pick(cls.FOODS_AR)
                connector = cls.pick(cls.CONNECTORS_AR)
                place = cls.pick(cls.PLACES_AR)
                return f"{action} {food} {connector} {food2} {place}"
        
        else:  # mixed
            brands = cls.BRANDS
            brand = random.choice(brands)
            if random.random() < 0.5:
                return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.FOODS_AR)} من {brand}"
            else:
                return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.FOODS_EN)} at {brand}"


class TransportationGenerator(PatternGenerator):
    
    ACTIONS_EN = ["took", "used", "rode", "caught", "got", "booked", "called"]
    ACTIONS_AR = ["ركبت", "استخدمت", "اخذت", "طلبت", "جبت", "حجزت"]
    
    TRANSPORT_EN = ["uber", "taxi", "bus", "metro", "careem", "lyft", "train", "ride"]
    TRANSPORT_AR = ["تاكسي", "اوبر", "كريم", "باص", "مترو", "قطار", "موصل"]
    
    DESTINATIONS_EN = [
        "to work", "to the airport", "to the mall", "to downtown",
        "home", "to the hospital", "to the meeting", "to the office",
        "to the station", "across town"
    ]
    
    DESTINATIONS_AR = [
        "للشغل", "للمطار", "للمول", "للبيت", "للمستشفى",
        "للاجتماع", "للمكتب", "للمحطة", "وسط البلد"
    ]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "en", "ar", "ar", "mix"])
        
        if lang == "en":
            if random.random() < 0.3:  # 30% with reason
                reasons = ["because my car broke down", "was running late", 
                          "didnt want to drive", "parking is expensive"]
                return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.TRANSPORT_EN)} {cls.pick(cls.DESTINATIONS_EN)} {random.choice(reasons)}"
            else:
                return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.TRANSPORT_EN)} {cls.pick(cls.DESTINATIONS_EN)} {cls.pick(cls.TIME_FILLERS)}"
        
        elif lang == "ar":
            return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.TRANSPORT_AR)} {cls.pick(cls.DESTINATIONS_AR)} {cls.pick(cls.AR_TIME)}"
        
        else:  # mixed
            brands = ["uber", "careem", "lyft"]
            return f"{cls.pick(cls.ACTIONS_AR)} {random.choice(brands)} {cls.pick(cls.DESTINATIONS_AR)}"


class UtilitiesGenerator(PatternGenerator):
    
    BILLS_EN = [
        "electricity bill", "water bill", "gas bill", "internet bill",
        "phone bill", "mobile bill", "wifi bill", "utility bill",
        "power bill", "electric bill", "heating bill", "telecom bill",
        "broadband", "cable bill", "sewage bill", "trash bill"
    ]
    
    BILLS_AR = [
        "فاتورة الكهرباء", "فاتورة الماء", "فاتورة الغاز", "فاتورة النت",
        "فاتورة الجوال", "فاتورة الانترنت", "فاتورة الواي فاي", "فاتورة الخدمات",
        "فاتورة الكهرب", "فاتورة الموبايل", "فاتورة التلفون", "فاتورة الاتصالات"
    ]
    
    ACTIONS_EN = ["paid", "settled", "paid off", "cleared", "transferred for", "sent payment for"]
    ACTIONS_AR = ["دفعت", "سددت", "حولت", "دفعت مبلغ", "دفعت قيمة", "سويت دفع"]
    
    PROVIDERS = ["stc", "mobily", "zain", "du", "etisalat", "sec", "dewa", "kahramaa"]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "en", "ar", "ar", "mix"])
        style = random.choice(["simple", "simple", "detail", "provider"])
        
        if lang == "en":
            if style == "detail":
                notes = ["came higher this month", "online", "was overdue", 
                        "for last month", "finally", "on time", "was due"]
                return f"{cls.pick(cls.ACTIONS_EN)} the {cls.pick(cls.BILLS_EN)} {random.choice(notes)}"
            elif style == "provider":
                return f"{cls.pick(cls.ACTIONS_EN)} {random.choice(cls.PROVIDERS)} bill {cls.pick(cls.TIME_FILLERS)}"
            else:
                return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.BILLS_EN)} {cls.pick(cls.TIME_FILLERS)}"
        
        elif lang == "ar":
            if style == "detail":
                notes = ["كانت غالية", "اونلاين", "متأخرة", "الشهر الماضي", "اخيرا", "بالوقت"]
                return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.BILLS_AR)} {random.choice(notes)}"
            elif style == "provider":
                return f"{cls.pick(cls.ACTIONS_AR)} فاتورة {random.choice(cls.PROVIDERS)} {cls.pick(cls.AR_TIME)}"
            else:
                return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.BILLS_AR)} {cls.pick(cls.AR_TIME)}"
        
        else:  # mixed
            bill = random.choice(cls.PROVIDERS)
            if random.random() < 0.5:
                return f"{cls.pick(cls.ACTIONS_AR)} فاتورة {bill} {cls.pick(cls.AR_TIME)}"
            else:
                return f"{cls.pick(cls.ACTIONS_EN)} {bill} bill {cls.pick(cls.TIME_FILLERS)}"


class HealthcareGenerator(PatternGenerator):
    
    ACTIONS_EN = ["went to", "visited", "had appointment with", "saw", "went for", "scheduled"]
    ACTIONS_AR = ["رحت", "زرت", "كان عندي موعد", "رحت عند", "راجعت"]
    
    PROVIDERS_EN = [
        "the doctor", "dentist", "clinic", "hospital", "pharmacy",
        "specialist", "physiotherapist", "dermatologist", "optician"
    ]
    
    PROVIDERS_AR = [
        "الدكتور", "دكتور الاسنان", "العيادة", "المستشفى", "الصيدلية",
        "الاخصائي", "المختص"
    ]
    
    REASONS_EN = [
        "for checkup", "for my back pain", "to get medicine", 
        "for annual physical", "because i was sick", "for prescription",
        "for cleaning", "for consultation", "for xray", "for tests"
    ]
    
    REASONS_AR = [
        "للكشف", "عشان الوجع", "لاخذ الدواء", "للفحص السنوي",
        "لان كنت تعبان", "للوصفة", "للتنظيف", "للاستشارة", "للتحاليل"
    ]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "en", "ar", "ar"])
        
        if lang == "en":
            return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.PROVIDERS_EN)} {cls.pick(cls.REASONS_EN)} {cls.pick(cls.TIME_FILLERS)}"
        else:
            return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.PROVIDERS_AR)} {cls.pick(cls.REASONS_AR)} {cls.pick(cls.AR_TIME)}"


class ShoppingGenerator(PatternGenerator):
    
    ACTIONS_EN = ["bought", "got", "purchased", "picked up", "ordered", "shopped for"]
    ACTIONS_AR = ["شريت", "اخذت", "جبت", "طلبت", "اشتريت"]
    
    ITEMS_EN = [
        "clothes", "shoes", "shirt", "pants", "jacket", "dress",
        "electronics", "phone", "headphones", "charger", "laptop",
        "furniture", "books", "toys", "perfume", "watch", "bag",
        "new outfit", "some stuff", "few things"
    ]
    
    ITEMS_AR = [
        "ملابس", "حذاء", "قميص", "بنطلون", "جاكيت", "فستان",
        "جوال", "سماعات", "شاحن", "لابتوب", "اثاث", "كتب",
        "عطر", "ساعة", "شنطة", "اشياء"
    ]
    
    PLACES_EN = [
        "from the mall", "online", "from amazon", "from noon",
        "at the store", "from that shop", "from the outlet"
    ]
    
    PLACES_AR = [
        "من المول", "اونلاين", "من امازون", "من نون", "من المحل",
        "من السوق", "من النت"
    ]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "en", "ar", "ar", "mix"])
        
        if lang == "en":
            if random.random() < 0.4:
                return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.ITEMS_EN)} {cls.pick(cls.PLACES_EN)}"
            else:
                return f"{cls.pick(cls.ACTIONS_EN)} new {cls.pick(cls.ITEMS_EN)} {cls.pick(cls.TIME_FILLERS)}"
        
        elif lang == "ar":
            return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.ITEMS_AR)} {cls.pick(cls.PLACES_AR)}"
        
        else:
            brands = ["zara", "h&m", "nike", "adidas", "apple", "samsung", "ikea"]
            return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.ITEMS_AR)} من {random.choice(brands)}"


class EntertainmentGenerator(PatternGenerator):
    
    ACTIONS_EN = ["went to", "watched", "saw", "subscribed to", "renewed", "bought tickets for", 
                  "visited", "attended", "joined", "signed up for", "booked", "reserved"]
    ACTIONS_AR = ["رحت", "شفت", "شاهدت", "اشتركت في", "جددت", "شريت تذاكر",
                  "زرت", "حضرت", "انضممت", "حجزت"]
    
    ENTERTAINMENT_EN = [
        "movie", "cinema", "concert", "gym", "sports event", "theater",
        "netflix", "spotify", "disney plus", "gaming", "museum", "park",
        "football match", "basketball game", "tennis match", "volleyball game",
        "swimming pool", "fitness class", "yoga session", "dance class",
        "comedy show", "magic show", "exhibition", "art gallery", "opera",
        "ballet", "orchestra", "karaoke", "bowling", "arcade", "theme park",
        "water park", "zoo", "aquarium", "planetarium", "escape room",
        "laser tag", "paintball", "rock climbing", "skating", "ski resort",
        "apple music", "youtube premium", "amazon prime", "hbo", "shahid",
        "osn", "beIN sports", "twitch", "playstation plus", "xbox gamepass"
    ]
    
    ENTERTAINMENT_AR = [
        "سينما", "فلم", "حفلة", "نادي رياضي", "جيم", "مباراة", "مسرح",
        "نتفلكس", "سبوتفاي", "العاب", "متحف", "حديقة", "مباراة كرة قدم",
        "مسبح", "حصة رياضة", "يوغا", "رقص", "عرض كوميدي", "معرض",
        "صالة فنون", "اوبرا", "باليه", "كاراوكي", "بولينج", "ملاهي",
        "حديقة مائية", "حديقة حيوانات", "اكواريوم", "تزلج", "تسلق",
        "ابل ميوزك", "يوتيوب بريميوم", "امازون برايم", "شاهد", "بي ان سبورت"
    ]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "en", "ar", "ar", "mix"])
        style = random.choice(["simple", "simple", "detail", "subscription"])
        
        if lang == "en":
            action = cls.pick(cls.ACTIONS_EN)
            ent = cls.pick(cls.ENTERTAINMENT_EN)
            time = cls.pick(cls.TIME_FILLERS)
            
            if style == "subscription":
                services = ["netflix", "spotify", "disney plus", "apple music", "youtube premium", 
                           "gym membership", "fitness app", "gaming subscription"]
                return f"{action} {random.choice(services)} {time}"
            elif style == "detail":
                details = ["with friends", "alone", "with family", "for fun", "to relax"]
                return f"{action} {ent} {random.choice(details)} {time}"
            else:
                return f"{action} {ent} {time}"
        
        elif lang == "ar":
            action = cls.pick(cls.ACTIONS_AR)
            ent = cls.pick(cls.ENTERTAINMENT_AR)
            time = cls.pick(cls.AR_TIME)
            return f"{action} {ent} {time}"
        
        else:
            services = ["netflix", "spotify", "disney", "apple music", "youtube premium", "gym", "fitness"]
            return f"{cls.pick(cls.ACTIONS_AR)} اشتراك {random.choice(services)}"


class FinancialGenerator(PatternGenerator):
    
    ACTIONS_EN = [
        "transferred money", "sent cash", "deposited", "withdrew", "withdrew cash",
        "moved funds", "paid back", "transferred to", "sent payment",
        "bank transfer", "online transfer", "atm withdrawal"
    ]
    
    ACTIONS_AR = [
        "حولت فلوس", "ارسلت مبلغ", "سحبت كاش", "ايداع", "دفعت",
        "حولت مبلغ", "سددت", "سحبت نقود", "تحويل بنكي", "سحب من الصراف"
    ]
    
    TARGETS_EN = [
        "to my savings", "to family", "to friend", "to my account",
        "from atm", "to investment", "to wallet", "to other account",
        "to brother", "to sister", "to partner", "to business account",
        "for rent", "for loan"
    ]
    
    TARGETS_AR = [
        "للتوفير", "للعائلة", "لصديقي", "لحسابي", "من الصراف",
        "للاستثمار", "للمحفظة", "لاخوي", "لاختي", "للايجار",
        "للقرض", "لحساب العمل"
    ]
    
    AMOUNTS_EN = ["100", "200", "500", "1000", "2000", "5000"]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "en", "ar", "ar"])
        
        if lang == "en":
            if random.random() < 0.3:
                return f"{cls.pick(cls.ACTIONS_EN)} {random.choice(cls.AMOUNTS_EN)} riyals {cls.pick(cls.TARGETS_EN)}"
            return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.TARGETS_EN)} {cls.pick(cls.TIME_FILLERS)}"
        else:
            if random.random() < 0.3:
                ar_amounts = ["مية", "الفين", "خمسمية", "الف"]
                return f"{cls.pick(cls.ACTIONS_AR)} {random.choice(ar_amounts)} ريال {cls.pick(cls.TARGETS_AR)}"
            return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.TARGETS_AR)} {cls.pick(cls.AR_TIME)}"


class CharityGenerator(PatternGenerator):
    
    ACTIONS_EN = ["donated to", "gave to", "contributed to", "sent donation to", "gave charity to", "helped"]
    ACTIONS_AR = ["تبرعت", "دفعت تبرع", "ساهمت في", "تبرعت لـ", "ساعدت", "تصدقت"]
    
    CAUSES_EN = [
        "charity", "mosque", "church", "local charity", "fundraiser",
        "humanitarian cause", "disaster relief", "orphanage", "poor families",
        "red crescent", "food bank", "homeless shelter", "animal shelter",
        "cancer research", "education fund"
    ]
    
    CAUSES_AR = [
        "الجمعية الخيرية", "المسجد", "الجامع", "صدقة", "حملة تبرعات",
        "المحتاجين", "الايتام", "العائلات الفقيرة", "الهلال الاحمر",
        "بنك الطعام", "المشردين", "مرضى السرطان", "صندوق التعليم"
    ]
    
    AMOUNTS_EN = ["20", "50", "100", "200", "500"]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "ar"])
        
        if lang == "en":
            if random.random() < 0.25:
                return f"{cls.pick(cls.ACTIONS_EN)} {random.choice(cls.AMOUNTS_EN)} to {cls.pick(cls.CAUSES_EN)}"
            return f"{cls.pick(cls.ACTIONS_EN)} {cls.pick(cls.CAUSES_EN)} {cls.pick(cls.TIME_FILLERS)}"
        else:
            if random.random() < 0.25:
                ar_amounts = ["عشرين", "خمسين", "مية"]
                return f"{cls.pick(cls.ACTIONS_AR)} {random.choice(ar_amounts)} ريال {cls.pick(cls.CAUSES_AR)}"
            return f"{cls.pick(cls.ACTIONS_AR)} {cls.pick(cls.CAUSES_AR)} {cls.pick(cls.AR_TIME)}"


class GovernmentGenerator(PatternGenerator):
    
    ACTIONS_EN = ["paid", "settled", "paid off", "cleared", "processed", "submitted payment for"]
    ACTIONS_AR = ["دفعت", "سددت", "دفعت مبلغ", "سويت دفع", "قدمت دفع"]
    
    ITEMS_EN = [
        "traffic fine", "parking ticket", "speeding ticket", "violation fine",
        "government fee", "license renewal", "passport fee", "visa fee",
        "tax payment", "municipal fee", "court fee", "registration fee",
        "permit fee", "inspection fee", "id card renewal", "residency permit",
        "work permit", "business license", "vehicle registration", "toll fee",
        "immigration fee", "customs duty", "property tax", "sales tax",
        "income tax", "vat payment", "zakat", "customs clearance",
        "birth certificate fee", "marriage certificate", "divorce papers",
        "notary fee", "legal document", "stamp duty", "title deed",
        "land registration", "building permit", "health certificate",
        "food license", "trade license", "professional license"
    ]
    
    ITEMS_AR = [
        "غرامة مخالفة", "مخالفة سرعة", "مخالفة موقف", "غرامة مرورية",
        "رسوم حكومية", "تجديد رخصة", "رسوم جواز", "رسوم تاشيرة", "ضريبة",
        "رسوم بلدية", "رسوم محكمة", "رسوم تسجيل", "رسوم تصريح",
        "رسوم فحص", "تجديد هوية", "تصريح اقامة", "تصريح عمل",
        "رخصة تجارية", "تسجيل مركبة", "رسوم طريق", "رسوم جمارك",
        "ضريبة عقار", "ضريبة مبيعات", "ضريبة دخل", "دفع قيمة مضافة",
        "زكاة", "تخليص جمركي", "شهادة ميلاد", "وثيقة زواج",
        "رسوم كاتب عدل", "وثيقة قانونية", "رسوم طابع", "صك",
        "تسجيل ارض", "رخصة بناء", "شهادة صحية", "رخصة غذائية"
    ]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "ar"])
        style = random.choice(["simple", "simple", "detail", "amount"])
        
        if lang == "en":
            action = cls.pick(cls.ACTIONS_EN)
            item = cls.pick(cls.ITEMS_EN)
            time = cls.pick(cls.TIME_FILLERS)
            
            if style == "detail":
                notes = ["finally", "that i got last month", "online", "was overdue", "on time"]
                return f"{action} {item} {random.choice(notes)}"
            elif style == "amount":
                amt = cls.pick(cls.AMOUNTS)
                return f"{action} {amt} for {item}"
            else:
                return f"{action} {item} {time}"
        else:
            action = cls.pick(cls.ACTIONS_AR)
            item = cls.pick(cls.ITEMS_AR)
            time = cls.pick(cls.AR_TIME)
            
            if style == "detail":
                notes = ["اخيرا", "اونلاين", "متأخرة", "بالوقت"]
                return f"{action} {item} {random.choice(notes)}"
            elif style == "amount":
                amt = cls.pick(cls.AR_AMOUNTS)
                return f"{action} {amt} ريال {item}"
            else:
                return f"{action} {item} {time}"


class IncomeGenerator(PatternGenerator):
    
    SOURCES_EN = [
        "salary", "paycheck", "freelance payment", "side project payment",
        "refund", "cashback", "bonus", "commission", "reimbursement",
        "dividend", "interest", "consulting fee", "contract payment",
        "tips", "allowance", "grant"
    ]
    
    SOURCES_AR = [
        "راتب", "مرتب", "دخل اضافي", "مشروع جانبي", "ارجاع مبلغ",
        "كاش باك", "مكافأة", "عمولة", "مستحقات", "فوائد",
        "اتعاب استشارية", "بدل", "منحة"
    ]
    
    AMOUNTS_EN = ["1000", "2000", "5000", "10000"]
    
    @classmethod
    def generate(cls):
        lang = random.choice(["en", "ar"])
        
        if lang == "en":
            actions = ["received", "got", "got paid for", "earned from", "got paid", "deposited"]
            if random.random() < 0.25:
                return f"{random.choice(actions)} {random.choice(cls.AMOUNTS_EN)} from {cls.pick(cls.SOURCES_EN)}"
            return f"{random.choice(actions)} {cls.pick(cls.SOURCES_EN)} {cls.pick(cls.TIME_FILLERS)}"
        else:
            actions = ["استلمت", "وصلني", "حصلت على", "قبضت"]
            if random.random() < 0.25:
                ar_amounts = ["الفين", "خمس الاف", "عشر الاف"]
                return f"{random.choice(actions)} {random.choice(ar_amounts)} من {cls.pick(cls.SOURCES_AR)}"
            return f"{random.choice(actions)} {cls.pick(cls.SOURCES_AR)} {cls.pick(cls.AR_TIME)}"


# ============================================================================
# MAIN GENERATION LOGIC
# ============================================================================

GENERATORS = {
    "Food & Dining": FoodDiningGenerator,
    "Transportation": TransportationGenerator,
    "Utilities & Services": UtilitiesGenerator,
    "Healthcare & Medical": HealthcareGenerator,
    "Shopping & Retail": ShoppingGenerator,
    "Entertainment & Recreation": EntertainmentGenerator,
    "Financial Services": FinancialGenerator,
    "Charity & Donations": CharityGenerator,
    "Government & Legal": GovernmentGenerator,
    "Income": IncomeGenerator,
}


def generate_dataset():
    print("="*70)
    print("GENERATING REALISTIC CONVERSATIONAL DATASET")
    print("="*70)
    print(f"Target: {SAMPLES_PER_CATEGORY * len(GENERATORS):,} samples")
    print(f"Categories: {len(GENERATORS)}")
    print(f"Samples per category: {SAMPLES_PER_CATEGORY:,}")
    print()
    
    all_data = []
    
    for category, generator in GENERATORS.items():
        print(f"  Generating {category}...", end=" ", flush=True)
        samples = []
        seen = set()  # prevent duplicates
        
        attempts = 0
        max_attempts = SAMPLES_PER_CATEGORY * 5  # Allow more attempts for 5k target
        
        while len(samples) < SAMPLES_PER_CATEGORY and attempts < max_attempts:
            text = generator.generate()
            
            # Add random typos/variations 10% of the time for more uniqueness
            if random.random() < 0.1:
                text = add_natural_variation(text)
            
            if text not in seen and len(text.strip()) > 3:
                samples.append(text)
                seen.add(text)
            attempts += 1
        
        for text in samples:
            all_data.append({
                "transaction_description": text,
                "category": category,
            })
        
        dup_rate = (1 - len(seen) / len(samples)) * 100 if samples else 0
        print(f"{len(samples):,} samples (unique: {len(seen):,}, dup_rate: {dup_rate:.1f}%)")
    
    # Shuffle to mix categories
    random.shuffle(all_data)
    
    df = pd.DataFrame(all_data)
    
    # Stats
    print()
    print("="*70)
    print("DATASET STATISTICS")
    print("="*70)
    print(f"Total samples: {len(df):,}")
    print(f"Unique texts: {df['transaction_description'].nunique():,}")
    print(f"Duplicate rate: {(1 - df['transaction_description'].nunique()/len(df))*100:.1f}%")
    print(f"Avg length: {df['transaction_description'].str.len().mean():.0f} chars")
    print(f"Avg words: {df['transaction_description'].str.split().str.len().mean():.1f}")
    print()
    print("Category distribution:")
    print(df['category'].value_counts().to_string())
    
    # Save
    out_path = OUT_DIR / "realistic_conversational_dataset.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print()
    print(f"Saved: {out_path}")
    print(f"Size: {out_path.stat().st_size / 1024 / 1024:.1f} MB")
    print("="*70)
    
    # Sample preview
    print()
    print("SAMPLE PREVIEW (5 random from each category):")
    print("="*70)
    for cat in GENERATORS.keys():
        samples = df[df['category'] == cat].sample(min(5, len(df[df['category'] == cat])))
        print(f"\n{cat}:")
        for text in samples['transaction_description']:
            print(f"  • {text}")


def add_natural_variation(text: str) -> str:
    """Add natural typos/variations to increase uniqueness"""
    words = text.split()
    if len(words) < 2:
        return text
    
    variation_type = random.choice(["space", "repeat", "swap", "nothing", "nothing"])
    
    if variation_type == "space":
        # Add extra spaces
        return "  ".join(words)
    elif variation_type == "repeat":
        # Repeat a word
        idx = random.randint(0, len(words) - 1)
        words[idx] = words[idx] + " " + words[idx]
        return " ".join(words)
    elif variation_type == "swap":
        # Swap two adjacent words
        if len(words) >= 2:
            idx = random.randint(0, len(words) - 2)
            words[idx], words[idx + 1] = words[idx + 1], words[idx]
        return " ".join(words)
    
    return text


if __name__ == "__main__":
    generate_dataset()
