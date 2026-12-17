# Gamebench

**Gamebench 是为人与 AI 协同创作打造的游戏研发工位，让每一位创作者都能调动团队级的研发能力，将创意变成可玩的世界。**

## 复制给 AI

```text
请阅读 https://raw.githubusercontent.com/wochenlong/Gamebench/main/docs/bootstrap.md，在当前工作区搭建游戏研发工位并同步基本原则。
```

## 工位结构

```text
game-workspace/
├── AGENTS.md       AI 工作手册
├── docs/
│   ├── status.md   当前进度
│   ├── core/       项目定位与决策
│   ├── skills/     操作指南与工具说明
│   └── work/       阶段资料
├── scripts/
│   ├── stable/     稳定工具
│   └── staging/    临时与试验脚本
├── run/            构建包、截图与临时产物
├── logs/           操作记录与工作交接
├── projects/       游戏代码仓库
└── trash/          回收站
```

## 更新日志

- **2026-12-18** · [Windows 真机试玩](templates/workspace/docs/skills/playtest.md)加入 Freefall，支持 AI 连续操作并核对存档。
- **2026-12-18** · 默认只创建目录、手册和状态页，技能与工具按需获取。[方法来源](docs/design.md)
- **2026-12-17** · 支持一句话搭建空白工位。
