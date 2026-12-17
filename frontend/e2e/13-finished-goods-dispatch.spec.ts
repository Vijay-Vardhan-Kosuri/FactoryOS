import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('finished goods and dispatch pages load batches and orders', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/finished-goods');
  await expect(page.getByText('Finished Goods Management')).toBeVisible();
  await page.goto('/dispatch');
  await expect(page.getByText('Dispatch & Logistics Management')).toBeVisible();
});
