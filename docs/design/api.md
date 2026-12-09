# 接口设计

## 1. 基本约定

| 项 | 约定 |
| --- | --- |
| 风格 | RESTful，资源名词复数，动作用 HTTP 方法表达 |
| 根路径 | `/api/v1` |
| 数据格式 | `application/json`，UTF-8，字段名 camelCase |
| 认证 | 服务端会话（HttpOnly Cookie）+ CSRF Token（[ADR-003](../adr/003-服务端会话.md)） |
| 分页 | 查询参数 `page`（从 0 开始）、`size`（默认 20，上限 100），响应返回 `PageResult`：`items` / `page` / `size` / `total` |
| 时间 | ISO-8601，服务端统一 UTC |
| 幂等 | 投票为 PUT（同一用户重复调用不改变结果） |

## 2. 统一错误响应

错误遵循 **RFC 9457 Problem Details**，并扩展业务 `code` 字段，不额外套一层 `{code, msg, data}` 包装：

```json
{
  "type": "about:blank",
  "title": "Unprocessable Entity",
  "status": 422,
  "detail": "不能给自己的内容投票",
  "code": "QA-1015"
}
```

| 领域异常 | HTTP 状态 | 场景 |
| --- | --- | --- |
| `BusinessRuleException` | 422 | 违反业务规则 |
| `ConflictException` | 409 | 重复采纳、悬赏已关闭、乐观锁冲突 |
| `ForbiddenException` | 403 | 越权操作 |
| `NotFoundException` | 404 | 不存在或已软删除 |
| 未认证 / CSRF 缺失 | 401 / 403 | 会话失效、令牌缺失 |
| 登录限流 | 429 | 1 分钟内失败 5 次 |

完整错误码分段与速查见 [../错误码.md](../错误码.md)。

## 3. 接口清单

### 认证与用户（co-identity）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/auth/csrf` | 获取 CSRF Token | 匿名 |
| POST | `/auth/register` | 学号/工号注册 | 匿名 |
| POST | `/auth/login` | 登录，建立服务端会话 | 匿名 |
| GET | `/auth/me` | 当前登录用户与角色 | 登录 |

### 课程（co-identity）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/courses/mine` | 我参与的课程 | 登录 |
| POST | `/courses/{courseId}/join` | 加入课程 | 登录 |
| GET | `/courses/{courseId}/members` | 课程成员列表 | 课程成员 |
| PUT | `/courses/{courseId}/members/{userId}` | 设置成员课程角色（助教等） | 教师 / 管理员 |

### 问题（co-qa）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/questions` | 问题列表，支持 `courseId`、`tag`、`sort`、分页 | 登录 |
| POST | `/questions` | 发布问题（标题 10–150 字，标签 1–5 个） | 登录 |
| GET | `/questions/{questionId}` | 问题详情（含回答） | 登录 |
| PUT | `/questions/{questionId}` | 编辑问题 | 作者 / 管理员 |
| DELETE | `/questions/{questionId}` | 软删除问题 | 作者 / 管理员 |

### 回答、评论、投票（co-qa）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| POST | `/questions/{questionId}/answers` | 提交回答 | 登录 |
| PUT | `/answers/{answerId}` | 编辑回答 | 作者 |
| DELETE | `/answers/{answerId}` | 删除回答 | 作者 / 管理员 |
| PUT | `/questions/{questionId}/accepted-answer` | 采纳最佳答案 | 提问者 / 课程教师或助教 |
| POST | `/answers/{answerId}/endorsement` | 教师认证回答 | 教师 |
| POST | `/comments` | 发表评论（评论问题或回答） | 登录 |
| GET | `/comments` | 查询某目标下的评论 | 登录 |
| PUT | `/votes` | 对问题或回答投票（+1 / -1） | 登录，不可自投 |

### 标签与检索（co-discovery）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/tags/popular` | 热门标签 | 登录 |
| GET | `/search/questions` | 关键词检索（ngram 全文索引） | 登录 |
| GET | `/questions/{questionId}/related` | 相似问题推荐 | 登录 |

### 通知（co-discovery）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/notifications/unread-count` | 未读数 | 登录 |
| POST | `/notifications/{id}/read` | 标记单条已读 | 本人 |
| POST | `/notifications/read-all` | 全部标记已读 | 本人 |

### 声誉与悬赏（co-reputation）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/users/{userId}/reputation/ledger` | 声誉流水 | 本人 / 管理员 |
| GET | `/leaderboard` | 排行榜 | 登录 |
| GET | `/questions/{questionId}/bounty` | 查看悬赏 | 登录 |
| POST | `/questions/{questionId}/bounty` | 发起悬赏（10–500 分，1–14 天） | 提问者 |

### 管理（co-identity / co-reputation）

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| POST | `/admin/users/{userId}/verify` | 审核学生身份 | 管理员 |
| PUT | `/admin/users/{userId}/role` | 修改用户角色 | 管理员 |
| GET | `/admin/reputation/reconciliation` | 声誉账本对账 | 管理员 |

## 4. Swagger / OpenAPI

应用启动后访问 **http://localhost:8080/swagger-ui.html**，可直接在线调用全部接口（springdoc-openapi 自动生成，按 Controller 分组）。

本地开发时接口文档与前端 `frontend/src/api/` 中的客户端一一对应；接口变更须先改 DTO 再改前端（[ADR-007](../adr/007-契约优先.md)）。

## 5. 关键接口示例

发布问题：

```http
POST /api/v1/questions
Content-Type: application/json
X-CSRF-TOKEN: <token>

{
  "courseId": 1,
  "title": "红黑树插入新节点后为什么必须旋转？",
  "body": "……（Markdown）",
  "tags": ["数据结构", "红黑树"]
}
```

```http
HTTP/1.1 201 Created
Location: /api/v1/questions/4

{
  "id": 4,
  "title": "红黑树插入新节点后为什么必须旋转？",
  "score": 0,
  "answerCount": 0,
  "acceptedAnswerId": null,
  "createdAt": "2026-10-24T08:12:31Z"
}
```
