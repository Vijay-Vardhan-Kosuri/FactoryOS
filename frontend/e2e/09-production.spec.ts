import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('production page lists production orders and BOMs', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/production');
  await expect(page.getByText('Production Planning & Orders')).toBeVisible();
  await page.getByText('Bills of Materials').click();
});
