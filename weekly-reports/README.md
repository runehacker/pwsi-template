# weekly-reports/

PWSI 周报存放目录。

## 目录结构

```
weekly-reports/
├── README.md
└── <year>/                       # 按年组织（例如 2026/）
    ├── drafts/                   # 自动生成的草稿（由 generate_weekly_report.py 写入）
    │   └── weekXX_<MMDD>-<MMDD>.md
    └── final/                    # owner 编辑定稿后的版本（自行组织）
        └── weekXX_<MMDD>-<MMDD>.md
```

## 草稿生成

```bash
# 当前周
python3 tools/generate_weekly_report.py

# 指定 ISO 周
python3 tools/generate_weekly_report.py --week 2026-W19

# 指定日期范围
python3 tools/generate_weekly_report.py --from 2026-05-11 --to 2026-05-17

# stdout 预览
python3 tools/generate_weekly_report.py --stdout
```

## 三源核对（owner 定稿时）

按 [.skill/weekly-report/SKILL.md](../.skill/weekly-report/SKILL.md) 的三源交叉核对纪律，定稿前核对：

1. **源 1**（worklines 变更日志 + log.md）— 草稿已自动聚合
2. **源 2**（关键里程碑）— 草稿已自动聚合
3. **源 3**（外部任务 DB：Notion / Linear / Jira / 任何你用的工具）— **可选**，只有在你启用外部同步时才需要核对

如果你**不用**任何外部协作工具：只对源 1 + 源 2 即可，跳过源 3。
如果你**用**外部工具：任务 DB 中本周有任务但草稿「本周工作」段无对应条目 → 提醒自己是否漏记。

## 自动化

`.github/workflows/weekly-report-draft.yml` 在每周日 UTC 16:00（北京时间周一 00:00）自动生成草稿。修改 cron 表达式以匹配你的时区。
