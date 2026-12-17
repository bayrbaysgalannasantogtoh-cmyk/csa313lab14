# Ажил 2 — Код → нэгжийн тест, зөрүү илрүүлэлт

**AI:** Claude (Anthropic), Claude Sonnet 5.5 — 2026-12-17

## Prompt 1 (validators.py БҮТЭН — спецификаци + код)

```
Доорх validators.py файлыг бүтнээр нь өгч байна: дээд талын docstring нь
БИЗНЕСИЙН СПЕЦИФИКАЦИ, доорх код нь ХЭРЭГЖҮҮЛЭЛТ.
pytest тест бич (parametrize ашигла, зааг утгуудыг заавал оруул).
ЧУХАЛ: код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич — кодын
одоогийн үр дүнд тааруулж болохгүй. Тест бүрийн дээр аль спецификацийн
заалтыг (1-4 / weak-medium-strong) шалгаж буйг тайлбарла.
Спецификаци тодорхойгүй тохиолдлыг тусад нь тэмдэглэ.

--- validators.py (Starter хувилбар, бүтнээр) ---
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
--- төгсгөл ---
```

## AI-ийн гаралтын гол хэсэг

- `tests_ai/test_validators.py` — 38 тест (parametrize-аар тэлсэн; 11 унасан, 27 ногоон — results/pytest-ai-before.txt), бүгд спецификацийн заалттай холбоотой.
- Тест бүр «spec #N» гэж заалтаа тэмдэглэсэн.
- AI тодорхойгүй гэж тэмдэглэсэн хоёр тохиолдол:
  1. `a@.com` — домэйн хэсэгт '.' бий ч түүний өмнө юу ч байхгүй. AI «хүчингүй» гэж таамаглаж тест бичсэн.
  2. `A@TEST.COM` — test.com-ийг том үсгээр бичсэн үед хориглох уу. AI «хориглох ёстой» гэж таамаглаж тест бичсэн.
- Нууц үгийн тестүүд кодтой зөрөхгүй байх нь урьдчилан тодорхой болсон.

## Prompt 2 (ТУРШИЛТ — зөвхөн код, docstring-гүй)

```
Доорх Python кодод pytest тест бич. (Спецификацийг өгөөгүй — зөвхөн функцүүд.)

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True

def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

AI-ийн гаралт: `tests_ai_code_only/test_validators_code_only.py` — кодын ЗАЛГАЛТ гэж үзэж, кодын үр дүнг «зөв» гэж бичсэн
(жишээ нь `is_valid_email("a@b")` → True, `is_valid_email("a@@b")` → True).
Үр дүнг `results/pytest-ai-code-only.txt`-д хадгалсан.
