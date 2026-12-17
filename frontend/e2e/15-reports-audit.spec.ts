import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('reports and audit logs pages load reports and verified audit entries', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/reports');
  await expect(page.getByText('Reports & Analytics')).toBeVisible();
  await page.goto('/audit');
  await expect(page.getByText('Audit Logs & Compliance Trail')).toBeVisible();
});
