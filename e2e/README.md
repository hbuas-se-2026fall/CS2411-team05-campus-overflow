# 端到端测试（Playwright）

浏览器级端到端测试，覆盖答辩要求的核心用户旅程：注册登录、发布问题、搜索回答、采纳答案。

## 前置条件

1. 后端以 demo profile 运行在 `http://localhost:8080`（提供演示账号与种子数据）；
2. 前端运行在 `http://localhost:5173`。

```bash
# 仓库根目录
docker compose up -d mysql redis
cd backend && mvn spring-boot:run -pl co-bootstrap -Dspring-boot.run.profiles=dev
# 另开终端
cd frontend && npm run dev
```

## 安装与运行

```bash
cd e2e
npm install
npx playwright test                 # 跑全部用例
npx playwright test --headed        # 可视化观察
npm run test:repeat                 # 每条用例连续运行 10 次（稳定性统计）
npx playwright show-report          # 查看 HTML 报告
```

默认使用 Windows 自带的 Microsoft Edge（`channel: msedge`），无需下载 Chromium。如需使用其他浏览器：

```bash
E2E_CHANNEL=chrome npx playwright test
npx playwright install chromium && E2E_CHANNEL=chromium npx playwright test
```

前端不在默认端口时：

```bash
E2E_BASE_URL=http://localhost:4173 npx playwright test
```

## 用例清单

| 编号 | 用户旅程 | 断言点 |
| --- | --- | --- |
| E2E-01 | 注册（唯一学号）→ 自动登录 → 发布带标签的问题 | 跳转到问题详情，问题出现在问题列表 |
| E2E-02 | 学生账号登录 → 搜索“红黑树” → 打开问题 → 提交回答 | 搜索结果命中，回答内容出现在详情页 |
| E2E-03 | 学生 B 回答问题 → 提问者采纳 | 回答可见，采纳后显示“已采纳” |

## 数据隔离

每个用例使用带时间戳的唯一账号或唯一内容，重复运行不会互相污染；E2E-03 通过两个独立的浏览器上下文模拟两名用户。

## 运行结果记录

答辩测试报告的“连续运行 10 次通过数”一列，取自：

```bash
npm run test:repeat
```

输出中每条用例的 `passed` 次数即为 x/10。
