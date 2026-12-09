import { Page, expect } from '@playwright/test';

export const STUDENT_A = { username: '2023001', password: 'Campus2026', name: '小明' };
export const STUDENT_B = { username: '2023002', password: 'Campus2026', name: '小红' };
export const STUDENT_C = { username: '2023003', password: 'Campus2026', name: '小刚' };
export const TEACHER = { username: 'T2001', password: 'Campus2026', name: '王老师' };

/** 登录：demo 账号的密码统一为 Campus2026（见 DemoDataSeeder） */
export async function login(page: Page, user: { username: string; password: string }) {
  await page.goto('/login');
  await page.getByLabel('学号 / 工号').fill(user.username);
  await page.getByLabel('密码').fill(user.password);
  await page.locator('button[type="submit"]').click();
  // 登录成功后回到首页，头部出现「我要提问」
  await expect(page.getByRole('link', { name: '我要提问' })).toBeVisible({ timeout: 20_000 });
}

/** 生成唯一标题，避免同一问题被重复创建导致断言串味 */
export function uniqueTitle(prefix: string): string {
  return `${prefix}·E2E-${Date.now()}`;
}

/** 在首页按标题找到并打开问题详情 */
export async function openQuestionByTitle(page: Page, title: string) {
  await page.goto('/');
  await page.getByPlaceholder('搜索问题').fill(title);
  const link = page.locator('a.qtitle', { hasText: title }).first();
  await expect(link).toBeVisible({ timeout: 20_000 });
  await link.click();
  await expect(page.locator('h1')).toContainText(title, { timeout: 20_000 });
}
