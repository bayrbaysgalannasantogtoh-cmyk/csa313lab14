# Ажил 3 — Self-healing ба семантик локатор

**AI:** Claude (Anthropic), Claude Sonnet 5.5 — 2026-12-17

## Prompt (demo-v2.html-ийн DOM-той)

```
Playwright тест `page.locator('#loginBtn').click()` нь demo-v2.html дээр
TimeoutError өгч унаж байна (#loginBtn элемент алга болсон). Доорх шинэ DOM-д
эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго.
Итгэлцлийн үндэслэлээ тайлбарла (ямар шинж чанарт найдаж буй, хэр тогтвортой).

--- demo-v2.html ---
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
--- төгсгөл ---
```

## AI-ийн санал

**Санал болгосон локатор:** `page.locator('form.auth-form button.btn-primary')`

**Итгэлцэл: ~85%**

Үндэслэл:
- `#loginBtn` алга болсон ч v2-д нэг л `<button type="submit">` бий; `form.auth-form` дотор `btn btn-primary` класстай.
- `form.auth-form button.btn-primary` нь тухайн хуудсанд ганц элементтэй таарна (strict mode-д алдаа өгөхгүй).
- Сул тал: `btn`, `btn-primary`, `auth-form` нь ДИЗАЙНЫ (CSS) классууд. Дараагийн redesign-д дахин нэр нь солигдож болно. ID-ийн адил бизнесийн утгагүй.
- Илүү тогтвортой хувилбар: товчны текст «Нэвтрэх» (хэрэглэгчид харагддаг) эсвэл role=button — гэхдээ энэ нь «self-healing» биш, семантик локатор.

Өөр хувилбарууд (ширхэгчилсэн): `button[type="submit"]` (~70%, формд нэмэлт submit товч нэмэгдвэл эвдэрнэ), `text=Нэвтрэх` (~75%, текст олон газар давтагдаж болно).
