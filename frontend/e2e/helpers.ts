import { Page } from '@playwright/test';

export async function loginAsSuperAdmin(page: Page) {
  await page.goto('/login');
  await page.fill('input[type="email"]', 'admin@factoryos.local');
  await page.fill('input[type="password"]', 'FactoryOS@Admin2026!');
  await page.click('button[type="submit"]');
  await page.waitForURL('**/dashboard');
}
