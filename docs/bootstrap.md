# 给 AI 的工位搭建说明

只搭建并验收工位。无需询问游戏想法、项目名称、玩法或引擎。项目定义和需求卡保留为模板，等用户提出具体开发任务时再填写。

## 1. 确认现场

先检查当前目录及默认子目录 `game-workspace/` 的工作手册、状态和 Git 变更。已有工位就检查并补齐缺项，避免重复嵌套。

查看本地 Git 和 Python，脚本需要 Python 3.10+。先核实可用工具，安装依赖按当前环境授权处理。缺少联网或文件写入能力时，明确说明具体限制及未完成项。

## 2. 获取完整模板

若本地已有 Gamebench，读取其中 `README.md`、`templates/workspace/AGENTS.md` 和 `templates/workspace/docs/skills/README.md`。否则将 `https://github.com/wochenlong/Gamebench.git` 克隆到当前授权工作区内的工具或临时目录，再读这些文件。记录使用的提交号。

GitHub 页面无法提取正文时，可读取 `https://raw.githubusercontent.com/wochenlong/Gamebench/main/docs/bootstrap.md`。模板和脚本取自同一仓库提交，避免只读目录树后凭印象重建工具。

## 3. 建立工位

用户未指定目录时，在当前授权工作区内新建 `game-workspace/`。将命令中的 Gamebench 路径换成本地仓库路径。

```sh
python "<Gamebench路径>/scripts/gamebench.py" init game-workspace --name "游戏研发工位"
```

生成以下结构，允许代码仓库区暂时为空。

```text
工位/
  AGENTS.md
  workspace.json
  docs/             项目、状态、决策、技能和经验
  scripts/          可重复操作
  run/              构建包、验收与临时产物
  logs/             文件操作、状态事件与交接
  projects/         游戏代码仓库
```

已有项目先遵循现有规范，按缺口补齐。初始化脚本只接受全新目录，可先在工作区内临时目录生成模板，再逐项合并需要的文件。现有工作手册、状态、Git 仓库和用户文件须保留，新增规则与现有规则有冲突时说明差异。已有状态和 JSON 结构须先识别再迁移，迁移前备份并验证。现有代码位置保持其已知入口，在 `docs/project.md` 登记路径即可。文件合并前查看差异，源工位文件包含真实项目信息时只提炼通用规范。

## 4. 验收与交付

进入工位根目录，执行以下命令。仅对本次新建的工位更新初始看板，以 show 返回的修订号替换 N。已有工位保留原有目标和进度，只运行 show 和 check。

```sh
python scripts/gamebench.py status show
python scripts/gamebench.py status update --expected-revision N --phase "工位就绪" --goal "提供通用游戏研发环境" --next "等待开发任务" --blockers "无" --evidence "工位初始化完成"
python scripts/gamebench.py check --root .
```

核对检查结果、模板和已有文件，记录文件操作及验收结论。检查失败时修复并复验，仍有阻碍则如实记录。交付工位实际路径、检查结果和下次会话入口 `AGENTS.md`。至此结束搭建。
