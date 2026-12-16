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

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор. prompts/ajil3.md-ийн "Нөөц 1".
// AI-ийн үндсэн санал getByRole байсан бөгөөд энэ нь доорх семантик тесттэй ижил тул
// self-healing-ийн DOM шинж чанарт (class, type) суурилсан саналыг тусад нь туршив.
test(`self-healing локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  // Хуучин локатор олдохгүй бол AI-ийн "эмчилсэн" локатор руу шилжинэ
  const healed = page.locator('#loginBtn').or(page.locator('form.auth-form button[type="submit"]'));
  await healed.click();
});

// Ажил 3: семантик локатор (role + харагдах нэр)
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
