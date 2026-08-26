# `.skill/_archived/`

归档的 skill 放这里，**只进不出**。

归档判据（见 [pwsi-review §3](../pwsi-review/SKILL.md)）：6 个月内触发 < 2 次，
且没有明显的「兜底」性质。

归档时必须同时做的两件事：

1. 把目录整个 `git mv` 到本目录（保留全文，不删——git 可回溯，但读者不该去翻 git 历史才知道曾经有过什么）
2. **删掉所有分发表里指向它的行**（`work-tracking/SKILL.md` 的调度表、
   各 skill 末尾的「与其他 skill 的关系」表、`AGENTS.md` 的分层导航表）

第 2 步漏掉的后果是实测过的：分发表指向一个不存在的 skill，agent 会照着走进死路。
