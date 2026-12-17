# 搭建 Gamebench

只搭建工位并同步基本原则。无需询问游戏方向。技能随模板复制，搭建时不读取技能正文、项目模板或历史记录。

1. 遵循当前工作区规则。优先复用本地 Gamebench，缺少时将 `https://github.com/wochenlong/Gamebench.git` 浅克隆到临时目录。
2. 默认在当前工作区新建 `game-workspace/`。用 Python 3.10+ 执行下列命令，替换仓库路径，将 N 换成初始化返回的修订号。

```sh
python "<仓库路径>/scripts/gamebench.py" init game-workspace --name "游戏研发工位"
python game-workspace/scripts/stable/gamebench.py status update --root game-workspace --expected-revision N --phase "工位就绪" --goal "准备开发环境" --next "等待任务" --blockers "无" --evidence "初始化完成"
```

执行前先检查。若当前目录或目标已是工位，跳过以上命令，保留现有状态和自定义规则，仅补齐缺失文件与相容的基本原则。避免嵌套和覆盖已有文件。

3. 在工位根目录读取并遵循 `AGENTS.md`，执行 `python scripts/stable/gamebench.py check`（旧工位用原入口 `scripts/gamebench.py`）。成功只回复工位路径和检查结果，失败说明具体阻碍。
