import { test, expect } from '@playwright/test';
import { login, STUDENT_A } from './helpers';

/**
 * E2E-04（负向）：已采纳的问题不允许继续回答
 * 业务规则：QA-2002「问题已采纳答案，不能继续回答」
 * 断言点：页面给出明确拒绝提示，且回答区没有新增内容
 *
 * 种子问题「红黑树插入新节点后为什么必须旋转？」已被采纳，用它做负向用例。
 */
test('E2E-04 已采纳的问题不能继续回答，界面给出拒绝提示', async ({ page }) => {
  await login(page, STUDENT_A);

  await page.goto('/');
  await page.getByPlaceholder('搜索问题').fill('红黑树');
  const hit = page.locator('a.qtitle').first();
  await expect(hit).toBeVisible({ timeout: 20_000 });
  await hit.click();
  await expect(page).toHaveURL(/\/questions\/\d+$/);

  const marker = `E2E不应出现的回答${Date.now()}`;
  await page.locator('textarea').fill(`${marker}`);
  await page.getByRole('button', { name: '提交回答' }).click();

  // 1) 出现错误提示（包含业务拒绝的含义）
  const alert = page.locator('[role="alert"]').first();
  await expect(alert).toBeVisible({ timeout: 20_000 });
  await expect(alert).toContainText(/采纳|不能继续回答/);

  // 2) 回答区没有新增该内容
  await expect(page.locator('div[id^="answer-"]').filter({ hasText: marker })).toHaveCount(0);
});
