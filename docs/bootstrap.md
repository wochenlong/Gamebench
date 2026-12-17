# 搭建轻量游戏工位

搭建只读本指南和本地必要规则。直接创建目录与文件，禁止克隆或下载仓库、复制整套模板、安装依赖或预取技能。无需询问游戏方向。

1. 优先使用用户指定位置。当前目录已是工位时原地补缺，否则默认使用当前目录下的 `game-workspace/`。保留已有文件、状态和自定义规则，重复执行时避免嵌套、重复追加或覆盖。
2. 创建以下目录，允许为空。新工位只写两个文件。将下方手册写入 `AGENTS.md`，将“工位就绪，等待开发任务”写入 `docs/status.md`。已有手册只补缺失且相容的原则。

```text
docs/core/
docs/skills/
docs/work/
scripts/stable/
scripts/staging/
logs/
projects/
run/
trash/
```

## AGENTS.md

```md
# 游戏研发基本原则

- 软偏好写进文档，硬约束用程序检查。尚未实现的检查要标明。
- 接手先看 docs/status.md。核心依据查 docs/core/，阶段资料放 docs/work/，仅追溯时查 trash/。
- 动手前明确目标、边界和验收办法。保留用户改动，保护私密信息，遵循项目权限。
- 优先复用 scripts/stable/，新工具在 scripts/staging/ 验证。操作说明放 docs/skills/。
- 具体任务缺少方法时，按需从 https://github.com/wochenlong/Gamebench/tree/main/templates/workspace/docs/skills 选读单项，适配后留在本地。
- 真机试玩时按需读取上述技能目录的 playtest.md。
- 从实际入口验证，说明未验证项。进度变化时更新状态，重要决定和交接留痕。
```

3. 核对目录、手册和状态文件。成功只回复工位路径和检查结果，失败说明阻碍。
