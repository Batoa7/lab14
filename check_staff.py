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


# ------------------------------------------------------------------ туслах
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # as-of 2026-09-01-ээс 2 жилийн өмнө

# "байхгүй" гарнаас буруу бичигдэх нь: латин v (ү-ийн оронд), латин y
_PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}
_HOMOGLYPH = str.maketrans({"v": "ү", "y": "у"})

CYR_NAME = re.compile(r"^[А-ЯЁӨҮа-яёөү]+(-[А-ЯЁӨҮа-яёөү]+)*$")
LATIN = re.compile(r"[A-Za-z]")
EMAIL = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}$")
MULTI_EMAIL = re.compile(r"[,;\s]")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_placeholder(value):
    """Хоосон, зөвхөн зайтай, '-', '0', 'мэдээлэл байхгүй' (буруу үсэгтэй ч) бол True."""
    v = value.strip().lower().translate(_HOMOGLYPH)
    return v in _PLACEHOLDERS


def parse_date(value):
    """YYYY-MM-DD бодит огноо бол date, эс бөгөөс None."""
    if not DATE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа ижил мөр (доод нь). U2: нэг staff_id өөр хүнд (доод нь)."""
    found = []
    seen = set()
    owner = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue
        seen.add(key)
        person = (r["lastname"].strip(), r["firstname"].strip())
        sid = r["staff_id"]
        if sid in owner and owner[sid][1] != person:
            found.append((n, f"U2 {sid} мөр {owner[sid][0]}-д өөр хүнд олгогдсон"))
        else:
            owner.setdefault(sid, (n, person))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон/орлуулагч. C2: заавал биш талбарт орлуулагч утга."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} хоосон/орлуулагч ({r[f]!r})"))
        for f in OPTIONAL:
            # жинхэнэ хоосон '' нь зөвшөөрөгдөнө (заавал биш), бусад орлуулагч нь зөрчил
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга ({r[f]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Утга байгаа (орлуулагч биш) үед л формат шалгана."""
    found = []
    for n, r in rows:
        sid = r["staff_id"]
        if not is_placeholder(sid) and not re.fullmatch(r"S\d{5}", sid):
            found.append((n, f"V1 staff_id формат ({sid!r})"))
        email = r["email"].strip()
        if not is_placeholder(email):
            if email.count("@") > 1 and MULTI_EMAIL.search(email):
                found.append((n, f"V3 нэг нүдэнд олон email ({email!r})"))
            elif not EMAIL.match(email):
                found.append((n, f"V2 email формат ({email!r})"))
        phone = r["ext_phone"]
        if phone and not is_placeholder(phone) and not re.fullmatch(r"\d{4}", phone):
            found.append((n, f"V4 ext_phone формат ({phone!r})"))
        room = r["room"]
        if room and not is_placeholder(room) and not re.fullmatch(r"\d{3}[а-яёөү]?", room):
            found.append((n, f"V5 room формат ({room!r})"))
        for f in ("hire_date", "updated_at"):
            v = r[f]
            if not is_placeholder(v) and parse_date(v) is None:
                found.append((n, f"V6 {f} огноо биш эсвэл YYYY-MM-DD биш ({v!r})"))
        hd = parse_date(r["hire_date"])
        if hd and hd > AS_OF:
            found.append((n, f"V7 hire_date as-of-оос хойш ({r['hire_date']})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1: нэрэнд латин үсэг. K2: нэрэнд илүү зай. K3/K4: хяналттай жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_placeholder(v):
                continue
            if LATIN.search(v):
                found.append((n, f"K1 {f}-д латин үсэг ({v!r})"))
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {f}-д илүү зай ({v!r})"))
            elif not LATIN.search(v) and not CYR_NAME.match(v):
                found.append((n, f"K1 {f}-д кирилл бус тэмдэгт ({v!r})"))
        jt = r["job_title"]
        if not is_placeholder(jt) and jt not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур ({jt!r})"))
        ed = r["education"]
        if not is_placeholder(ed) and ed not in EDUCATION:
            found.append((n, f"K4 education жагсаалтаас гадуур ({ed!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id лавлахад алга. A2: unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад алга ({uid!r})"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 unit_name {r['unit_name']!r} != {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 бол хуучирсан."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан ({r['updated_at']})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[q] for q in qi)] == 1]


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
