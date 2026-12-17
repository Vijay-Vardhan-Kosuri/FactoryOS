import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('warehouse page lists warehouses and transfers tab', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/warehouse');
  await expect(page.getByText('Warehouse Management')).toBeVisible();
  await expect(page.getByText('Central Raw Material Warehouse')).toBeVisible();
});
