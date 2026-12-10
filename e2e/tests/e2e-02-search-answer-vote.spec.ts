import { test, expect } from '@playwright/test';
import { login, STUDENT_A, STUDENT_C } from './helpers';

/**
 * E2E-02：搜索 → 打开详情 → 回答 → 另一位用户投票
 * 对应用户故事：US-019 搜索问题 / US-007 回答 / US-009 投票
 * 断言点：搜索命中；回答出现在回答区；他人投票后该回答票数 +1
 *
 * 用种子数据里「MySQL ngram」这条（未采纳、无人回答），避免与已采纳规则冲突。
 */
test('E2E-02 搜索命中问题，回答后他人投票使票数增加', async ({ page }) => {
  // 小刚回答问题
  await login(page, STUDENT_C);
  await page.goto('/');
  await page.getByPlaceholder('搜索问题').fill('ngram');
  const hit = page.locator('a.qtitle').first();
  await expect(hit).toBeVisible({ timeout: 20_000 });
  await expect(hit).toContainText('ngram');
  await hit.click();
  await expect(page).toHaveURL(/\/questions\/\d+$/);
  const questionUrl = page.url();

  const marker = `E2E回答${Date.now()}`;
  await page.locator('textarea').fill(`${marker}：ngram_token_size 越小索引越大，中文召回越高。`);
  await page.getByRole('button', { name: '提交回答' }).click();

  const answerPost = page.locator('div[id^="answer-"]').filter({ hasText: marker }).first();
  await expect(answerPost).toBeVisible({ timeout: 30_000 });

  // 换另一位同学（小明）投票：自己不能给自己投票，所以必须换人
  await page.getByRole('button', { name: '退出' }).click();
  await login(page, STUDENT_A);
  await page.goto(questionUrl);

  const target = page.locator('div[id^="answer-"]').filter({ hasText: marker }).first();
  const score = target.locator('.votebox b').first();
  const before = Number((await score.innerText()).trim());

  await target.getByRole('button', { name: '赞同' }).click();
  await expect.poll(async () => Number((await score.innerText()).trim()), { timeout: 20_000 }).toBe(before + 1);
});
