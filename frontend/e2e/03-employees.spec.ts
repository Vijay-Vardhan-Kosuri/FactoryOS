import { test, expect } from '@playwright/test';
import { loginAsSuperAdmin } from './helpers';

test('employees page loads directory and departments tab', async ({ page }) => {
  await loginAsSuperAdmin(page);
  await page.goto('/employees');
  await expect(page.getByText('Users, Employees & Departments')).toBeVisible();
  await page.getByText(/Departments/).click();
});
