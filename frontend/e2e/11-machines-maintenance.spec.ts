import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('machines and maintenance pages display equipment and work orders', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/machines');
  await expect(page.getByText('Machine & Equipment Management')).toBeVisible();
  await page.goto('/maintenance');
  await expect(page.getByText('Maintenance Management')).toBeVisible();
});
