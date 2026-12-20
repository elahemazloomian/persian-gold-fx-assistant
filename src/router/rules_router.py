"""Transparent rule-based router (Phase 1 baseline). It only picks a route; it never answers."""
import re

ROUTES = ["rag", "quote", "calculation", "divar", "clarification", "out_of_scope"]

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

OUT_WORDS = ["فردا", "پیش بینی", "بخرم", "بفروشم", "بخریم", "سرمایه گذاری",
             "بیت کوین", "ارز دیجیتال", "سهام", "هوا", "فوتبال"]
DIVAR_WORDS = ["دیوار", "آگهی"]
CALC_WORDS = ["حساب کن", "محاسبه", "چند درصد", "تبدیل کن", "جمع", "ضرب", "تقسیم", "ماشین حساب"]
CALC_PATTERN = re.compile(r"\d+\s*[+\-*/×÷x]\s*\d+")
PRICE_WORDS = ["قیمت", "نرخ", "چنده", "چقدره", "چند است"]
ASSET_WORDS = ["دلار", "یورو", "طلا", "سکه", "درهم", "گرم", "مثقال", "ارز"]
KNOW_WORDS = ["یعنی چی", "یعنی چه", "چیست", "چیه", "چطور", "چگونه", "تفاوت", "فرق", "چرا", "توضیح"]
CONCEPT_WORDS = ["عیار", "اجرت", "دستمزد", "حباب", "ریال", "تومان", "سود"]


def normalize(text):
    text = text.translate(DIGITS)
    text = text.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    text = re.sub(r"[؟?!.،,]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def has_any(text, words):
    return any(word in text for word in words)


def route_question(question):
    text = normalize(question)
    domain = ASSET_WORDS + CONCEPT_WORDS + PRICE_WORDS

    if has_any(text, OUT_WORDS):
        return {"route": "out_of_scope", "reason": "advice, prediction or another topic"}
    if has_any(text, DIVAR_WORDS):  # before "quote": a Divar price is an asking price
        return {"route": "divar", "reason": "mentions Divar or listings"}
    if has_any(text, CALC_WORDS) or CALC_PATTERN.search(text):
        return {"route": "calculation", "reason": "calculation word or arithmetic"}
    if has_any(text, PRICE_WORDS) and has_any(text, ASSET_WORDS):
        return {"route": "quote", "reason": "price word plus asset"}
    if has_any(text, KNOW_WORDS) and has_any(text, domain):
        return {"route": "rag", "reason": "concept question in the domain"}
    if has_any(text, domain):
        return {"route": "clarification", "reason": "domain words but unclear request"}
    return {"route": "out_of_scope", "reason": "no domain words"}
