# CampusOverflow · 校园问答平台

[![CI](https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow/actions/workflows/ci.yml/badge.svg)](https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow/actions/workflows/ci.yml)

CampusOverflow 是面向本校师生的校园问答社区（校内版 Stack Overflow）。课程问题、技术疑问可以按课程和标签沉淀下来，被检索、被采纳、被复用，而不是散落在各个课程群聊里。

- 团队：CS2411-team05（《软件工程》课程团队项目）｜ 指导教师：胡春阳 ｜ 答辩日期：2026-12-16
- 仓库：<https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow>
- 技术栈：Spring Boot 3 + Java 21（多模块 DDD）/ React + TypeScript + Vite + Ant Design / MySQL 8 + Redis
- 版本：`v1.0-final`（答辩版，已进入功能冻结）
- 答辩材料索引：[docs/defense/README.md](docs/defense/README.md)

## 1. 功能概览

| 模块 | 能力 | 状态 |
| --- | --- | --- |
| 身份与认证 | 学号注册登录、课程与角色（学生 / 教师 / 助教 / 管理员）、教师认证审批 | 完成 |
| 问答（Q&A） | 发布 / 编辑 / 删除问题、回答、评论、投票、采纳最佳答案、悬赏 | 完成 |
| 声誉（Reputation） | 提问回答被采纳计分、徽章、积分账本、排行榜、悬赏托管与结算 | 完成 |
| 发现（Discovery） | 关键词检索（ngram 全文索引）、相似问题推荐、通知与已读 | 完成 |
| 管理 | 内容下架、用户与课程管理 | 完成 |
| 可观测性 | Actuator 健康检查、Prometheus 指标、Grafana 看板 | 完成 |

## 2. 系统架构

采用**模块化单体**：一个进程、一套数据库，按限界上下文划分 Maven 模块，上下文之间只通过 `*-api` 发布语言通信，领域层不依赖任何框架。

```mermaid
graph TB
  Browser["浏览器<br/>React + TypeScript + Ant Design"] -->|REST / JSON| API["REST 接口层<br/>co-*-interfaces"]

  subgraph Monolith["Spring Boot 单体（co-bootstrap 启动）"]
    API --> ID["Identity<br/>身份 · 课程 · 角色"]
    API --> QA["Q&A<br/>问题 · 回答 · 评论 · 投票 · 采纳"]
    API --> REP["Reputation<br/>声誉 · 徽章 · 悬赏 · 排行榜"]
    API --> DIS["Discovery<br/>检索 · 推荐 · 通知"]
    ID -.->|IdentityApi| QA
    QA -.->|领域事件| REP
    QA -.->|领域事件| DIS
    REP -.->|ReputationApi| DIS
    SK["co-shared-kernel<br/>领域异常 · Actor · 事件契约 · 分页"]
  end

  QA -->|Outbox 中继| MQ[("outbox_event")]
  MQ --> REP
  MQ --> DIS

  Monolith --> DB[("MySQL 8<br/>Flyway 迁移")]
  Monolith --> CACHE[("Redis<br/>会话 · 缓存")]
  Monolith -->|Micrometer| PROM["Prometheus"] --> GRAF["Grafana"]
```

关键设计决策见 [docs/design/adr-index.md](docs/design/adr-index.md)：模块化单体、事务性发件箱、服务端会话、声誉账本、中文全文检索、软删除、契约优先、领域与持久化分离。

## 3. 快速启动

### 方式一：Docker 一键启动（推荐，答辩演示用）

前置环境（本机答辩机已按此配置验证）：

| 依赖 | 版本要求 | 说明 |
| --- | --- | --- |
| Docker Desktop | 4.x（Engine 24+，含 compose v2） | 必须处于运行状态；Windows 需开启 WSL2 后端 |
| 空闲端口 | 80、8080、3306、6379 | 若被占用，改 `docker-compose.yml` 里的端口映射 |
| 磁盘 | ≥ 5 GB | 首次构建需拉取基础镜像与 Maven 依赖 |
| 网络 | 首次构建需联网 | 镜像构建完成后可完全离线演示 |

```bash
git clone git@github.com:hbuas-se-2026fall/CS2411-team05-campus-overflow.git
cd CS2411-team05-campus-overflow
git checkout v1.0-final

docker compose up -d --build
```

启动完成后：

| 入口 | 地址 |
| --- | --- |
| 前端 | http://localhost |
| 后端 API | http://localhost:8080 |
| 接口文档（Swagger UI） | http://localhost:8080/swagger-ui.html |
| 健康检查 | http://localhost:8080/actuator/health |

后端以 `prod,demo` profile 启动，首次启动自动写入演示数据（1 门课程、6 个账号、20 个问题）。

带监控（Prometheus 9090 / Grafana 3000，账号 admin / admin）：

```bash
docker compose --profile observability up -d --build
```

### 方式二：本地开发（改代码时用）

