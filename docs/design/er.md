# 领域模型与数据库设计

数据库为 MySQL 8.0（utf8mb4），全库统一 UTC 时间。表按限界上下文加前缀（`id_` / `qa_` / `rep_` / `dis_` / 平台表），跨上下文只做**逻辑引用**、不建外键，避免上下文之间通过数据库耦合（[ADR-008](../adr/008-领域与持久化分离.md)）。

## 1. ER 图

```mermaid
erDiagram
    id_user ||--o{ qa_question : "提问 author_id"
    id_user ||--o{ qa_answer : "回答 author_id"
    id_user ||--o{ qa_comment : "评论"
    id_user ||--o{ qa_vote : "投票"
    id_course ||--o{ qa_question : "所属课程"
    id_course ||--o{ id_course_member : "成员"
    id_user ||--o{ id_course_member : "参与"

    qa_question ||--o{ qa_answer : "回答"
    qa_question ||--o{ qa_comment : "评论"
    qa_question ||--o{ qa_question_tag : "标签关联"
    qa_tag ||--o{ qa_question_tag : "标签"
    qa_question ||--o| qa_answer : "采纳 accepted_answer_id"

    id_user ||--|| rep_account : "声誉账户"
    rep_account ||--o{ rep_ledger : "积分账本"
    id_user ||--o{ rep_badge : "徽章"
    qa_question ||--o{ rep_bounty : "悬赏"

    id_user ||--o{ dis_notification : "通知"
    qa_question ||--o{ dis_search_doc : "检索文档"
```

## 2. Q&A 上下文（`qa_*`）

只存 Markdown 原文，渲染在前端完成；计数类字段（`score`、`answer_count`、`view_count`）是反规范化字段，由原子 UPDATE 维护，避免列表页聚合查询。

### qa_question

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT PK | 自增 |
| author_id | BIGINT | 逻辑引用 `id_user.id` |
| course_id | BIGINT NULL | 逻辑引用 `id_course.id` |
| title | VARCHAR(150) | 标题 |
| body | MEDIUMTEXT | Markdown 正文 |
| accepted_answer_id | BIGINT NULL | 采纳的答案 |
| score / answer_count / view_count | INT | 反规范化计数 |
| created_at / updated_at | DATETIME(6) | UTC |
| deleted_at | DATETIME(6) NULL | 软删除（[ADR-006](../adr/006-软删除.md)） |
| version | BIGINT | 乐观锁 |

索引：`idx_question_created (deleted_at, created_at)` 支撑"最新"列表；`idx_question_course (course_id, deleted_at, created_at)` 支撑按课程筛选；`idx_question_author` 支撑个人主页。

### qa_answer / qa_comment / qa_vote

- `qa_answer`：`question_id` + `author_id`，`endorsed_by` 记录教师认证人；索引 `idx_answer_question (question_id, deleted_at)`。
- `qa_comment`：多态目标（`target_type` + `target_id`），`parent_id` 仅支持一层追问；`body VARCHAR(600)`。
- `qa_vote`：**唯一键 `uk_vote (voter_id, target_type, target_id)`** 从数据库层面保证"每人每目标一票"，重复投票是 UPDATE 而非 INSERT。

### qa_tag / qa_question_tag

标签名即主键；`qa_question_tag` 以 `(question_id, tag)` 为联合主键，`idx_question_tag_tag` 支撑按标签反查。

## 3. Reputation 上下文（`rep_*`）

### rep_account

| 字段 | 说明 |
| --- | --- |
| user_id | 主键，逻辑引用 `id_user.id` |
| reputation | 恒等于该用户 `rep_ledger.delta` 之和（可对账校验） |
| available_points / frozen_points | 悬赏可用积分与冻结积分 |
| version | 乐观锁 |

`idx_account_reputation (reputation)` 支撑排行榜。

### rep_ledger

声誉账本，**只增不改**。唯一键 `uk_ledger_event (event_id, user_id, reason)` 是消费端幂等的关键：同一条领域事件重复投递，第二次插入直接冲突，不会重复加分。`idx_ledger_user_reason (user_id, reason, created_at)` 支撑"我的积分明细"。

### rep_bounty

悬赏：`status`（OPEN / CLOSED / EXPIRED）+ `expires_at`，`idx_bounty_due (status, expires_at)` 支撑到期扫描；`winner_id` / `answer_id` / `closed_at` 记录结算结果。

### rep_badge

`uk_badge (user_id, badge_code)` 保证同一徽章不重复授予。

## 4. 平台表

| 表 | 用途 |
| --- | --- |
| `outbox_event` | 事务性发件箱，业务事务内写入，中继异步投递（[ADR-002](../adr/002-事务性发件箱.md)） |
| `processed_event` | 消费端已处理事件，配合账本唯一键做幂等 |
| `audit_log` | 管理操作审计（下架、改角色、认证） |

## 5. 一致性与约束策略

| 问题 | 策略 |
| --- | --- |
| 跨上下文数据一致性 | 领域事件 + 发件箱，最终一致，不做分布式事务 |
| 重复消息 | 账本唯一键 + `processed_event` 双保险 |
| 并发修改同一条问题/答案 | `version` 乐观锁，冲突返回 409 |
| 重复投票 | 数据库唯一键，业务层先查后写仅用于提示 |
| 删除 | 软删除，列表与详情查询统一过滤 `deleted_at IS NULL` |
| 中文检索 | MySQL `ngram` 分词，`ngram_token_size=2`（[ADR-005](../adr/005-中文全文检索.md)） |
