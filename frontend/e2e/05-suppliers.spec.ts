import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('suppliers page loads seeded suppliers', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/suppliers');
  await expect(page.getByText('Supplier Management')).toBeVisible();
  await expect(page.getByText('Bharat Precision Steels Ltd')).toBeVisible();
});
