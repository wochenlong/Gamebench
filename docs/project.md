# 项目定义

- 名称：Gamebench，人与 AI 协同创作的游戏研发工位。
- 使用者：个人游戏创作者、小团队及协作 AI。
- 第一版范围：工位初始化、状态维护、旧文档归档恢复、模板与验证流水线，见 `docs/requirements.md`。
- 技术入口：Python 3.10+，`scripts/gamebench.py`，运行时依赖为标准库。
- 负责人：风吟负责方向与验收，Codex 执行本次基础实现，其他角色未指定。
- 测试：`python -m unittest discover -s tests -v`。
- 工位检查：`python scripts/gamebench.py check --root .`。
- GitHub：`wochenlong/Gamebench`，功能分支提交与 PR 审查。
- 模型和引擎工具：由使用此模板的项目单独登记。
- 设计来源：《给 AI 一个工位》与游戏研发实践，见 `docs/design.md`。
- 发布边界：当前 GitHub 仓库公开，仅上传脱敏通用实现。项目发布与许可证由制作人决定。

当前状态维护于 `workspace.json`，阅读入口为 `docs/status.md`。方向与取舍追加 `docs/decisions.md`，每条注明日期、依据、影响和是否已确认。
