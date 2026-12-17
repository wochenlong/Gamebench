# Gamebench 开发手册

**软偏好写进文档，硬约束交给程序。** 能明确判定的底线，用脚本、测试或权限机制执行。尚未落实的检查要标明。

## 开工
先读 `docs/status.md`、`docs/requirements.md` 和当前任务涉及的脚本与测试。仓库内维护通用工位模板，`templates/workspace/` 是用户新项目的起点。根目录 `workspace.json` 记录本仓库状态，`docs/status.md` 由工具生成。

## 修改与验证
开发任务先明确场景、输入输出、验收办法和判断人。查项目术语、已有结论与对应脚本，按需追踪定义和调用方。复杂任务先核对计划再动手，按阶段交接。反复失败且没有新证据时暂停重试，记录差异并排查前提。详见[质量控制与场景复用](templates/workspace/docs/skills/workflow.md)。

先确认使用场景、输入输出和验收方式。复用 Python 标准库，支持 Python 3.10+、Windows、macOS、Linux，命令从任意工作目录可执行。新增外部依赖须说明用途。

运行 `python -m unittest discover -s tests -v` 和 `python scripts/gamebench.py check --root .`。状态与归档涉及用户文件，验证冲突、重复执行、失败恢复、路径越界与链接行为。修改模板后验证实际初始化出的工位。

## 文件与 Git
Gamebench 纯文字修改直接提交并推送 main，无需 PR。涉及代码、配置或自动化行为的变更走功能分支、PR 和独立审查。保留用户既有修改。项目特有的人设、密钥、机器地址、聊天记录、素材及原始 PPT 留在来源项目。通用经验以脱敏后的规则与验收方法维护。

文件操作按北京时间逐文件追加到 `logs/file-operations.md`，记录作者、动作、路径和原因，日志自身免记。任务结论追加 `logs/handoffs.md`。新决策追加 `docs/decisions.md`，已确认事实与建议分别注明。

## 生命周期
状态用 `status update` 更新并记录依据。旧文档先用 `retire` 登记替代文件和到期日期，再运行 `archive` 预览，`archive --apply` 执行。归档保留原路径索引，恢复前核对内容。模板和脚本按上述 Git 规则提交。
