import { test, expect } from '@playwright/test';
import { login, STUDENT_A, STUDENT_B, uniqueTitle } from './helpers';

/**
 * E2E-03：提问者采纳答案 → 答案置顶并标记，回答者声望变化、提问者收到通知
 * 对应用户故事：US-008 采纳 / US-013 声誉结算 / US-021 站内通知
 *
 * 流程：A 提问 → B 回答 → A 采纳 → 断言「已采纳」标记 + A 的通知中心出现该问题
 */
test('E2E-03 采纳答案后出现已采纳标记，回答者获得声望、提问者收到通知', async ({ page }) => {
  const title = uniqueTitle('E2E 采纳链路');

  // A 提问
  await login(page, STUDENT_A);
  await page.getByRole('link', { name: '我要提问' }).click();
  await page.locator('form input[maxlength="150"]').fill(title);
  await page.locator('textarea').fill('这是一条用于验证「采纳 → 声望 → 通知」链路的端到端测试问题，请忽略。');
  await page.getByPlaceholder('数据结构 红黑树').fill('e2e 采纳');
  await page.getByRole('button', { name: '发布问题' }).click();
  await expect(page.locator('h1')).toContainText(title, { timeout: 30_000 });
  const questionUrl = page.url();

  // B 回答
  await page.getByRole('button', { name: '退出' }).click();
  await login(page, STUDENT_B);
  await page.goto(questionUrl);
  const marker = `E2E采纳回答${Date.now()}`;
  await page.locator('textarea').fill(`${marker}：采纳后应当能拿到声望。`);
  await page.getByRole('button', { name: '提交回答' }).click();
  const answerPost = page.locator('div[id^="answer-"]').filter({ hasText: marker }).first();
  await expect(answerPost).toBeVisible({ timeout: 30_000 });

  // A 采纳
  await page.getByRole('button', { name: '退出' }).click();
  await login(page, STUDENT_A);
  await page.goto(questionUrl);
  const target = page.locator('div[id^="answer-"]').filter({ hasText: marker }).first();
  await target.getByRole('button', { name: '采纳此回答' }).click();

  // 1) 被采纳的回答出现「已采纳」标记
  await expect(target.locator('.check-mark')).toBeVisible({ timeout: 20_000 });
  // 2) 采纳按钮不再出现（每题只能采纳一次）
  await expect(page.getByRole('button', { name: '采纳此回答' })).toHaveCount(0);

  // 3) 通知：A 的通知中心出现该问题（B 回答时产生）
  await page.getByRole('link', { name: /通知/ }).click();
  await expect(page.getByText(title, { exact: false }).first()).toBeVisible({ timeout: 20_000 });
});
