import { test, expect } from '@playwright/test';
import { login, STUDENT_A, uniqueTitle } from './helpers';

/**
 * E2E-01：登录 → 发布问题 → 首页最新列表出现该问题
 * 对应用户故事：US-004 发布问题
 * 断言点（模板 D 表 16）：问题出现在首页最新列表
 */
test('E2E-01 学生登录后发布带标签的问题，问题出现在首页最新列表', async ({ page }) => {
  const title = uniqueTitle('E2E 冒烟问题');

  await login(page, STUDENT_A);

  await page.getByRole('link', { name: '我要提问' }).click();
  await expect(page).toHaveURL(/\/ask$/);

  await page.locator('form input[maxlength="150"]').fill(title);
  await page.locator('textarea').fill(
    '这是一条端到端测试创建的问题，用于验证「提问 → 列表显示 → 详情查看」的完整链路是否可用。\n\n' +
      '```java\nint e2e = 1;\n```',
  );
  await page.getByPlaceholder('数据结构 红黑树').fill('e2e 冒烟');

  await page.getByRole('button', { name: '发布问题' }).click();

  // 1) 发布后跳转详情页
  await expect(page.locator('h1')).toContainText(title, { timeout: 30_000 });

  // 2) 首页最新列表（默认按最新排序）第一页能找到它
  await page.goto('/');
  await expect(page.locator('a.qtitle', { hasText: title }).first()).toBeVisible({ timeout: 30_000 });
});
