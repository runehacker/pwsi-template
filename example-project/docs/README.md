# docs/

文档归档目录。放真实的"产出本体"——PDF、规范文档、研究报告、PPT、设计稿源文件等。

## 与 PWSI 三层的关系

`artifacts/<slug>.md` 元卡的 `location` 字段指向这里的文件。例如：

```yaml
# artifacts/spec-v1.md
location: docs/spec-v1.md
```

元卡管"这份产出是什么、关联谁、要点是什么"；本目录管"产出本体"。

## 是否进 git？

- **进 git**：< 10 MB 的 PDF / Markdown / Word 文档，一般直接 commit
- **走 git LFS**：> 50 MB 的 PDF / 设计稿 / 视频
- **不进 git**：> 500 MB 的大文件、客户机密文档 — 在 `.gitignore` 排除，artifact 元卡仅记 location

## 推荐组织方式

按工作线 / 主题分子目录（不是必需，体量大时有用）：

```
docs/
├── README.md
├── spec-v1.md
├── research-report-v3.pdf
└── phase1/                  # 按工作线 / 阶段归档
    ├── final-report.pdf
    └── presentation.pptx
```

## 模板项目说明

本目录的 example 文件（`docs/spec-v1.md` 等）在示范项目中**故意不创建**，目的是演示 `health_check.py` 的"断引用 WARN"行为——artifact 的 location 指向不存在的文件时只 WARN，不阻塞 CI（因为 location 可能是 .gitignored 路径）。
