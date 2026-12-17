# Gamebench

**Gamebench 是为人与 AI 协同创作打造的游戏研发工位，让每一位创作者都能调动团队级的研发能力，将创意变成可玩的世界。**

Gamebench is a game development workspace built for human–AI collaboration, empowering every creator with team-level capabilities to turn ideas into playable worlds.

## 复制给 AI，开始搭建

把下面这段发给能联网并操作本地文件的 AI，补上你的游戏想法即可。

```text
请阅读 https://github.com/wochenlong/Gamebench/blob/main/docs/bootstrap.md，按其中流程在当前工作区搭建游戏研发工位并验收。
我想做的游戏是：【填写你的想法】。请先完成工位搭建，再根据这个想法整理项目定义与首个可玩切片。
```

已将 Gamebench 下载到本地时，把链接换成 `Gamebench/docs/bootstrap.md` 的实际路径。后续换一个 AI 会话，让它先读工位中的 `AGENTS.md` 和 `docs/status.md`，即可从当前进度接手。

## 手动搭建

需要 Python 3.10+，运行时仅使用标准库。克隆本仓库后，在 Gamebench 目录执行。

```sh
python scripts/gamebench.py init ../my-game-workspace --name "我的游戏"
python scripts/gamebench.py check --root ../my-game-workspace
```

生成的工位自带命令脚本，可独立使用。首次创建采用全新目标目录，已有内容会被保留并报告冲突。

```text
my-game-workspace/
├── AGENTS.md                 AI 工作手册与操作索引
├── workspace.json            当前状态与文档生命周期数据
├── docs/                     项目定义、状态、决策、经验与技能
├── scripts/                  可重复执行的操作
├── run/                      构建包、截图与临时产物
├── logs/                     操作、状态事件与工作交接
└── projects/                 实际游戏代码仓库
```

从外层工位启动 AI，先填写 `docs/project.md`，让它读 `AGENTS.md` 和 `docs/status.md` 后再开始具体任务。

## 持续维护

```sh
python scripts/gamebench.py status show --root ../my-game-workspace
python scripts/gamebench.py status update --root ../my-game-workspace --expected-revision 1 --phase "原型" --next "验证第一个可玩切片" --evidence "制作人确认"
python scripts/gamebench.py retire docs/design-v1.md --root ../my-game-workspace --replacement docs/design-v2.md --after 2026-12-31
python scripts/gamebench.py archive --root ../my-game-workspace
python scripts/gamebench.py archive --root ../my-game-workspace --apply
python scripts/gamebench.py restore 归档编号 --root ../my-game-workspace
```

状态带依据与修订号，跨会话更新可检测旧版本冲突。归档依据显式退役关系和到期日期自动执行，保留历史原文、内容哈希与原路径索引，支持恢复。用系统任务计划定时调用 `archive --apply` 可做周期维护。

操作与中断恢复见 [工位手册](templates/workspace/docs/skills/README.md)，第一版范围与验收见 [需求卡](docs/requirements.md)。

GitHub CLI 可通过 [Git 凭据适配器](docs/github.md) 复用系统已有登录，命令示例为 `python scripts/github.py repo view wochenlong/Gamebench`。

## 研发经验怎样复用

先调查入口、状态归属与依赖，写清玩家输入和可观察反馈，再实现并验证。任务结束维护当前状态与交接，把已验证的重复操作固化为脚本，把解决问题的条件、证据和限制写成经验卡。地图和状态迁移清点所有消费者，旧存档覆盖前保留备份，可见交互附实机验收，AI 动作经游戏规则校验。

这套结构源于《给 AI 一个工位》以及游戏研发实践的脱敏提炼。设计来源与增补见 [设计说明](docs/design.md)。模板升级时通过 Git 对比并合入已有工位，第一版初始化器只创建新目录。

## 开发与验证

```sh
python -m unittest discover -s tests -v
python scripts/gamebench.py check --root .
```

CI 在 Ubuntu 和 Windows、Python 3.10 与 3.13 上验证。当前处于工位基础版，后续通过真实游戏项目检验引擎工具接入、经验检索与自动化协作需求。
