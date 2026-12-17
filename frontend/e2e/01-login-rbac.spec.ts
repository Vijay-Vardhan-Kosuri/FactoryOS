import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('super admin can sign in and see executive dashboard', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await expect(page.getByText('Executive Manufacturing Dashboard')).toBeVisible();
});