```bash
# 1) 只起中间件
docker compose up -d mysql redis

# 2) 后端（dev profile）
cd backend
mvn spring-boot:run -pl co-bootstrap -Dspring-boot.run.profiles=dev

# 3) 前端
cd ../frontend
npm install
npm run dev          # http://localhost:5173
```

### 方式三：常见问题排查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 报错 `Cannot connect to the Docker daemon` | Docker Desktop 未启动 | 启动 Docker Desktop，等托盘图标变绿后重试 |
| 报错 `port is already allocated` | 80 / 8080 被其他程序占用 | 停掉占用进程，或改 `docker-compose.yml` 的端口映射 |
| 打开页面 502 / 接口连不上 | 后端还在启动，Flyway 迁移未完成 | 等 30 秒，用 `docker compose ps` 确认 `co-backend` 为 `healthy` |
| 前端正常但发起悬赏 500 | 用的是修复前的旧镜像 | `docker compose up -d --build` 重新构建（该缺陷已在 `v1.0-final` 修复） |
| 演示数据重复或残留脏数据 | 上一次的数据卷还在 | `docker compose down -v` 清空数据卷后重新 `up` |
| 构建卡在下载依赖 | 首次构建需联网拉镜像与依赖 | 重试一次；国内网络可配置 Docker 镜像加速 |

答辩当天提前 30 分钟的完整检查清单见 [D6 演示脚本](docs/defense/D6-演示脚本.md) 第 1 节。

## 4. 测试账号

演示环境所有账号密码统一为 **`Campus2026`**。

| 角色 | 登录名 | 说明 |
| --- | --- | --- |
| 学生 A | `2023001` | 小明，计科2301，已通过课程验证 |
| 学生 B | `2023002` | 小红，计科2301，已通过课程验证 |
| 学生 C | `2023003` | 小刚，计科2302，用于投票与第三人视角 |
| 教师 | `T2001` | 王老师，可认证回答 |
| 助教 | `TA3001` | 李助教 |
| 管理员 | `admin01` | 系统管理员，可下架违规内容、管理课程与用户 |

## 5. 测试

```bash
# 后端单元测试 + 架构约束（ArchUnit）
mvn -f backend/pom.xml test

# 后端集成测试（Testcontainers 拉起 MySQL / Redis，需要 Docker）
mvn -f backend/pom.xml verify

# 覆盖率报告（JaCoCo，领域层行覆盖率门禁 70%）
mvn -f backend/pom.xml verify -DskipITs
# 报告：backend/co-*/co-*-domain/target/site/jacoco/index.html

# 前端类型检查与构建
cd frontend && npm run typecheck && npm run build

# 端到端测试（Playwright，需要前端 5173 + 后端 8080 已启动）
cd e2e && npm install && npx playwright test
```

测试分层、用例统计与覆盖率明细见 [D4 测试报告](docs/defense/D4-测试报告.pdf) 与 [D4-coverage](docs/defense/D4-coverage/index.html)。

## 6. 持续集成

`.github/workflows/ci.yml` 在 `push` 与 `pull_request` 时触发，包含三个作业：

| 作业 | 触发条件 | 内容 |
| --- | --- | --- |
| 后端构建与验证 | push / PR | 编译、单元测试、ArchUnit 架构约束、覆盖率门禁（70%）、集成测试（仅 push）、归档测试报告 |
| 前端构建 | push / PR | 依赖安装、类型检查、生产构建 |
| 容器镜像构建 | 仅 main 分支 push | 依次构建后端镜像与前端镜像（PR 中按设计跳过，不算失败） |
| 端到端测试 | push / PR | 先用 compose 拉起 MySQL、Redis，再以 `dev,demo` 配置启动后端，跑 Playwright 用例 |

`develop` 与 `main` 均配置了分支保护规则：禁止直接推送、合并前须通过状态检查与 Code Owners 评审。

## 7. 质量数据（答辩版实测）

| 指标 | 数值 | 说明 |
| --- | --- | --- |
| 单元测试 | 88 例 / 22 个测试类 | JUnit 5 + Mockito，覆盖四个限界上下文的领域与应用层 |
| 行覆盖率 | 46.7%（747 / 1598 行） | JaCoCo 统计全后端；领域层单独设 70% 门禁 |
| 分支覆盖率 | 47.6% | 同上 |
| 领域层覆盖率 | qa 81.5% / discovery 79.5% / identity 75.7% / reputation 72.7% | 启动模块 `co-bootstrap` 以装配代码为主，未纳入门禁 |
| 架构约束 | ArchUnit 8 条规则 | 领域层不依赖框架、上下文只经 `*-api` 通信等 |
| 集成测试 | 5 例 | Testcontainers 拉起 MySQL / Redis，需 Docker |
| 端到端测试 | 3 条用例 × 10 次 = 30 次全通过 | Playwright，覆盖注册登录发问、搜索回答、采纳闭环 |
| 持续集成 | 后端构建与验证、前端构建、端到端测试 三个必过检查 | 覆盖率门禁与 ArchUnit 在 CI 中强制 |

