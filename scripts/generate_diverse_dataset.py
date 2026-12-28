"""
Generate data/raw/diverse_expenses.csv: many different everyday things, said in many ways.

The older generated files repeat about 500 to 1,200 words. This one adds about 2,800 things from
expense_lexicon.py, in English, Arabic and mixed sentences. Time, amount and person are added to every
category in the same way, so the model cannot connect "paid" or "for my sister" with one category.

Usage: python -m scripts.generate_diverse_dataset
"""
import random
import re
from pathlib import Path

import pandas as pd

from scripts.expense_lexicon import LEXICON, MIXED_VERBS

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "diverse_expenses.csv"
SEED = 42
PER_THING = 22

TIME_EN = ["today", "yesterday", "this morning", "last night", "tonight", "this week", "last week", "this month", "on friday", "on monday",
           "on the weekend", "after work", "before work", "in december", "just now", "earlier", "two days ago", "again", "finally", "for the first time"]
TIME_AR = ["النهاردة", "امبارح", "الصبح", "بالليل", "العصر", "الاسبوع ده", "الاسبوع اللي فات", "الشهر ده", "يوم الجمعة", "يوم الخميس", "بعد الشغل",
           "قبل الشغل", "من شوية", "اخيرا", "تاني", "اليوم", "امس", "البارحة", "هالاسبوع", "هالشهر", "اول الشهر", "اخر الشهر"]
WHO_EN = ["with my friends", "with my family", "for my sister", "for my brother", "for my mom", "for my dad", "for the kids", "for my wife",
          "for my husband", "for my son", "for my daughter", "for myself", "for the house", "with colleagues", "for my friend", "near home", "online", "from downtown"]
WHO_AR = ["مع صحابي", "مع العيلة", "لاختي", "لاخويا", "لماما", "لبابا", "للاولاد", "للعيال", "لمراتي", "لجوزي", "لابني", "لبنتي", "لنفسي", "للبيت",
          "مع زمايلي", "لصاحبي", "جنب البيت", "اونلاين", "مع الاهل", "من وسط البلد", "مع اخويا"]
MONEY_EN = ["egp", "pounds", "le", "sar", "riyals", "aed", "dirhams", "dollars", "usd", ""]
MONEY_AR = ["جنيه", "ج", "ريال", "درهم", "دينار", ""]
ADJECTIVE = re.compile(r"^(a|an|the|my|this month's|some)\s+")


def words(text):
    return [w.strip() for w in text.split(",") if w.strip()]


def amount(rng):
    return str(rng.choice([rng.randint(5, 99), rng.randrange(100, 1000, 5), rng.randrange(1000, 20000, 50)]))


def join(*parts):
    return " ".join(p for p in parts if p)


def ends(rng, times, people):
    """Nothing, a time, a person, or both."""
    return join(rng.choice(people) if rng.random() < 0.3 else "", rng.choice(times) if rng.random() < 0.35 else "")


def english(rng, verbs, thing, income):
    end, money = ends(rng, TIME_EN, WHO_EN), join(amount(rng), rng.choice(MONEY_EN))
    short = ADJECTIVE.sub("", thing)
    if not verbs:
        return join(thing, end if rng.random() < 0.6 else money)
    said = join(rng.choice(["", "", "", "i", "we", "just"]), rng.choice(verbs), thing)
    if income:
        forms = [join(said, end), join(short, end), join(said, money), short, join(money, "from", thing), join(said, "of", money)]
    else:
        forms = [join(said, end), join(said, end), join(short, end), short, join(said, "for", money), join(short, money),
                 join("paid", money, "for", thing, end), join("paid for", thing, end), join("spent", money, "on", thing), join(thing, "cost me", money)]
    return rng.choice(forms)


def arabic(rng, verbs, thing, income):
    end, money = ends(rng, TIME_AR, WHO_AR), join(amount(rng), rng.choice(MONEY_AR))
    if not verbs:
        return join(thing, end if rng.random() < 0.6 else money)
    verb = rng.choice(verbs)
    # "ل" and "ب" join the next word: تبرعت ل + الجمعية = تبرعت للجمعية
    if verb.endswith((" ل", " ب")):
        joined = "لل" + thing[2:] if verb[-1] == "ل" and thing.startswith("ال") else verb[-1] + thing
        said = join(verb[:-2], joined)
    else:
        said = join(verb, thing)
    if income:
        forms = [join(said, end), join(said, end), join(thing, end), thing, join(said, money), join(thing, money)]
    else:
        forms = [join(said, end), join(said, end), join(said, end), join(thing, end), thing, join(said, "ب", money), join(said, "ب" + money),
                 join(thing, money), join("دفعت", money, rng.choice(["في", "على", "عشان"]), thing), join("صرفت", money, "على", thing)]
    return rng.choice(forms)


def mixed(rng, verbs, thing):
    short = ADJECTIVE.sub("", thing)
    return rng.choice([
        join(rng.choice(verbs), short, ends(rng, TIME_AR, WHO_AR)),
        join(rng.choice(verbs), short, "ب", amount(rng), rng.choice(MONEY_AR)),
        join("دفعت", amount(rng), rng.choice(MONEY_AR), rng.choice(["في", "على"]), short),
        join(short, ends(rng, TIME_AR, WHO_AR)),
    ])


def typo(rng, text):
    """One wrong letter, as people type."""
    i = rng.randrange(len(text) - 1)
    return rng.choice([text[:i] + text[i + 1:], text[:i] + text[i] + text[i:], text[:i] + text[i + 1] + text[i] + text[i + 2:]])


def make(per_thing=PER_THING, seed=SEED, lexicon=LEXICON):
    """Rows of (sentence, category, thing). `thing` lets the tests hide some things from the training."""
    rng, rows = random.Random(seed), []
    for category, groups in lexicon.items():
        income, mix = category == "Income", words(MIXED_VERBS[category])
        # The same number of sentences for every category, however many things it has
        things = sum(len(words(g[1])) + len(words(g[3])) for g in groups)
        times = max(4, round(per_thing * 280 / things))
        for verbs_en, things_en, verbs_ar, things_ar in groups:
            for thing in words(things_en):
                for _ in range(times):
                    use_mixed = verbs_en and rng.random() < 0.3
                    rows.append((mixed(rng, mix, thing) if use_mixed else english(rng, words(verbs_en), thing, income), category, thing))
            for thing in words(things_ar):
                rows += [(arabic(rng, words(verbs_ar), thing, income), category, thing) for _ in range(times)]
    rows = [(typo(rng, t) if len(t) > 8 and rng.random() < 0.08 else t, c, thing) for t, c, thing in rows]
    return pd.DataFrame(rows, columns=["transaction_description", "category", "thing"]).drop_duplicates("transaction_description")


def main():
    df = make().sample(frac=1, random_state=SEED)
    df[["transaction_description", "category"]].to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"{len(df)} sentences saved to {OUT}")
    print(df["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
