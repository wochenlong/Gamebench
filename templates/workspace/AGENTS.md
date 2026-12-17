# 游戏研发基本原则

**软偏好写进文档，硬约束交给程序。** 能明确判定的底线，用脚本、测试或权限机制执行。尚未落实的检查要标明。

- 接手开发先看 `docs/status.md`，只查当前任务需要的资料。
- 动手前明确目标和验收方法，优先复用已有结论和脚本。
- 保留用户改动，保护私密信息，遵循项目权限和提交规则。
- 从实际入口验证结果，如实记录未验证项。进度有变化时更新状态，重要决定写入 `docs/core/decisions.md`。

核心依据查 `docs/core/`，阶段资料放 `docs/work/`。优先运行 `scripts/stable/`，试验脚本放 `scripts/staging/`。仅追溯或恢复时查看 `trash/`。

仅在任务匹配时读取 `docs/skills/` 下对应文件。复杂开发 → `workflow.md`，工具与规则维护 → `rules.md`，多 Agent 协作 → `collaboration.md`，玩法与画面验收 → `playtest.md`，状态与回收站 → `README.md`。