完整的测试分层、缺陷统计与 CI 记录见 [D4 测试报告](docs/defense/D4-测试报告.pdf)，覆盖率明细见 [D4-coverage](docs/defense/D4-coverage/index.html)。

### 7.1 版本与标签

| 标签 | 提交 | 时间 | 内容 |
| --- | --- | --- | --- |
| `v0.1.0` | `39b583f` | 10-24 | Lab3 DDD 分层合并 |
| `v0.2.0` | `43f1cc9` | 10-24 | Lab4 领域模型与文档合并 |
| `v0.3.0` | `b591a9d` | 10-27 | 声誉查询层（profile / ledger / leaderboard） |
| `v0.9.0` | `f5db08b` | 10-27 | Lab6 收口，多模块拆分完成 |
| `v1.0.0` | `bfc0ae5` | 11-04 | develop → main 首次发布 |
| `v1.0-final` | `50d1e89` | 12-09 | 答辩版：D1–D8 材料 + 悬赏账户竞态修复，此后仅允许缺陷修复 |

## 8. 目录结构

```
.
├── backend/                 # Spring Boot 多模块后端
│   ├── co-shared-kernel/    # 共享内核：领域异常、Actor、事件契约、分页
│   ├── co-identity/         # 身份与课程（含 api/application/domain/infrastructure/interfaces 分层）
│   ├── co-qa/               # 问答核心
│   ├── co-reputation/       # 声誉、徽章、悬赏
│   ├── co-discovery/        # 检索、推荐、通知
│   └── co-bootstrap/        # 启动模块、Flyway 迁移、演示数据
├── frontend/                # React + TypeScript + Vite
├── e2e/                     # Playwright 端到端测试
├── deploy/                  # Dockerfile、nginx、Prometheus 配置
├── docker-compose.yml       # 一键启动入口
├── docs/
│   ├── design/              # 架构图、ER 图、接口说明、ADR 索引
│   ├── defense/             # 答辩材料 D1–D8，索引见 docs/defense/README.md
│   ├── adr/                 # 架构决策记录（ADR-001 ~ 011）
│   ├── backlog/             # 产品待办、用户故事、Sprint Backlog
│   ├── retro/               # Sprint 回顾
│   ├── ddd/                 # 限界上下文、聚合、领域事件、术语表
│   ├── architecture/        # 架构总览
│   └── notes/               # 开发笔记
└── .github/workflows/       # CI / Release
```

## 9. 团队

| 姓名 | 学号 | GitHub | Scrum 角色 | 主要职责 |
| --- | --- | --- | --- | --- |
| 吴梦瑶 | 2024117113 | [Wmy-2006](https://github.com/Wmy-2006) | PO（全程） | 需求与待办、领域建模、CI 与端到端测试、答辩材料 |
| 秦慧慧 | 2024117507 | [Hui0620](https://github.com/Hui0620) | SM（全程） | 流程与看板、代码评审、提交规范与文档补全 |
| 张丰舒 | 2024117164 | [BlairSilas](https://github.com/BlairSilas) | Developer | 后端：声誉与悬赏、发现与通知、问答命令链路 |
| 张馨月 | 2024117101 | [applepuppy-cc](https://github.com/applepuppy-cc) | Developer | 前端：问答详情与评论、悬赏与通知、管理页、体验优化 |

指导教师：胡春阳

## 10. 文档索引

| 文档 | 位置 |
| --- | --- |
| 答辩材料总索引（D1–D9 对照表） | [docs/defense/README.md](docs/defense/README.md) |
| D1 答辩演示文稿 | [D1-答辩演示文稿.pdf](docs/defense/D1-答辩演示文稿.pdf) ｜ [.pptx](docs/defense/D1-答辩演示文稿.pptx) |
| D2 项目总结报告 | [D2-项目总结报告.pdf](docs/defense/D2-项目总结报告.pdf) ｜ 源文件 [D2-report/](docs/defense/D2-report/) |
| D3 敏捷过程证据包 | [D3-agile/](docs/defense/D3-agile/)（backlog、Sprint 1–4、燃尽图） |
| D4 测试报告与覆盖率 | [D4-测试报告.pdf](docs/defense/D4-测试报告.pdf) ｜ [D4-coverage/](docs/defense/D4-coverage/index.html) |
| D5 Git 协作报告 | [D5-Git协作报告.md](docs/defense/D5-Git协作报告.md) |
| D6 演示脚本 | [D6-演示脚本.md](docs/defense/D6-演示脚本.md) |
| D8 个人贡献声明 | [D8-individual/](docs/defense/D8-individual/) |
| 架构图、ER 图、接口说明 | [docs/design/](docs/design/) |
| 架构决策记录（ADR） | [docs/design/adr-index.md](docs/design/adr-index.md) |
| 产品待办与用户故事 | [docs/backlog/product-backlog.md](docs/backlog/product-backlog.md) |
| Sprint 回顾 | [docs/retro/](docs/retro/) |
| DDD 建模 | [docs/ddd/](docs/ddd/) |
| 错误码约定 | [docs/错误码.md](docs/错误码.md) |
