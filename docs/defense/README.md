# 答辩材料索引（D1–D9）

> 团队：CS2411-team05 ｜ 项目：CampusOverflow 校园问答平台
> 仓库：https://github.com/hbuas-se-2026fall/CS2411-team05-campus-overflow
> 答辩版标签：`v1.0-final`（答辩日期 2026-12-16，材料提交截止 2026-12-13 23:59）

本文件是《答辩资料模板》第二节“答辩提交物清单”（表 2）与“仓库目录规范”（表 3）的对照索引。为方便评委按表 3 的路径直接取用，几个主文件在 `docs/defense/` 根下放了一份同名副本，正文以各子目录中的版本为准（同一提交产生，内容一致）。

## 1 提交物对照表

| 编号 | 材料 | 表 3 要求的路径 | 仓库实际位置 | 格式 | 状态 |
| --- | --- | --- | --- | --- | --- |
| D1 | 答辩演示文稿 | `docs/defense/D1-答辩演示文稿.pdf` | 同左（另有 `.pptx`） | PDF + PPTX | 完成，15 页 |
| D2 | 项目总结报告 | `docs/defense/D2-项目总结报告.pdf` | 根下副本；源文件在 [`D2-report/`](D2-report/)（含 `md`、`docx`、7 张插图） | PDF | 完成，32 页 |
| D3 | 敏捷过程证据包 | `docs/defense/D3-agile/` | [`D3-agile/`](D3-agile/)：`product-backlog.md`、`sprint-1.md`～`sprint-4.md`、`burndown/` 4 张燃尽图 | Markdown + PNG | 完成 |
| D4 | 测试报告 | `docs/defense/D4-测试报告.pdf` | 根下副本；源文件在 [`D4-test/`](D4-test/)（含 `md`、`docx`）；覆盖率 HTML 在 [`D4-coverage/`](D4-coverage/) | PDF + HTML | 完成，报告 7 页 |
| D5 | Git 协作报告 | `docs/defense/D5-Git协作报告.md` | 根下副本（图片链接指向子目录）；源文件与 3 张图在 [`D5-git/`](D5-git/) | Markdown | 完成 |
| D6 | 演示脚本与备用录屏 | `docs/defense/D6-演示脚本.md` | 根下副本；源文件在 [`D6-demo/`](D6-demo/) | Markdown；MP4 | 脚本文档完成；备用录屏 MP4 需上传教学平台，不入仓库 |
| D7 | 源代码与部署说明 | 仓库根 `README.md`、`docker-compose.yml` | 同左，标签 `v1.0-final` | — | 完成 |
| D8 | 个人贡献声明 | `docs/defense/D8-individual/` | [`D8-individual/`](D8-individual/)，四份 `学号-姓名-个人贡献声明.docx` | PDF（本人签名） | 文稿完成；签名扫描 PDF 待补 |
| D9 | 同伴互评表 | 在线表单或纸质 | 不放入仓库 | — | 答辩后 24 小时内每人独立提交 |

## 2 命名规范

- 团队材料：`材料编号-材料名称`，如 `D2-项目总结报告.pdf`。
- 个人材料：`学号-姓名-材料名称`，如 `2024117113-吴梦瑶-个人贡献声明.pdf`。
- 图片、脚本等生成物与对应报告同目录存放，不单独建层级。

## 3 材料如何复现

| 材料 | 复现方式 |
| --- | --- |
| D2 报告 | `python docs/defense/D2-report/gen_figs.py` 生成插图，再 `python docs/defense/D2-report/build_docx.py` 由 Markdown 生成 Word，最后导出 PDF |
| D3 燃尽图 | `python docs/defense/D3-agile/burndown/gen_burndown.py`（数据取自各 Sprint 的 backlog 与完成情况） |
| D4 覆盖率 | `mvn -f backend/pom.xml verify -DskipITs`，把各模块 `target/site/jacoco/` 汇总到 `D4-coverage/` |
| D8 声明中的统计 | PR 作者与评审人取自 GitHub 的 review 记录，用例数按测试类逐个统计 `@Test`，提交数取自 `git shortlog -sne --no-merges main` |

## 4 统计口径说明

材料中的数字按以下口径取值，口径不同处已在对应文档内注明：

- 提交数：`git shortlog -sne --no-merges main`（`.mailmap` 已归并同一人的多个邮箱身份），合并提交不计入个人贡献。
- PR 与 Issue 数：以 GitHub 接口实测为准（截至 2026-12-09，合并 PR 33 个、Issue 23 个；GitHub 的 PR 与 Issue 共用一套编号，故最大编号为 #56）。D5 报告第 1 节中“PR 50 / Issue 45”为 12-07 的早期口径，最新数字以本文件为准。
- 测试：单元测试 88 例 / 22 个测试类，行覆盖率 46.7%（747/1598）、分支覆盖率 47.6%；集成测试 5 例（需 Docker）；端到端 3 条用例 × 10 次重复 = 30 次全部通过。
