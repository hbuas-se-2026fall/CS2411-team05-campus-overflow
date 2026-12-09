# -*- coding: utf-8 -*-
"""生成 D3 四个 Sprint 的燃尽图（真实时间轴）。
理想线：从 Sprint 开始时刻的总量线性递减到 Sprint 结束时刻的 0。
实际线：按 PR 合并时刻记录剩余量（合并时间取自 git log --merges）。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.dates import DateFormatter, HourLocator, DayLocator
from datetime import datetime

font_path = r"C:\Windows\Fonts\msyh.ttc"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = "Microsoft YaHei"
plt.rcParams["axes.unicode_minus"] = False

fmt = "%Y-%m-%d %H:%M"
sprints = [
    {
        "file": "burndown-sprint1.png",
        "title": "Sprint 1 燃尽图（2026-10-23 ~ 10-25，故事点）",
        "total": 21, "unit": "剩余故事点",
        "start": "2026-10-23 09:00", "end": "2026-10-25 22:00",
        "points": [("2026-10-23 21:00", 0), ("2026-10-24 21:52", 18), ("2026-10-25 21:22", 21)],
        "locator": "day",
    },
    {
        "file": "burndown-sprint2.png",
        "title": "Sprint 2 燃尽图（2026-10-25 ~ 10-26，待办项数）",
        "total": 5, "unit": "剩余待办项",
        "start": "2026-10-25 09:00", "end": "2026-10-26 22:00",
        "points": [("2026-10-25 21:22", 1), ("2026-10-26 21:50", 4)],
        "locator": "hour",
    },
    {
        "file": "burndown-sprint3.png",
        "title": "Sprint 3 燃尽图（2026-10-26 ~ 10-27，故事点）",
        "total": 16, "unit": "剩余故事点",
        "start": "2026-10-26 09:00", "end": "2026-10-27 22:00",
        "points": [("2026-10-26 21:50", 0), ("2026-10-27 11:12", 10), ("2026-10-27 21:35", 16)],
        "locator": "hour",
    },
    {
        "file": "burndown-sprint4.png",
        "title": "Sprint 4 燃尽图（2026-10-28 ~ 11-04，待办项数）",
        "total": 5, "unit": "剩余待办项",
        "start": "2026-10-28 08:00", "end": "2026-11-04 15:00",
        "points": [("2026-10-28 22:26", 4), ("2026-11-04 11:40", 5)],
        "locator": "day",
    },
]

for s in sprints:
    t0 = datetime.strptime(s["start"], fmt)
    t1 = datetime.strptime(s["end"], fmt)
    total = s["total"]
    fig, ax = plt.subplots(figsize=(7.6, 4.2), dpi=160)
    ax.plot([t0, t1], [total, 0], "--", color="#9aa5b1", linewidth=1.5, label="理想燃尽线")
    xs = [datetime.strptime(p[0], fmt) for p in s["points"]]
    ys = [total - p[1] for p in s["points"]]
    # 示意图：起点接续理想线起点
    ax.plot([t0] + xs, [total] + ys, "-o", color="#d93f3f", linewidth=2, markersize=6, label="实际剩余")
    ax.set_ylim(-0.5, total * 1.15)
    ax.set_ylabel(s["unit"])
    ax.set_title(s["title"], fontsize=11)
    if s["locator"] == "hour":
        ax.xaxis.set_major_locator(HourLocator(byhour=[0, 6, 12, 18]))
        ax.xaxis.set_major_formatter(DateFormatter("%m-%d\n%H:%M"))
    else:
        ax.xaxis.set_major_locator(DayLocator())
        ax.xaxis.set_major_formatter(DateFormatter("%m-%d"))
    ax.grid(alpha=0.3, linestyle=":")
    ax.legend(loc="upper right", fontsize=9)
    fig.autofmt_xdate(rotation=0, ha="center")
    fig.tight_layout()
    fig.savefig(s["file"])
    plt.close(fig)
    print("saved", s["file"])
