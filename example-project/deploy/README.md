# deploy/ — 部署中心

> **红线 6**：所有部署相关产出**必须**落到 `<project>/deploy/`。测试机 / 生产机上做的任何配置变更、临时修补、操作步骤，**当天**反向落到这里。生产部署严禁现场登机改文件——一切差异通过 `deploy/` 模板预制好。

详见根目录 [AGENTS.md «行为红线 #6»](../../AGENTS.md)。

## 推荐子目录

```
deploy/
├── README.md
├── envs/                # 各环境 .env 模板（生产 secrets 用占位符 / 走 ops/）
│   ├── .env.dev.example
│   ├── .env.staging.example
│   └── .env.prod.example
├── compose/             # docker-compose / k8s manifest
│   ├── compose.yaml
│   └── compose.override.yaml
├── scripts/             # 部署 / 回滚脚本
│   ├── deploy.sh
│   └── rollback.sh
├── runbooks/            # 操作手册（只追加）
│   └── 2026-05-15-prod-deploy-v1.0.15.md
└── postmortems/         # 故障复盘（只追加）
    └── 2026-04-22-rabbitmq-port-conflict.md
```

## 与 PWSI 三层的关系

每次部署对应一个 `artifacts/deploy-<version>.md` 元卡，`location` 指向 `deploy/runbooks/<date>-<summary>.md`。

## 只追加纪律

`deploy/runbooks/` 和 `deploy/postmortems/` 属于**只追加层**（AGENTS.md 红线 8）。runbook 与 postmortem 一旦提交不可改写历史；需要订正 → 追加新条目说明，不动旧的。

## 测试 vs 生产差异

测试环境为了与本地其他服务共存而做的端口 remap / debug flag / 临时凭据等，**绝不**复制到生产。任何"对齐配置"任务必须**逐项核对**而非整体覆盖。详见 AGENTS.md「反复发生的教训」段「测试机本地 override 不可上生产」。

测试机专用的 override 在 `.env.staging.example` 顶部用显眼注释包裹：

```
### TEST-ONLY OVERRIDE — 生产环境严禁应用以下任何配置 ###
EXPOSE_X_PORT=...
### END TEST-ONLY OVERRIDE ###
```

## Secrets 处理

`.env.*.example` 模板**只包含占位符** + 必填变量列表。真实 secrets 走 `ops/secrets/`（gitignored）或公司密钥管理（Vault / AWS Secrets Manager / 1Password Connect 等）。
