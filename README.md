# CampusOverflow · 校园问答平台

[![CI](https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow/actions/workflows/ci.yml/badge.svg)](https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow/actions/workflows/ci.yml)

CampusOverflow 是面向本校师生的校园问答社区（校内版 Stack Overflow）。课程问题、技术疑问可以按课程和标签沉淀下来，被检索、被采纳、被复用，而不是散落在各个课程群聊里。

- 团队：CS2411-team05（《软件工程》课程团队项目）
- 技术栈：Spring Boot 3 + Java 21（多模块 DDD）/ React + TypeScript + Vite + Ant Design / MySQL 8 + Redis
- 版本：`v1.0-final`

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

前置：Docker Desktop 已启动，80 / 8080 端口未被占用。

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

测试分层、用例统计与覆盖率见 [docs/defense/](docs/defense/)。

## 6. 持续集成

`.github/workflows/ci.yml` 在 `push` 与 `pull_request` 时触发，包含三个作业：

| 作业 | 内容 |
| --- | --- |
| 后端构建与验证 | 编译、单元测试、ArchUnit 架构约束、覆盖率门禁（70%）、集成测试（仅 push）、归档测试报告 |
| 前端构建 | 依赖安装、类型检查、生产构建 |
| 容器镜像构建 | 仅 main 分支 push 时构建后端与前端镜像 |

`develop` 与 `main` 均配置了分支保护规则：禁止直接推送、合并前须通过状态检查与 Code Owners 评审。

## 7. 目录结构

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
│   ├── defense/             # 答辩材料（D1–D6、D8）
│   ├── adr/                 # 架构决策记录（ADR-001 ~ 011）
│   ├── backlog/             # 产品待办、用户故事、Sprint Backlog
│   ├── retro/               # Sprint 回顾
│   ├── ddd/                 # 限界上下文、聚合、领域事件、术语表
│   ├── architecture/        # 架构总览
│   └── notes/               # 开发笔记
└── .github/workflows/       # CI / Release
```

## 8. 团队

| 姓名 | 学号 | GitHub | Scrum 角色 | 主要职责 |
| --- | --- | --- | --- | --- |
| 吴梦瑶 | 2024117113 | [Wmy-2006](https://github.com/Wmy-2006) | PO | 需求与待办、文档、验收、演示脚本 |
| 秦慧慧 | — | [Hui0620](https://github.com/Hui0620) | SM | 流程与看板、评审、集成与发布 |
| 张丰舒 | — | [BlairSilas](https://github.com/BlairSilas) | Developer | 后端（Identity / Q&A / 声誉） |
| 张馨月 | — | [applepuupy-cc](https://github.com/applepuupy-cc) | Developer | 前端页面与交互 |

## 9. 文档索引

| 文档 | 位置 |
| --- | --- |
| 架构图、ER 图、接口说明 | [docs/design/](docs/design/) |
| 架构决策记录（ADR） | [docs/design/adr-index.md](docs/design/adr-index.md) |
| 产品待办与用户故事 | [docs/backlog/product-backlog.md](docs/backlog/product-backlog.md) |
| Sprint 回顾 | [docs/retro/](docs/retro/) |
| DDD 建模 | [docs/ddd/](docs/ddd/) |
| 答辩材料（D1–D8） | [docs/defense/](docs/defense/) |
| 错误码约定 | [docs/错误码.md](docs/错误码.md) |
