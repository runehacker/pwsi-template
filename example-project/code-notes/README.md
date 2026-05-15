# code-notes/

代码笔记 / 工作流导出 / SQL 片段 / 配置笔记。**不是源码仓**——是面向 owner / agent 的可读笔记。

## 典型内容

- **工作流导出**：Dify yml / n8n / Zapier / Make 等低代码平台的工作流 export 文件
- **SQL 片段**：开发 / 调试用的查询，按主题归档（不是迁移脚本，迁移走源码仓）
- **配置笔记**：路由表 / nginx 配置示例 / docker-compose 片段（生产配置走 `deploy/`）
- **代码路径速查**：复杂代码库的"在哪改什么"备忘
- **接口文档**：手写的 API 示例（OpenAPI 生成的走源码仓）

## 与 PWSI 三层的关系

每份 code-note 可以在 `artifacts/` 下有对应元卡：

```yaml
# artifacts/dify-workflow-v1.0.15.md
location: code-notes/dify-exports/workflow-v1.0.15.yml
```

也可以不建元卡（只在 owner 自己常翻阅时存）——艺术性的取舍。**长期可复用、跨工作线的笔记建议建元卡**；一次性调试笔记可以直接放这里不建。

## 推荐组织方式

按主题分子目录：

```
code-notes/
├── README.md
├── dify-exports/            # 工作流导出
│   └── workflow-v1.0.15.yml
├── sql-snippets/            # 查询片段
│   └── trace-analysis.sql
├── nginx/                   # nginx 配置参考
│   └── reverse-proxy-example.conf
└── api-examples/            # 接口调用示例
    └── auth-flow.md
```

## 是否进 git？

默认**进 git**——这些笔记是"知识"，丢了会重做。仅当包含 secrets（数据库 URL / token 等）时排除，并迁到 `ops/`。
