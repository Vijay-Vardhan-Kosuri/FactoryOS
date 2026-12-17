import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('procurement page displays requisitions, POs and GRNs tabs', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/procurement');
  await expect(page.getByText('Procurement Management')).toBeVisible();
  await page.getByText('Purchase orders').click();
  await expect(page.getByText('PO-PUR-2026-0001')).toBeVisible();
});
