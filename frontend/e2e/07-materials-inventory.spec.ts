import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('materials and inventory pages display stock and valuation', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/materials');
  await expect(page.getByText('Raw Material Management')).toBeVisible();
  await page.goto('/inventory');
  await expect(page.getByText('Total Raw Material Valuation')).toBeVisible();
});
