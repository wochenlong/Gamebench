# Gamebench

**Gamebench 是为人与 AI 协同创作打造的游戏研发工位，让每一位创作者都能调动团队级的研发能力，将创意变成可玩的世界。**

## 复制给 AI

```text
请阅读 https://github.com/wochenlong/Gamebench/blob/main/docs/bootstrap.md，在当前工作区搭建游戏研发工位并同步基本原则。
```

## 工位结构

```text
game-workspace/
├── AGENTS.md       AI 工作手册
├── workspace.json  项目状态与回收记录
├── docs/           状态看板
│   ├── core/       项目定位与决策
│   ├── skills/     操作指南与工具说明
│   └── work/       阶段资料与模板
├── scripts/
│   ├── stable/     稳定工具
│   └── staging/    临时与试验脚本
├── run/            构建包、截图与临时产物
├── logs/           操作记录与工作交接
├── projects/       游戏代码仓库
└── trash/          回收站
```

## 更新日志

- **2026-12-18** · 文档按用途、脚本按稳定性分组，回收站移至根目录。[方法来源](docs/design.md)
- **2026-12-17** · 支持一句话搭建空白工位。
