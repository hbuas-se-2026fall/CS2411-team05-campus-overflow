# 系统架构设计

## 1. 架构风格：模块化单体

系统采用一个 Spring Boot 进程 + 一套 MySQL 的**模块化单体**，而不是微服务。理由在 [ADR-001](../adr/001-模块化单体.md)：

- 团队 4 人、4 个 Sprint，微服务的部署与运维成本远超收益；
- 但代码必须按限界上下文隔离，否则后续无法拆分，因此用 Maven 多模块 + `*-api` 发布语言强制边界；
- 边界由 ArchUnit 在 CI 中强制检查（领域层零框架依赖、跨上下文只经 api、无环形依赖、表名前缀）。

## 2. 构建块视图

```
┌──────────────────────────────────────────────────────────────────────┐
│  表现层  React + TypeScript + Vite + Ant Design + TanStack Query      │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ REST / JSON（/api/v1/**）
┌───────────────────────────────┴──────────────────────────────────────┐
│  接口层  co-*-interfaces：Controller、DTO、异常映射、参数校验          │
├──────────────────────────────────────────────────────────────────────┤
│  应用层  co-*-application：用例编排、事务边界、领域事件发布             │
├──────────────────────────────────────────────────────────────────────┤
│  领域层  co-*-domain：聚合、实体、值对象、领域服务、仓储接口（纯 Java）  │
├──────────────────────────────────────────────────────────────────────┤
│  基础设施 co-*-infrastructure：JPA 仓储实现、Redis、Flyway、中继       │
└───────────────────────────────┬──────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
   ┌────┴────┐             ┌────┴────┐            ┌────┴────┐
   │ MySQL 8 │             │ Redis 7 │            │Outbox 表 │
   └─────────┘             └─────────┘            └─────────┘
```

| 模块 | 职责 | 对外发布语言 |
| --- | --- | --- |
| `co-shared-kernel` | 领域异常、`Actor`、事件契约、分页 | 公共类型 |
| `co-identity` | 用户、课程、角色、教师认证 | `IdentityApi` |
| `co-qa` | 问题、回答、评论、投票、采纳、标签 | `QaApi` |
| `co-reputation` | 声誉账本、徽章、悬赏、排行榜 | `ReputationApi` |
| `co-discovery` | 检索、相关推荐、通知 | `DiscoveryApi` |
| `co-bootstrap` | 启动、Flyway、安全链、演示数据 | — |

## 3. 运行时视图：采纳答案 → 声望变化 → 通知

这是系统的核心链路，也是跨上下文协作的典型场景。

```mermaid
sequenceDiagram
    autonumber
    participant U as 提问者（浏览器）
    participant QC as QuestionController
    participant AC as AnswerCommandService
    participant Q as qa_question / qa_answer
    participant OB as outbox_event
    participant R as OutboxRelay
    participant RS as ReputationEventHandler
    participant DS as NotificationEventHandler
    participant N as dis_notification

    U->>QC: PUT /api/v1/questions/{id}/accepted-answer
    QC->>AC: accept(actor, questionId, answerId)
    AC->>AC: 校验：提问者本人、问题未采纳、答案属于本问题
    AC->>Q: 写 accepted_answer_id（乐观锁 version）
    AC->>OB: 同事务写 AnswerAccepted 事件
    AC-->>U: 200 返回问题详情
    Note over AC,OB: 业务数据与事件在同一本地事务，保证不丢事件（ADR-002）
    R->>OB: 轮询未投递事件
    R->>RS: 投递 AnswerAccepted
    RS->>RS: 按规则表计算积分（ADR-009），写 rep_ledger（唯一键幂等）
    R->>DS: 投递 AnswerAccepted
    DS->>N: 给回答者写通知
    R->>OB: 标记已投递
```

设计要点：

1. **事务性发件箱**：业务写入与事件写入同一事务，避免"数据成功、消息丢失"。
2. **消费端幂等**：`processed_event` 表与 `rep_ledger` 唯一键 `(event_id, user_id, reason)`，重复投递不会重复加分。
3. **异步结算**：声誉变化不阻塞采纳接口，接口响应时间与声誉计算复杂度解耦。

## 4. 与初始版本的集成

课程提供了完整的 Identity 上下文作为参考实现，团队采取"**扩展而不重写**"的策略：

| 复用的部分 | 做法 |
| --- | --- |
| `id_user` / `id_course` / `id_course_member` 表与实体 | 不改表结构，新增字段走增量迁移 |
| `UserRegistrationService`、`AdminUserService`、`CourseService` | 直接注入复用，演示数据也通过这些用例创建账号 |
| `Actor` 与 `Role` | 全系统统一使用，Q&A 的权限判断以此为输入 |
| 安全链（服务端会话 + CSRF） | 不改，新增接口自动受保护 |
| 全局异常处理与错误码 | 新增领域异常按原有分段扩展 |

因此原有注册、登录、选课功能在整个迭代中保持可用，回归由 `CampusOverflowFlowIT` 与前端 E2E 覆盖。

## 5. 技术选型理由

| 选择 | 理由 |
| --- | --- |
| Spring Boot 3 / Java 21 | 课程给定技术栈；虚拟线程与 record 便于表达值对象 |
| 模块化单体（Maven 多模块） | 用编译期依赖强制上下文边界，成本远低于微服务 |
| MySQL 8 + `ngram` 全文索引 | 中文检索无需引入 Elasticsearch（[ADR-005](../adr/005-中文全文检索.md)） |
| Redis | 服务端会话、热点缓存；`allkeys-lru` 限制内存 |
| Flyway | 迁移可审计，按上下文分目录，评委会查建表语句 |
| React + TypeScript + Ant Design | 类型安全、组件齐备，4 周内可交付可用界面 |
| GitHub Actions | 与代码托管同平台，PR 上直接看检查结果 |
| Testcontainers | 集成测试用真实 MySQL/Redis，避免 H2 行为差异 |
| JaCoCo 70% 门禁 | 迫使领域逻辑先写测试（[ADR-011](../adr/011-覆盖率门禁渐进提升.md)） |
