import { expect, test, type Page } from '@playwright/test';

/**
 * CampusOverflow 端到端用户旅程。
 *
 * 覆盖答辩要求的核心链路：
 *   E2E-01 注册 → 登录 → 发布问题 → 出现在问题列表
 *   E2E-02 搜索 → 打开问题 → 提交回答
 *   E2E-03 学生 B 回答 → 提问者采纳 → 状态变为已采纳
 *
 * 依赖 demo profile 的演示账号（密码统一 Campus2026）与种子数据。
 */

const PASSWORD = 'Campus2026';

async function login(page: Page, username: string, password = PASSWORD) {
  await page.goto('/login');
  await page.getByLabel('学号 / 工号').fill(username);
  await page.getByLabel('密码').fill(password);
  await page.getByRole('button', { name: '登录', exact: true }).click();
  await expect(page).toHaveURL(/\/questions/, { timeout: 15_000 });
}

function uniqueSuffix() {
  return `${Date.now()}`.slice(-9);
}

test.describe('CampusOverflow 端到端', () => {
  test('E2E-01 注册 → 登录 → 发布问题，问题出现在列表首位', async ({ page }) => {
    const suffix = uniqueSuffix();
    const username = `e2e${suffix}`;
    const title = `E2E 自动化验收问题 ${suffix}`;

    await page.goto('/login');
    await page.getByRole('tab', { name: '注册' }).click();

    await page.getByLabel('学号 / 工号（4–20 位）').fill(username);
    await page.getByLabel('密码（至少 8 位）').fill('E2ePass123');
    await page.getByLabel('昵称（2–20 字）').fill('E2E验收');
    await page.getByLabel('校园邮箱').fill(`${username}@campus.edu.cn`);
    await page.getByRole('button', { name: '注册并登录' }).click();

    await expect(page).toHaveURL(/\/questions/, { timeout: 15_000 });

    await page.goto('/questions/new');
    await page.getByLabel('标题（10–150 字，尽量具体）').fill(title);
    await page
      .getByPlaceholder('支持 Markdown')
      .fill('这是端到端测试自动发布的问题，用于验证注册、登录与发布链路是否贯通。');
    await page.getByPlaceholder('数据结构 红黑树').fill('e2e 自动化');
    await page.getByRole('button', { name: '发布问题' }).click();

    await expect(page).toHaveURL(/\/questions\/\d+/, { timeout: 15_000 });
    await expect(page.getByText(title).first()).toBeVisible();

    await page.goto('/questions');
    await expect(page.getByText(title).first()).toBeVisible({ timeout: 15_000 });
  });

  test('E2E-02 搜索 → 打开问题 → 提交回答', async ({ page }) => {
    const suffix = uniqueSuffix();
    const answer = `端到端测试自动回答 ${suffix}：旋转是为了在局部交换后仍保持黑高一致。`;

    await login(page, '2023002');

    const search = page.getByPlaceholder('搜索问题');
    await search.fill('红黑树');
    await search.press('Enter');

    await expect(page.getByText('红黑树插入新节点后为什么必须旋转？').first()).toBeVisible({
      timeout: 15_000,
    });
    await page.getByText('红黑树插入新节点后为什么必须旋转？').first().click();

    await expect(page).toHaveURL(/\/questions\/\d+/);
    await page.getByPlaceholder('支持 Markdown，代码请使用').fill(answer);
    await page.getByRole('button', { name: '提交回答' }).click();

    await expect(page.getByText(answer).first()).toBeVisible({ timeout: 15_000 });
  });

  test('E2E-03 学生回答 → 提问者采纳 → 显示已采纳', async ({ browser }) => {
    const suffix = uniqueSuffix();
    const answer = `为采纳链路准备的回答 ${suffix}：同类调用绕过代理，事务注解不生效。`;

    // 学生 B 在“@Transactional 为什么在同类方法调用时会失效？”下回答
    const answererCtx = await browser.newContext();
    const answerer = await answererCtx.newPage();
    await login(answerer, '2023002');

    await answerer.goto('/questions');
    await answerer.getByText('Spring Boot 中 @Transactional 为什么在同类方法调用时会失效？').first().click();
    await expect(answerer).toHaveURL(/\/questions\/\d+/);
    const questionUrl = answerer.url();

    await answerer.getByPlaceholder('支持 Markdown，代码请使用').fill(answer);
    await answerer.getByRole('button', { name: '提交回答' }).click();
    await expect(answerer.getByText(answer).first()).toBeVisible({ timeout: 15_000 });
    await answererCtx.close();

    // 提问者（2023003 小刚）采纳该回答
    const ownerCtx = await browser.newContext();
    const owner = await ownerCtx.newPage();
    await login(owner, '2023003');
    await owner.goto(questionUrl);

    await expect(owner.getByText(answer).first()).toBeVisible({ timeout: 15_000 });
    await owner.getByRole('button', { name: '采纳此回答' }).last().click();
    await expect(owner.getByText('已采纳').first()).toBeVisible({ timeout: 15_000 });

    await ownerCtx.close();
  });
});
