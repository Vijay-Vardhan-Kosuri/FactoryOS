import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('workforce and costing pages load shifts and cost calculations', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/workforce');
  await expect(page.getByText('Workforce & Shift Management')).toBeVisible();
  await page.goto('/costing');
  await expect(page.getByText('Manufacturing Cost Management')).toBeVisible();
});
