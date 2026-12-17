import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('work orders page displays shop-floor work orders', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/work-orders');
  await expect(page.getByText('Shop-Floor Work Orders')).toBeVisible();
});
