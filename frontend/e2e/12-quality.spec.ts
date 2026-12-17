import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('quality page displays inspections and NCRs', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/quality');
  await expect(page.getByText('Quality Management & CAPA')).toBeVisible();
  await page.getByText('Non-Conformance Reports (NCR)').click();
});
