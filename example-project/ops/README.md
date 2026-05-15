# ops/ — 运维

强敏感目录。放 secrets、DB dump、连接工具、临时调试材料。**大部分内容 .gitignored**。

## 典型内容

- **secrets/**：`.env.prod` 实文件 / API token / 数据库密码 / SSH key — 全部 .gitignored
- **dumps/**：DB dump / 大数据快照 — 体积大 + 含真实数据，全部 .gitignored
- **connect/**：连接工具脚本（端口转发 / 跳板机 SSH 配置）— 视是否含 secret 决定
- **scratch/**：临时调试材料（解析失败的样本 / 一次性的脚本输出）— 视情况

## 推荐子目录与 .gitignore

```
ops/
├── README.md            # ← 进 git
├── .gitignore           # ← 进 git（声明排除规则）
├── secrets/             # ← 全部 .gitignored
│   └── .env.prod
├── dumps/               # ← 全部 .gitignored
│   └── 2026-05-15-prod.sql.gz
├── connect/             # ← 视情况
│   └── tunnel-setup.sh
└── scratch/             # ← 全部 .gitignored
    └── debug-2026-05-15.log
```

参考本目录的 `.gitignore` 模板。

## 与 PWSI 三层的关系

`ops/` 里的实物可以在 `artifacts/` 下建元卡——元卡只记 location 不附 secret 内容。例如：

```yaml
# artifacts/prod-env-snapshot.md
location: ops/secrets/.env.prod    # 实文件不在 git，元卡说明它是什么
status: living
related_worklines: [deploy-center]
```

这样 owner / agent 通过 PWSI 索引能找到"prod env 在哪"，但不暴露内容。

## 红线

- **不得把 `ops/secrets/` 任何文件移到其他目录**——其他目录默认 git 追踪，会泄露
- **不得在 commit message / PR description / artifact 元卡正文里粘贴 secret 值**——只能写路径
- **owner 之外不发任何 secret**——agent 处理时遵循"读 + 替换为占位符"原则
