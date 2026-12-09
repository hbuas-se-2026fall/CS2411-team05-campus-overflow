# D5 Git 协作报告

> 团队：CS2411-team05 ｜ 项目：CampusOverflow（校园版 Stack Overflow）
> 仓库：https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow
> 统计截止：2026-12-09（develop 合并 PR #50 之后）

## 1 仓库基本信息

| 项目 | 内容 |
| --- | --- |
| 仓库地址 | `git@github.com:hbuas-se-2026fall/CS2411-team05-campus-overflow.git` |
| 默认分支 | `develop` |
| 发布分支 | `main`（仅接受来自 `develop` 的发布 PR） |
| 历史标签 | `v0.1.0` = `39b583f`（Lab3 DDD 合并，10-24 15:55）、`v0.2.0` = `43f1cc9`（Lab4 文档合并，10-24 21:52）、`v0.3.0` = `b591a9d`（声誉查询层，10-27 20:17）、`v0.9.0` = `f5db08b`（Lab6 收口，10-27 21:35）、`v1.0.0` = `bfc0ae5`（develop → main 发布，11-04 14:46）、`v1.0-final`（答辩版） |
| PR 总数 | 50（#1–#50） |
| Issue 总数 | 45（#1–#45，其中 #8/#9/#10/#11 等仍开放） |
| 提交总数 | 122（全部分支），其中 `main` 上非合并提交 58 个、合并提交 53 个 |

分支保护（`main`）：禁止直接推送，必须通过 PR 合并；`main` 需 2 个审批且必须有 SM/PO 之一；`develop` 需 1 个审批；PR 须关联 Issue 且通过后端构建与验证、前端构建两个 required status check。PR #50 页面显示 `Approvals 0/1 Review required` 才能点击合并，说明规则实际生效。

## 2 分支模型与命名规范

采用"主干 + 短生命周期特性分支"的简化 Git Flow：

| 分支类型 | 命名规则 | 实际样例 |
| --- | --- | --- |
| 长期分支 | `main`、`develop` | — |
| 特性分支 | `feature/task-<Issue 号>-<简述>` | `feature/task-19-bounty`、`feature/task-22-admin-page`、`feature/task-31-docs` |
| 实验分支 | `feature/lab<N>-<主题>` | `feature/lab6-sprint3`、`feature/lab6-t14-reputation-query` |
| 修复分支 | `fix/<问题>` | `fix/frontend-typecheck` |
| 答辩准备分支 | `feature/defense-prep`、`feature/defense-docs` | PR #50 的源分支 |
| 个人补丁分支 | `<用户名>-patch-<序号>` | `Hui0620-patch-1` ~ `Hui0620-patch-4`、`BlairSilas-patch-1` |

约定：一个 Issue 对应一个分支、一个 PR；PR 描述中必须写 `Closes #<Issue 号>`；合并后删除源分支。

## 3 提交规范（Conventional Commits）

格式：`<type>(<scope>): <subject>`，type 取 `feat / fix / docs / test / chore / ci / refactor`，scope 为模块或领域名（`identity`、`question`、`notifications`、`e2e`、`build`、`github`、`adr` 等），subject 用中文说明"做了什么、为什么"。

真实提交示例：

```
feat(notifications): 支持单条通知标记已读（#31）
feat(ux): 前端体验优化：Markdown实时预览、骨架屏与错误重试（#39）
fix(e2e): 用注册按钮反查表单并按字段顺序填写，彻底规避同名字段 id 冲突 (#50)
docs(adr): 修复 ADR 编号混乱：多模块工程改 010、覆盖率门禁改 011、索引补齐唯一（#41）
test(e2e): 接入 CI 端到端流水线，支持每条用例连续运行 10 次 (#50)
chore(build): 领域层覆盖率门禁 0→0.70 + ADR-010 (FF-4)
ci(lab8): CI/CD 质量门禁补全 (#49)
```

