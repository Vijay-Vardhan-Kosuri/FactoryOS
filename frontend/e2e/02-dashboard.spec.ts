import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('executive dashboard displays KPIs and department filter', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await expect(page.getByText('Total Production Output')).toBeVisible();
  await expect(page.getByLabel('Filter by department')).toBeVisible();
});
