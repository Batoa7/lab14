#!/usr/bin/env python3
"""Ажил 4: users.csv-ийн чанарыг шалгана.

Хэрэглээ: python3 check_data.py users.csv
Мөрийн дугаар: толгой = 1, эхний өгөгдөл = 2.
"""
import csv
import re
import sys
from collections import defaultdict

FIELDS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            problems.append(f"Толгой мөр буруу: {reader.fieldnames} (хүлээгдэж буй: {FIELDS})")
        rows = list(enumerate(reader, start=2))

    print(f"Мөрийн тоо: {len(rows)}")

    emails = defaultdict(list)
    for n, r in rows:
        # хоосон талбар
        for field in FIELDS:
            if (r.get(field) or "").strip() == "":
                problems.append(f"Мөр {n}: {field} хоосон")

        email = (r.get("email") or "").strip()
        if email:
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: email={email} — формат буруу")
            emails[email.lower()].append(n)

        age = (r.get("age") or "").strip()
        if age:
            try:
                value = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age} — тоо биш")
            else:
                if not 0 < value < 120:
                    problems.append(f"Мөр {n}: age={value} — мужаас гадуур")

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")

    for p in problems:
        print(p)
    print(f"Нийт асуудал: {len(problems)}")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    check(sys.argv[1])
