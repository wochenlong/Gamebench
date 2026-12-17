# 游戏研发工位

Gamebench 是为人与 AI 协同创作打造的游戏研发工位，让每一位创作者都能调动团队级的研发能力，将创意变成可玩的世界。

先读 `AGENTS.md` 与 `docs/status.md`，有具体开发任务时再填写 `docs/project.md`。把游戏代码仓库放在 `projects/`，从外层工位启动 AI。运行环境为 Python 3.10+。

```sh
python scripts/gamebench.py check
python scripts/gamebench.py status show
python scripts/gamebench.py status update --expected-revision 1 --phase "原型" --goal "验证首个切片" --next "完成需求卡" --evidence "制作人确认"
python scripts/gamebench.py archive
```

常用操作与失败恢复见 `docs/skills/README.md`。每个任务结束更新状态、记录验证与交接，把能复用的结论写成经验卡。