提交类型分布（全仓库非合并提交）：docs 22、feat 12、lab6 9、fix 5、chore 2、ci 1、test 1、lab4/lab5 各 1、未遵循规范 4。规范覆盖率约 93%（54/58），4 条早期未规范的提交集中出现在 10-22 项目初始化阶段。

## 4 成员贡献统计

统计口径：`git shortlog -sne --no-merges main`，并通过仓库根目录 `.mailmap` 将同一成员的多台设备、多个邮箱身份归并。

| 成员 | 角色 | 非合并提交 | 主要贡献 |
| --- | --- | --- | --- |
| 吴梦瑶 | PO | 18 | 需求与用例、lab3 DDD 分层、lab4 文档、GitHub 模板与 ADR、答辩材料与 E2E |
| 张丰舒 | Developer | 17 | 问答与通知领域实现、搜索与悬赏、前端体验优化 |
| 张馨月 | Developer | 15 | 管理端页面、错误边界、UI 打磨、前端构建修复 |
| 秦慧慧 | SM | 8 | 评审与流程保障、CI 质量门禁、回顾与文档补全 |

![成员贡献](D5-git/contributors.png)

说明：`main` 上的非合并提交为 58 个，`develop` 上为 67 个，差额来自 PR #50 引入的答辩准备提交（尚未合入 `main`）。合并提交不计入个人贡献，避免重复计数。

身份归并说明：历史提交中出现过 `WMY-2006`、`3373841576`、`3373841576@@qq.com`（双 `@` 的笔误邮箱）、`Hui0620`/`Qinhuihui`、`BlairSilas`/`zhangfengshu`、`applepuppy-cc`/`zhangxinyue101` 等 10 个作者标识，`.mailmap` 按真实姓名归并为 4 人，未改写任何历史提交。

## 5 关键命令与输出

```bash
# 成员贡献（已应用 .mailmap）
git shortlog -sne --no-merges main
#    18  吴梦瑶 <3373841576@qq.com>
#    17  张丰舒 <1550132235@qq.com>
#    15  张馨月 <2253087187@qq.com>
#     8  秦慧慧 <2949207248@qq.com>

# 提交总数
git rev-list --count main        # 111（含合并）
git rev-list --count --merges main   # 53

# 提交类型分布
git log --no-merges --pretty=format:'%s' main | cut -d: -f1 | sort | uniq -c | sort -rn

# 分支清单
git branch -r

# 标签与里程碑
git tag -l --sort=creatordate
```

## 6 代码评审实践

所有代码变更经 PR 合入，评审人为 SM 秦慧慧（`CODEOWNERS` 指定）；PO 吴梦瑶交叉评审文档与配置类变更。PR #46–#50 的评审记录均为 `APPROVED`。

需要如实说明的一点：现有评审以"整体 Approve"为主，缺少行内（line comment）讨论，这是本组评审流程的薄弱环节。下面两个例子是真正发生了"评审意见 → 实质性修改 → 复审通过"的完整闭环。

### 例 1：PR #50 首轮评审后驳回重做（E2E 稳定性）

- 首轮提交 `f785048` 接入 E2E 后，CI 的"端到端测试"连续四轮失败；评审意见为：不能靠降低验证强度让流水线变绿，必须定位真实原因并保留"每条用例连续运行 10 次"的强度。
- 修改过程：`8c5d901` 修正产物名 `campus-overflow.jar`（连带修复 `deploy/backend.Dockerfile`）→ `a80fa73` 适配 antd 两字按钮自动插空格 → `9e28fe1` 限定激活标签页 → `ecad555` 改为"用注册按钮反查所属表单、按字段顺序填写"，单次运行全绿。
- 复审：连续运行 10 次仍失败（9 次），评审要求继续排查而非回退强度；最终 `afd5d53` 定位到"昵称唯一约束导致 409"，改为毫秒时间戳后 30 次运行全绿，PR 获 Approve 合并。

### 例 2：PR #41 ADR 编号混乱的纠正

