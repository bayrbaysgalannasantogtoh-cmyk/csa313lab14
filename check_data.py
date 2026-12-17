#!/usr/bin/env python3
"""Ажил 4: users.csv-ийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]

Шалгана: мөрийн тоо, и-мэйлийн давхардал, и-мэйлийн формат,
насны муж (0 < age < 120), хоосон талбар.
Мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2.
"""
import csv
import re
import sys
from collections import defaultdict

COLUMNS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def check(path, expected_rows=EXPECTED_ROWS):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header != COLUMNS:
            problems.append(f"Мөр 1: толгой буруу {header}, хүлээгдсэн {COLUMNS}")
        rows = list(reader)

    # мөрийн тоо
    if len(rows) != expected_rows:
        problems.append(f"Мөрийн тоо {len(rows)}, хүлээгдсэн {expected_rows}")

    emails = defaultdict(list)
    for n, cells in enumerate(rows, start=2):
        if len(cells) != len(COLUMNS):
            problems.append(f"Мөр {n}: баганын тоо {len(cells)}, хүлээгдсэн {len(COLUMNS)}")
            cells = (cells + [""] * len(COLUMNS))[: len(COLUMNS)]
        rec = dict(zip(COLUMNS, cells))

        # хоосон талбар
        for col in COLUMNS:
            if rec[col].strip() == "":
                problems.append(f"Мөр {n}: {col} хоосон")

        # и-мэйл
        email = rec["email"].strip()
        if email:
            emails[email.lower()].append(n)
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: и-мэйл формат буруу — {email}")

        # нас
        age = rec["age"].strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age} — тоо биш")
            else:
                if not (0 < a < 120):
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур")

    for email, nums in emails.items():
        if len(nums) > 1:
            problems.append(f"Мөр {', '.join(map(str, nums))}: {email} давхардсан")

    return len(rows), problems


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]")
    expected = int(sys.argv[2]) if len(sys.argv) == 3 else EXPECTED_ROWS
    count, problems = check(sys.argv[1], expected)
    print(f"Файл: {sys.argv[1]} — өгөгдлийн мөр: {count}")
    for p in sorted(problems, key=lambda s: (0 if s.startswith("Мөрийн") else 1, s)):
        print(" ", p)
    print(f"Асуудлын тоо: {len(problems)}")
    sys.exit(1 if problems else 0)
