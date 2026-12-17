import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Self-healing: AI (Claude) demo-v2.html-ийн DOM-оос санал болгосон локатор (prompts/ajil3.md).
// Зөвхөн v2 дээр ажиллуулна:  DEMO=demo-v2.html npx playwright test -g self-healing
test(`self-healing локатор (AI санал) — ${DEMO}`, async ({ page }) => {
  test.skip(DEMO !== 'demo-v2.html', 'AI-ийн локатор зөвхөн demo-v2.html-д зориулагдсан');
  await page.goto(pageUrl(DEMO));
  await page.locator('form.auth-form button.btn-primary').click();
});

// Семантик локатор: хэрэглэгчид харагдах role + нэрээр хайна — v1, v2 хоёуланд ногоон.
//   npx playwright test -g семантик
//   DEMO=demo-v2.html npx playwright test -g семантик
test(`семантик локатор getByRole — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
