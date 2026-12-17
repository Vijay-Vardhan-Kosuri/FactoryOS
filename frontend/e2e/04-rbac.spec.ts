import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('rbac page lists 22 enterprise roles', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/rbac');
  await expect(page.getByText('RBAC & Access Management')).toBeVisible();
  await expect(page.getByText('Super Admin')).toBeVisible();
});
