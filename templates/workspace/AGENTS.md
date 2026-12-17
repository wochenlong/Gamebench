# AI 游戏研发工位

## 开工
先读 `docs/status.md`，再按需读 `docs/project.md`、`docs/decisions.md`、`logs/handoffs.md` 末尾。正式代码仓库与分支见项目定义。状态过时或缺少依据时先核实，并用状态命令更新。

## 工作方法
先弄清玩家要做什么、怎样算完成、谁来判断。复杂任务用 [需求卡](docs/templates/task.md) 写清改动范围和验收方法。优先查已有结论与脚本，反复失败时先核实前提。详见[质量控制与场景复用](docs/skills/workflow.md)。

## 工位布局
- `projects/` 放实际代码仓库，入口与运行方式写入项目定义。
- `docs/` 放现行设计、调研、决策和技能说明。
- `scripts/` 放已验证的重复操作，输入、输出及失败条件写入 `docs/skills/`。
- `run/` 放导出包、截图与临时验证结果，默认忽略生成文件。
- `logs/` 放脱敏事件、逐文件操作记录与交接结论。
- `workspace.json` 为状态和归档登记的源数据，`docs/status.md` 为生成的阅读入口。

## 修改与交付
保留既有未提交改动。使用功能分支和 PR，经独立审查后合入。运行相关测试。涉及玩法或画面时，按[实机验收清单](docs/skills/workflow.md#游戏验收)检查玩家操作和视觉反馈，记录未验证项。

项目文件实际操作逐文件追加 `logs/file-operations.md`，记时间、作者、动作、路径及原因，日志自身免记。交接追加 `logs/handoffs.md`，记录完成、依据、未验证与下一步。重要选择追加 `docs/decisions.md`。

## 状态与归档
`python scripts/gamebench.py status show` 读取修订号。更新时带 `--expected-revision` 和 `--evidence`，冲突后重读再决定。旧文档用 `retire` 显式登记替代关系和到期日期，`archive` 默认预览，`archive --apply` 自动处理到期登记。归档保留原路径索引，历史文件仅供追溯。维护前运行 `check`。

## 权限与信息
密钥保存在进程环境或本地凭据工具，私人资料与授权素材按项目边界管理。对外发送消息、发布和不可逆操作依据制作人授权执行。稳定脚本执行按说明运行，脚本与规范变化走审查。
