# 设计文档索引

本目录集中存放答辩与评审需要查阅的设计材料。历史目录 `docs/adr/`、`docs/architecture/`、`docs/ddd/` 保持不变（有大量提交与 Issue 引用），本目录提供统一的入口与补充图表。

| 文件 | 内容 | 对应报告章节 |
| --- | --- | --- |
| [architecture.md](architecture.md) | 系统架构图、构建块视图、运行时视图、技术选型理由 | 4.1 总体架构、4.2 与初始版本的集成 |
| [er.md](er.md) | ER 图、关键表结构、索引与约束 | 4.3 领域模型与数据库设计 |
| [api.md](api.md) | REST 约定、统一响应格式、接口清单、错误码、Swagger 地址 | 4.4 接口设计 |
| [adr-index.md](adr-index.md) | 11 条架构决策记录索引与摘要 | 4.6 架构决策记录 |

延伸阅读：

- 限界上下文与聚合：[../ddd/context-map.md](../ddd/context-map.md)、[../ddd/aggregates.md](../ddd/aggregates.md)
- 领域事件与过程建模：[../ddd/domain-events.md](../ddd/domain-events.md)、[../ddd/process-modeling.md](../ddd/process-modeling.md)
- 统一语言术语表：[../ddd/ubiquitous-language-glossary.md](../ddd/ubiquitous-language-glossary.md)
- 架构总览（arc42 风格）：[../architecture/overview.md](../architecture/overview.md)
- 错误码分段：[../错误码.md](../错误码.md)
