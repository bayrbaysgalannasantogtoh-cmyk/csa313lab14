#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ---------------------------------------------------------------- туслах хэсэг
# Нүдэнд ижил харагддаг латин үсгийг кирилл рүү буулгана (зөвхөн орлуулагч утга
# таних үед). Жишээ: «байхгvй»-ийн латин v нь кирилл ү биш.
LOOKALIKE = str.maketrans({
    "v": "ү", "a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у",
})
PLACEHOLDERS = {"-", "0", "мэдээлэл байхгүй"}

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")

JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
    "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер",
}
EDUCATIONS = {"Бакалавр", "Магистр", "Доктор"}

STALE_BEFORE = date(2024, 9, 1)     # updated_at < энэ огноо → хуучирсан (as-of - 2 жил)

STAFF_ID_RE = re.compile(r"S\d{5}")
EMAIL_RE = re.compile(r"[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\d{4}")
ROOM_RE = re.compile(r"\d{3}[а-яёөү]?")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")


def is_placeholder(v):
    """'-', '0', 'мэдээлэл байхгүй' (латин look-alike үсэгтэй хувилбарыг оруулаад)."""
    return v.strip().translate(LOOKALIKE).lower() in PLACEHOLDERS


def has_value(v):
    """Хоосон ч биш, орлуулагч ч биш (зөвхөн ийм үед Validity шалгана)."""
    return v.strip() != "" and not is_placeholder(v)


def parse_date(v):
    """YYYY-MM-DD хэлбэртэй, бодит огноо бол date, эс бөгөөс None."""
    if not DATE_RE.fullmatch(v):
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: өмнөх мөртэй бүх талбараараа ижил. U2: нэг staff_id өөр овог/нэртэй хүнд."""
    found = []
    seen = set()
    names_by_id = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)

        who = (r["lastname"], r["firstname"])
        known = names_by_id.setdefault(r["staff_id"], [])
        if known and who not in known:
            found.append((n, "U2 staff_id өөр овог/нэртэй хүнд давхар олгогдсон"))
        known.append(who)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """CP1: заавал талбар хоосон. CP2: орлуулагч утга (-, 0, мэдээлэл байхгүй, зөвхөн зай)."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            v = r[col]
            if v.strip() == "":
                found.append((n, f"CP1 {col} хоосон"))
            elif is_placeholder(v):
                found.append((n, f"CP2 {col} орлуулагч утга {v!r}"))
        for col in OPTIONAL:
            v = r[col]
            # заавал биш талбар үнэхээр хоосон бол зөрчил биш; зөвхөн зай / орлуулагч бол зөрчил
            if v != "" and (v.strip() == "" or is_placeholder(v)):
                found.append((n, f"CP2 {col} орлуулагч утга {v!r}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат шалгалт — ЗӨВХӨН утга байгаа үед (хоосон/орлуулагч нь Completeness)."""
    found = []
    for n, r in rows:
        if has_value(r["staff_id"]) and not STAFF_ID_RE.fullmatch(r["staff_id"]):
            found.append((n, f"V1 staff_id формат буруу {r['staff_id']!r}"))

        email = r["email"]
        if has_value(email):
            if re.search(r"[;,\s]", email.strip()):
                found.append((n, f"V2 нэг нүдэнд олон и-мэйл {email!r}"))
            elif not EMAIL_RE.fullmatch(email):
                found.append((n, f"V3 и-мэйл формат буруу {email!r}"))

        phone = r["ext_phone"]
        if has_value(phone) and not PHONE_RE.fullmatch(phone):
            found.append((n, f"V4 ext_phone яг 4 орон биш {phone!r}"))

        room = r["room"]
        if has_value(room) and not ROOM_RE.fullmatch(room):
            found.append((n, f"V5 room формат буруу {room!r}"))

        hire = r["hire_date"]
        if has_value(hire):
            d = parse_date(hire)
            if d is None:
                found.append((n, f"V6 hire_date YYYY-MM-DD бодит огноо биш {hire!r}"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date as-of ({AS_OF}) огнооноос хойш {hire!r}"))

        upd = r["updated_at"]
        if has_value(upd) and parse_date(upd) is None:
            found.append((n, f"V8 updated_at YYYY-MM-DD бодит огноо биш {upd!r}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """CS1/CS2: нэр (кирилл, илүү зайгүй). CS3/CS4: хяналттай жагсаалт (яг таарах)."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if not has_value(v):
                continue
            if any(not (CYRILLIC_RE.fullmatch(ch) or ch == "-" or ch.isspace()) for ch in v):
                found.append((n, f"CS1 {col}-д кирилл бус тэмдэгт {v!r}"))
            if v != v.strip() or any(ch.isspace() for ch in v.strip()):
                found.append((n, f"CS2 {col}-д илүү зай {v!r}"))
        if has_value(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"CS3 job_title жагсаалтаас гадуур {r['job_title']!r}"))
        if has_value(r["education"]) and r["education"] not in EDUCATIONS:
            found.append((n, f"CS4 education жагсаалтаас гадуур {r['education']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id лавлахад байхгүй. A2: unit_name нь лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if not has_value(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} units.csv-д байхгүй"))
        elif has_value(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 unit_name {r['unit_name']!r} ≠ лавлах {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 (as-of-аас 2 жилээс илүү өмнө). 2024-09-01 өөрөө хуучраагүй."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"]) if has_value(r["updated_at"]) else None
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан {r['updated_at']}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
