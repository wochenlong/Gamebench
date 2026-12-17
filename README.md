# Gamebench

**Gamebench 是为人与 AI 协同创作打造的游戏研发工位，让每一位创作者都能调动团队级的研发能力，将创意变成可玩的世界。**

## 复制给 AI

```text
请阅读 https://github.com/wochenlong/Gamebench/blob/main/docs/bootstrap.md，按其中流程在当前工作区搭建游戏研发工位并验收。
```

## 工位结构

```text
game-workspace/
├── AGENTS.md       AI 工作手册
├── workspace.json  项目状态与归档登记
├── docs/           状态看板、设计决策与研发经验
├── scripts/        可复用的自动化脚本
├── run/            构建包、截图与临时产物
├── logs/           操作记录与工作交接
└── projects/       游戏代码仓库
```

## 更新日志

- **2026-12-18** · 新增[游戏验收清单](templates/workspace/docs/skills/workflow.md#游戏验收)，按改动选用。
- **2026-12-18** · 参考 [IryNeko 的 AI 编程系列](docs/design.md#iryneko-的-ai-编程系列)，补充需求验收、跨会话交接与经验复用指引。
- **2026-12-17** · 首版上线。一句提示词即可搭建空白工位，支持跨会话交接、旧文档到期归档与恢复。