- 评审指出多模块工程拆分后 ADR 编号重复（两个 010、索引与实际文件不一致），属于"文档与代码不同步"。
- 修改：多模块工程 ADR 改 010、覆盖率门禁 ADR 改 011、重建索引并保证编号唯一，提交为 `docs(adr): 修复 ADR 编号混乱…（#41）`。
- 复审通过后合并，此后新增 ADR 均要求同步更新索引。

## 7 提交时间分布

![提交时间分布](D5-git/commit-timeline-weekly.png)

按周聚合的 122 次提交分布为：10/19 周 37 次（项目初始化、Lab1–Lab5 骨架）、10/26 周 69 次（Lab6 多模块拆分、声誉与悬赏、CI 门禁，对应 v0.3.0 与 v0.9.0）、11/02 周 6 次（v1.0.0 收口）、12/07 周 10 次（答辩材料与 E2E）。

需要如实披露：代码提交高度集中在 2026-10-22 至 11-04，此后仅有零星提交，12 月的提交全部来自答辩准备。原因有两方面：一是课程前期（Lab1–Lab8 之前）的工作以需求分析、领域建模和接口契约文档为主，未产生代码提交；二是团队在 10 月下旬采用集中攻坚的方式推进，没有形成"每周稳定产出"的节奏。这一节奏问题已在 Sprint 回顾中记录，改进措施见第 9 节。

## 8 一次集成失败复盘：E2E 流水线 409 事件

**现象**：PR #50 提交 `3d0186f` 触发 CI，端到端测试 30 次运行中 21 通过、9 失败。失败全部集中在 E2E-01（注册 → 登录 → 发布问题），每条精确耗时 16.1 秒（等于 `toHaveURL` 的 15 秒超时），第 1 轮通过、第 2–10 轮全部失败。

**定位过程**：

1. 先查后端是否对注册做了限流——`co-identity` 模块只有 `LoginThrottle`（登录失败限流），注册接口无频率限制，排除限流。
2. 从 CI 归档物 `e2e-report` 中取出 Playwright trace，读取 `1-trace.network` 的请求记录：`POST /api/v1/auth/register` 返回 **409**，响应体为 `{"status":409,"detail":"该昵称已被使用","code":"ID-2002"}`。
3. 对照用例代码确认：注册表单的昵称写死为 `E2E验收`，而后端昵称是全局唯一字段，因此第一次注册成功，之后每次都被拒绝。

**根因**：测试数据不具备唯一性。用例已经把学号做成 `e2e + 时间戳`，却漏掉了同样受唯一约束的昵称。

**修复**：学号与昵称统一使用完整毫秒时间戳（`E2E验收 + Date.now()`），并把原有的"取后 9 位"改为全 13 位——后者会在 100 秒周期上重复，10 次连续运行（每轮约 16 秒）恰好会撞上。

**验证**：修复后 CI run `48242706255` 端到端测试 4 分 06 秒完成，**30 次运行全部通过、0 失败**，整体流水线绿色。

**教训**：① 凡是受唯一约束的字段，测试数据都必须唯一，不能只盯主键；② 失败日志要看到 HTTP 状态码与响应体，只看"URL 没跳转"会误判为前端问题；③ 降低验证强度（把 10 次改回 1 次）只能让流水线变绿，不能解决缺陷，这一点在评审中被明确否定。

## 9 现存问题与改进

| 问题 | 影响 | 改进措施 |
| --- | --- | --- |
| 评审缺少行内评论 | 评审深度不足，问题发现偏晚 | 后续 PR 要求至少 1 条针对具体代码行的评论，PR 模板已加自检项 |
| 提交时间集中 | 无法体现持续迭代 | 每个 Sprint 至少保证每周 3 次有效提交，SM 每周检查 |
| 历史身份分裂 | 贡献统计失真 | 已加 `.mailmap` 归并；新成员首次提交前统一配置 `user.name/user.email` |
| 4 条早期提交未遵循规范 | 规范覆盖率 93% | 项目初始化阶段即引入 commitlint 或 PR 模板提醒 |
