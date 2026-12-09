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
  await page.getByLabel('学号 / 工号', { exact: true }).fill(username);
  await page.getByLabel('密码', { exact: true }).fill(password);
  // antd 会给两字按钮自动插入空格（“登录”→“登 录”），用正则兼容
  await page.getByRole('button', { name: /^登\s*录$/ }).click();
  await expect(page).toHaveURL(/\/questions/, { timeout: 15_000 });
}

// 用完整毫秒时间戳，避免 10 次连续运行时学号/昵称在百秒周期上撞车
function uniqueSuffix() {
  return `${Date.now()}`;
}

test.describe('CampusOverflow 端到端', () => {
  test('E2E-01 注册 → 登录 → 发布问题，问题出现在列表首位', async ({ page }) => {
    const suffix = uniqueSuffix();
    const username = `e2e${suffix}`;
    const title = `E2E 自动化验收问题 ${suffix}`;

    await page.goto('/login');
    await page.getByRole('tab', { name: '注册' }).click();

    // 登录与注册表单字段同名，antd 生成重复 id，label 的 for 会指向另一个表单里的输入框。
    // 因此用“注册并登录”按钮反查所属表单，再按字段顺序填写，规避 id 冲突。
    const regForm = page
      .locator('form')
      .filter({ has: page.getByRole('button', { name: '注册并登录' }) });
    const regInputs = regForm.locator('input');
    await regInputs.nth(0).fill(username);
    await regInputs.nth(1).fill('E2ePass123');
    // 昵称在后端全局唯一，连续运行必须每次不同，否则第 2 轮起会 409「该昵称已被使用」
    await regInputs.nth(2).fill(`E2E验收${suffix.slice(-5)}`);
    await regInputs.nth(3).fill(`${username}@campus.edu.cn`);
    await regForm.getByRole('button', { name: '注册并登录' }).click();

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

  test('E2E-03 学生提问 → 他人回答 → 提问者采纳 → 显示已采纳', async ({ browser }) => {
    const suffix = uniqueSuffix();
    const title = `E2E 采纳链路验证 ${suffix}`;
    const answer = `为采纳链路准备的回答 ${suffix}：同类调用绕过代理，事务注解不生效。`;

    // ① 提问者（2023003 小刚）新建一个唯一问题，保证重复运行时采纳状态互不干扰
    const ownerCtx = await browser.newContext();
    const owner = await ownerCtx.newPage();
    await login(owner, '2023003');
    await owner.goto('/questions/new');
    await owner.getByLabel('标题（10–150 字，尽量具体）').fill(title);
    await owner
      .getByPlaceholder('支持 Markdown')
      .fill('该问题由端到端测试自动创建，用于验证“回答 → 采纳”链路是否贯通。');
    await owner.getByPlaceholder('数据结构 红黑树').fill('e2e 自动化');
    await owner.getByRole('button', { name: '发布问题' }).click();
    await expect(owner).toHaveURL(/\/questions\/\d+/, { timeout: 15_000 });
    const questionUrl = owner.url();
    await ownerCtx.close();

    // ② 回答者（2023002 小红）在该问题下提交回答
    const answererCtx = await browser.newContext();
    const answerer = await answererCtx.newPage();
    await login(answerer, '2023002');
    await answerer.goto(questionUrl);
    await answerer.getByPlaceholder('支持 Markdown，代码请使用').fill(answer);
    await answerer.getByRole('button', { name: '提交回答' }).click();
    await expect(answerer.getByText(answer).first()).toBeVisible({ timeout: 15_000 });
    await answererCtx.close();

    // ③ 提问者回来采纳（该问题仅一条回答，采纳按钮唯一）
    const ownerCtx2 = await browser.newContext();
    const owner2 = await ownerCtx2.newPage();
    await login(owner2, '2023003');
    await owner2.goto(questionUrl);
    await expect(owner2.getByText(answer).first()).toBeVisible({ timeout: 15_000 });
    await owner2.getByRole('button', { name: '采纳此回答' }).first().click();
    await expect(owner2.getByText('已采纳').first()).toBeVisible({ timeout: 15_000 });
    await ownerCtx2.close();
  });
});
