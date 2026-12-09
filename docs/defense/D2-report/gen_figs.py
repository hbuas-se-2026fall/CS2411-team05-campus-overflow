# -*- coding: utf-8 -*-
"""生成 D2 项目总结报告所需插图。

坐标一律使用像素式数据坐标（图幅 = 1000×H），避免比例失真。
数据来源：仓库代码与文档、GitHub Actions 实际运行记录（2026-12-09 抓取）。
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import matplotlib.image as mpimg

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

C_BLUE = "#2f5597"
C_LBLUE = "#dce6f4"
C_GREY = "#7f7f7f"
C_ORANGE = "#c55a11"
C_GREEN = "#548235"


def canvas(w, h, dpi=200):
    fig, ax = plt.subplots(figsize=(w / 100, h / 100), dpi=dpi)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax


def box(ax, x, y, w, h, text, fc=C_LBLUE, ec=C_BLUE, fs=9, weight="normal",
        tc="black", lw=1.1, r=6):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle=f"round,pad=0,rounding_size={r}",
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight=weight, color=tc, zorder=3,
            linespacing=1.35)


def arrow(ax, p1, p2, color=C_GREY, lw=1.1, ls="-", style="-|>", ms=11):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=ms,
                                 color=color, linewidth=lw, linestyle=ls,
                                 shrinkA=0, shrinkB=0, zorder=1))


def poly(ax, pts, color=C_GREY, lw=1.0, ls="-"):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=1,
            solid_capstyle="round")


def tag(ax, x, y, text, fs=7.6, color="#444444"):
    ax.text(x, y, text, fontsize=fs, color=color, ha="center", va="center",
            zorder=5, bbox=dict(boxstyle="round,pad=0.22", fc="white",
                                ec="none", alpha=0.95))


# ---------------------------------------------------------------- 图 2-1 燃尽图拼版
def fig_burndown():
    paths = []
    for i in range(1, 5):
        p = os.path.abspath(os.path.join(HERE, "..", "D3-agile", "burndown",
                                         f"burndown-sprint{i}.png"))
        paths.append(p)
    if not all(os.path.exists(p) for p in paths):
        print("跳过燃尽图：缺文件")
        return
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.4), dpi=200)
    for ax, p in zip(axes.flat, paths):
        ax.imshow(mpimg.imread(p))
        ax.axis("off")
    fig.tight_layout(pad=0.5)
    fig.savefig(os.path.join(OUT, "fig2-1-burndown.png"), bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("图2-1 完成")


# ---------------------------------------------------------------- 图 3-1 用户故事地图
def fig_storymap():
    W, H = 1080, 560
    fig, ax = canvas(W, H)

    activities = ["① 提出问题", "② 获得答案", "③ 找到内容", "④ 建立信任", "⑤ 治理与运营"]
    rows = [
        ("Must", ["US-03 发布问题\n（标题/正文/标签/课程）", "US-05 提交回答",
                  "US-02 问题列表\n课程与标签筛选", "US-08 投票", None]),
        ("Should", ["US-10 相似问题推荐", "US-06 采纳最佳答案\nUS-09 评论追问",
                    "US-04 关键词搜索\nUS-07 问题详情", "US-12 声誉与徽章",
                    "US-11 教师认证\nUS-16 内容治理"]),
        ("Could", [None, None, None, "US-14 悬赏\nUS-15 通知", None]),
    ]

    col_w, gap = 180, 16
    x0 = 74
    head_y, head_h = 466, 52
    row_h, row_gap = 112, 12
    for i, name in enumerate(activities):
        x = x0 + i * (col_w + gap)
        box(ax, x, head_y, col_w, head_h, name, fc=C_BLUE, ec=C_BLUE,
            fs=9.6, weight="bold", tc="white", r=5)

    fills = ["#e8eef8", "#f1f5fb", "#fafbfd"]
    edges = ["#8fa8cc", "#a9bcd8", "#c3cfe2"]
    for r, (lvl, items) in enumerate(rows):
        y = head_y - 18 - (r + 1) * row_h - r * row_gap
        ax.text(44, y + row_h / 2, lvl, rotation=90, va="center", ha="center",
                fontsize=9.5, color=C_GREY, fontweight="bold")
        for i, t in enumerate(items):
            if t is None:
                continue
            x = x0 + i * (col_w + gap)
            box(ax, x, y, col_w, row_h, t, fc=fills[r], ec=edges[r],
                fs=8.8, r=5)

    ax.text(44, head_y + head_h + 4, "优先级", rotation=90, va="bottom",
            ha="center", fontsize=9, color=C_GREY, fontweight="bold")

    ay = 40
    arrow(ax, (x0, ay), (W - 40, ay), color=C_GREY, lw=1.0, ms=12)
    ax.text(W / 2, ay + 14, "用户活动（按使用顺序由左至右）", ha="center",
            fontsize=9.2, color=C_GREY)
    ax.text(x0, 14,
            "US-01 注册登录由课程初始版本提供，本团队扩展而非重写；"
            "故事编号与 docs/defense/D3-agile/product-backlog.md 一致。",
            fontsize=8.4, color="#555555")
    fig.savefig(os.path.join(OUT, "fig3-1-storymap.png"), bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("图3-1 完成")


# ---------------------------------------------------------------- 图 4-1 总体架构
def fig_arch():
    W, H = 1000, 720
    fig, ax = canvas(W, H)

    ax.text(40, 690, "浏览器 —— REST/JSON（/api/v1/**）—— 单个 Spring Boot 进程",
            fontsize=10, color="#333333")

    layers = [
        ("表现层", "React 18 + TypeScript + Vite + Ant Design 5 + TanStack Query"),
        ("接口层　co-*-interfaces", "Controller · DTO · 参数校验 · 全局异常映射（RFC 9457）"),
        ("应用层　co-*-application", "用例编排 · 事务边界 · 领域事件发布"),
        ("领域层　co-*-domain", "聚合 · 实体 · 值对象 · 领域服务 · 仓储接口（纯 Java，零框架依赖）"),
        ("基础设施　co-*-infrastructure", "JPA 仓储实现 · Redis 会话与缓存 · Flyway 迁移 · Outbox 中继"),
    ]
    lx, lw_, lh, lg = 40, 660, 84, 22
    top = 590
    for i, (name, desc) in enumerate(layers):
        y = top - i * (lh + lg)
        fc = C_LBLUE if i % 2 == 0 else "#eef3fa"
        box(ax, lx, y, lw_, lh, "", fc=fc, ec=C_BLUE, r=5)
        ax.text(lx + 16, y + lh - 26, name, fontsize=10, fontweight="bold",
                va="center", ha="left", color=C_BLUE, zorder=3)
        ax.text(lx + 16, y + 26, desc, fontsize=8, va="center", ha="left",
                color="#333333", zorder=3)
        if i < len(layers) - 1:
            arrow(ax, (lx + lw_ / 2, y), (lx + lw_ / 2, y - lg),
                  color="#8fa8cc", lw=1.1, style="-|>")

    mx, mw, mh = 728, 232, 84
    ctx = [("co-identity\n用户 · 课程 · 角色 · 教师认证", top),
           ("co-qa\n问题 · 回答 · 评论 · 投票 · 采纳", top - (lh + lg)),
           ("co-reputation\n账本 · 徽章 · 悬赏 · 排行榜", top - 2 * (lh + lg)),
           ("co-discovery\n检索 · 相似推荐 · 通知", top - 3 * (lh + lg))]
    for t, y in ctx:
        box(ax, mx, y, mw, mh, t, fc="#fff2e6", ec=C_ORANGE, fs=8.6, r=5)
    ax.text(mx + mw / 2, top + mh + 8, "限界上下文（Maven 模块）", ha="center",
            fontsize=9, color=C_ORANGE, fontweight="bold")
    box(ax, mx, top - 4 * (lh + lg), mw, mh,
        "co-shared-kernel\n异常 · Actor · 事件契约 · 分页",
        fc="#f2f2f2", ec=C_GREY, fs=8.6, r=5)
    for _, y in ctx:
        arrow(ax, (lx + lw_, y + mh / 2), (mx, y + mh / 2), color=C_ORANGE,
              lw=1.0, ls=(0, (4, 2)))

    stores = [("MySQL 8.0\nqa_ / rep_ / id_ / dis_ 前缀表", 60),
              ("Redis 7\n会话 · 热点缓存", 384),
              ("outbox_event\n事务性发件箱 · processed_event", 700)]
    for t, x in stores:
        box(ax, x, 34, 216, 72, t, fc="#e2efd9", ec=C_GREEN, fs=8.2, r=5)
    ax.text(60, 18, "数据存储与平台表：同一 MySQL 实例内按上下文加表名前缀，"
                    "跨上下文只做逻辑引用（ADR-008）", fontsize=8, color=C_GREEN)
    arrow(ax, (370, top - 4 * (lh + lg) - 2), (370, 108), color=C_GREEN,
          lw=1.0, ls=(0, (4, 2)), style="<|-|>")

    fig.savefig(os.path.join(OUT, "fig4-1-architecture.png"), bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("图4-1 完成")


# ---------------------------------------------------------------- 图 4-2 ER 图
def fig_er():
    W, H = 1000, 660
    fig, ax = canvas(W, H)

    ax.add_patch(Rectangle((30, 60), 250, 500, fc="#fdf6ef", ec="none", zorder=0))
    ax.add_patch(Rectangle((370, 60), 250, 500, fc="#eef3fa", ec="none", zorder=0))
    ax.add_patch(Rectangle((680, 60), 240, 500, fc="#f1f7ec", ec="none", zorder=0))

    ax.text(40, 586, "Identity（初始版本）", fontsize=9, color=C_ORANGE,
            fontweight="bold")
    ax.text(380, 586, "Q&A 上下文", fontsize=9, color=C_BLUE, fontweight="bold")
    ax.text(690, 586, "Reputation 上下文", fontsize=9, color=C_GREEN,
            fontweight="bold")

    E = {
        "id_user": (60, 470, 200, 70, "id_user\n用户（初始版本）", "#fff2e6", C_ORANGE),
        "id_course": (60, 340, 200, 70, "id_course\n课程", "#fff2e6", C_ORANGE),
        "id_course_member": (60, 210, 200, 70, "id_course_member\n课程成员", "#fff2e6", C_ORANGE),
        "qa_question": (390, 470, 210, 70, "qa_question\n问题（course_id 逻辑引用）", C_LBLUE, C_BLUE),
        "qa_answer": (390, 340, 210, 70, "qa_answer\n回答", C_LBLUE, C_BLUE),
        "qa_comment": (390, 210, 210, 70, "qa_comment\n评论（多态目标）", C_LBLUE, C_BLUE),
        "qa_vote": (390, 90, 210, 70, "qa_vote\n投票", C_LBLUE, C_BLUE),
        "qa_question_tag": (700, 470, 200, 70, "qa_question_tag\n标签关联", C_LBLUE, C_BLUE),
        "qa_tag": (700, 340, 200, 70, "qa_tag\n标签", C_LBLUE, C_BLUE),
        "rep_account": (700, 210, 200, 70, "rep_account\n声誉账户（PK = user_id）", "#e2efd9", C_GREEN),
        "rep_ledger": (700, 90, 200, 70, "rep_ledger\n积分账本（只增不改）", "#e2efd9", C_GREEN),
    }
    for k, (x, y, w, h, t, fc, ec) in E.items():
        box(ax, x, y, w, h, t, fc=fc, ec=ec, fs=8.4, r=5)

    # 水平关系
    arrow(ax, (260, 505), (390, 505), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 325, 520, "1 : N 提问")
    arrow(ax, (600, 505), (700, 505), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 650, 520, "1 : N")
    # 垂直关系
    arrow(ax, (160, 470), (160, 410), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 205, 440, "1 : N 参与")
    arrow(ax, (160, 340), (160, 280), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 205, 310, "1 : N")
    arrow(ax, (495, 470), (495, 410), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 540, 440, "1 : N 回答")
    arrow(ax, (495, 340), (495, 280), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 540, 310, "1 : N 评论")
    arrow(ax, (495, 210), (495, 160), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 540, 185, "1 : N 投票")
    arrow(ax, (800, 470), (800, 410), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 852, 440, "1 : N")
    arrow(ax, (800, 210), (800, 160), color="#555555", lw=1.0, style="-", ms=8)
    tag(ax, 852, 185, "1 : N 流水")

    ax.text(40, 26,
            "qa_question.course_id 逻辑引用 id_course.id，rep_account 主键即 id_user.id；"
            "跨上下文不建外键（ADR-008）。",
            fontsize=7.8, color="#444444")
    ax.text(40, 8,
            "qa_question.accepted_answer_id 指向本问题的某条回答（1 : 0..1，由业务规则保证）；"
            "qa_question_tag 以 (question_id, tag) 为联合主键。",
            fontsize=7.8, color="#444444")
    fig.savefig(os.path.join(OUT, "fig4-2-er.png"), bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("图4-2 完成")


# ---------------------------------------------------------------- 时序图
def seq(parts, msgs, title, fname, note=None, w=1080):
    row = 46
    head_h = 58
    top_pad = 74
    bottom_pad = 56
    H = top_pad + head_h + 18 + row * len(msgs) + bottom_pad - 30
    fig, ax = canvas(w, H, dpi=200)

    n = len(parts)
    left, right = 92, w - 92
    xs = [left + i * (right - left) / (n - 1) for i in range(n)]

    for x, p in zip(xs, parts):
        box(ax, x - 56, H - top_pad - head_h, 112, head_h, p, fc="#eef3fa",
            ec=C_BLUE, fs=8.0, weight="bold", r=5)
        ax.plot([x, x], [H - top_pad - head_h, bottom_pad - 18],
                color="#a9bcd8", lw=1.0, ls=(0, (4, 3)), zorder=0)

    y = H - top_pad - head_h - 30
    for m in msgs:
        src, dst, text = m[0], m[1], m[2]
        kind = m[3] if len(m) > 3 else "call"
        x1, x2 = xs[src], xs[dst]
        if kind == "self":
            ax.add_patch(FancyArrowPatch((x1, y), (x1 + 26, y - 14),
                                         arrowstyle="-|>", mutation_scale=10,
                                         color=C_BLUE, lw=1.0,
                                         connectionstyle="arc3,rad=-1.6", zorder=2))
            ax.text(x1 + 34, y - 2, text, fontsize=7.6, va="center", ha="left")
        else:
            color = C_BLUE if kind == "call" else C_GREEN
            ls = "-" if kind == "call" else (0, (5, 2))
            arrow(ax, (x1, y), (x2, y), color=color, lw=1.0, ls=ls, ms=10)
            ax.text((x1 + x2) / 2, y + 9, text, fontsize=7.6, ha="center",
                    va="bottom",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none",
                              alpha=0.96))
        y -= row

    if note:
        nx, ny, nt = note
        ax.add_patch(Rectangle((xs[nx] - 62, ny), 124, 26, fc="#fff2cc",
                               ec="#bf9000", lw=0.8, zorder=4))
        ax.text(xs[nx], ny + 13, nt, fontsize=7.2, ha="center", va="center",
                zorder=5)

    if title:
        ax.text(w / 2, H - 34, title, fontsize=10.5, ha="center", va="center")
    fig.savefig(os.path.join(OUT, fname), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(fname + " 完成")


def fig_seq():
    # 图 4-3 采纳答案
    parts = ["提问者\n浏览器", "Question\nController", "AnswerCommand\nService",
             "qa_question\nqa_answer", "outbox_event\n（同库）", "OutboxRelay\n轮询",
             "Reputation\nEventHandler", "Notification\nEventHandler"]
    msgs = [
        (0, 1, "PUT /api/v1/questions/{id}/accepted-answer"),
        (1, 2, "accept(actor, questionId, answerId)"),
        (2, 2, "校验：本人 / 未采纳 / 答案属于本问题", "self"),
        (2, 3, "UPDATE accepted_answer_id（乐观锁 version）"),
        (2, 4, "同一事务写入 AnswerAccepted 事件"),
        (1, 0, "200 返回问题详情", "return"),
        (5, 4, "轮询未投递事件", "return"),
        (5, 6, "投递 AnswerAccepted"),
        (6, 6, "按规则表算分，写 rep_ledger（唯一键幂等）", "self"),
        (5, 7, "投递 AnswerAccepted"),
        (7, 7, "写 dis_notification 通知回答者", "self"),
        (5, 4, "标记 delivered（失败则下轮重试）", "return"),
    ]
    seq(parts, msgs, "",
        "fig4-3-seq-accept.png")

    # 图 4-4 发布问题
    parts2 = ["提问者\n浏览器", "Question\nController", "QuestionCommand\nService",
              "qa_question\nqa_question_tag", "outbox_event", "SearchIndex\nProjector",
              "dis_search_doc"]
    msgs2 = [
        (0, 1, "POST /api/v1/questions（title/body/tags/courseId）"),
        (1, 1, "Bean Validation：标题 10–150 字、标签 1–5 个", "self"),
        (1, 2, "post(actor, command)"),
        (2, 2, "Title / MarkdownBody / Tags 值对象校验", "self"),
        (2, 3, "INSERT qa_question + qa_question_tag"),
        (2, 4, "同一事务写入 QuestionPosted 事件"),
        (2, 1, "201 Created + Location", "return"),
        (5, 4, "轮询未投递事件", "return"),
        (5, 6, "写检索文档（标题 + 正文 + 标签，ngram 索引）"),
        (5, 4, "标记 delivered", "return"),
    ]
    seq(parts2, msgs2, "",
        "fig4-4-seq-post.png")


# ---------------------------------------------------------------- 图 6-1 CI 运行记录
def fig_ci():
    # 数据取自 GitHub Actions API：仓库全部 95 次运行（run #1–#95），抓取时间 2026-12-09
    days = ["10-26", "10-27", "10-28", "11-04", "12-09"]
    ok = [0, 0, 0, 6, 16]
    fail = [1, 6, 45, 2, 14]
    cancel = [0, 0, 3, 0, 2]

    fig, ax = plt.subplots(figsize=(9.4, 5.0), dpi=200)
    x = list(range(len(days)))
    ax.bar(x, ok, 0.52, label="成功", color="#548235")
    ax.bar(x, fail, 0.52, bottom=ok, label="失败", color="#c00000")
    ax.bar(x, cancel, 0.52, bottom=[o + f for o, f in zip(ok, fail)],
           label="取消", color="#a6a6a6")
    for i in x:
        total = ok[i] + fail[i] + cancel[i]
        ax.text(i, total + 0.9, f"{total} 次", ha="center", fontsize=9)
        if ok[i]:
            ax.text(i, ok[i] / 2, str(ok[i]), ha="center", va="center",
                    color="white", fontsize=8.5)
        if fail[i]:
            ax.text(i, ok[i] + fail[i] / 2, str(fail[i]), ha="center",
                    va="center", color="white", fontsize=8.5)
    ax.set_xticks(x)
    ax.set_xticklabels(days, fontsize=9.5)
    ax.set_ylabel("运行次数", fontsize=9.5)
    ax.set_ylim(0, 58)
    ax.legend(fontsize=9, loc="upper right")
    ax.grid(axis="y", ls=":", color="#cccccc", lw=0.8)
    ax.set_axisbelow(True)
    ax.annotate("Lab 攻坚期：功能未完成，\npush 构建长期为红",
                xy=(2, 48), xytext=(2.42, 39), fontsize=8.4, color="#7f7f7f",
                arrowprops=dict(arrowstyle="->", color="#7f7f7f", lw=0.9))
    ax.annotate("集成测试根因排查与修复（#73–#91），\n#95 起恢复绿",
                xy=(4, 29), xytext=(2.35, 18), fontsize=8.4, color="#7f7f7f",
                arrowprops=dict(arrowstyle="->", color="#7f7f7f", lw=0.9))
    ax.set_title("CI 运行记录（仓库全部 95 次运行，按触发日期统计）",
                 fontsize=10.5, pad=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig6-1-ci.png"), bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("图6-1 完成")


if __name__ == "__main__":
    fig_burndown()
    fig_storymap()
    fig_arch()
    fig_er()
    fig_seq()
    fig_ci()
    print("输出目录：" + OUT)
