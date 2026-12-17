# 工位操作手册

Python 3.10+，运行 `python scripts/stable/gamebench.py --help`。所有操作均支持 `--root 工位绝对路径`，从任意目录运行时须指定。输出为 JSON，成功退出 0，校验失败退出 1。

## 状态
`status show` 查看当前修订号。`status update --expected-revision N --goal "目标" --next "下一步" --evidence "验证依据"` 更新。支持 `--phase`、`--blockers`，每个字段为不超过 1000 字符的单行文本。写入用互斥锁和文件原子替换，过期修订拒绝更新。事件追加 `logs/events.jsonl`。

`docs/status.md` 为生成视图。若中断后视图过时，运行 `status render` 重建，再 `check`。源数据已提交而事件写入失败时，查看 `workspace.json` 确认结果，勿假定命令报错代表整次回滚。事件日志用于辅助追溯，Git 提交用于持久版本历史。

## 回收站
先确认替代文档。使用 trash 预览，追加 --apply 执行。旧命令 archive 仍可用，旧记录按原路径恢复。自动回收仅处理登记的 Markdown 文档。废弃脚本手动移入 trash 时，保留原路径并在日志注明时间和原因。

```sh
python scripts/stable/gamebench.py retire docs/work/design-v1.md --replacement docs/work/design-v2.md --after 2026-12-31
python scripts/stable/gamebench.py trash
python scripts/stable/gamebench.py trash --apply
python scripts/stable/gamebench.py restore 归档编号
python scripts/stable/gamebench.py check
```

归档仅扫描显式登记的文档，到期日按运行机器本地日期判断。登记时保存哈希，之后内容变化会拒绝归档。状态看板和决策记录为常驻入口。替代文档须存在且保持现行状态。归档原文进入 `trash/日期/编号/docs/`，原路径保留相对链接索引，现有 Markdown 引用继续可用。目录中含符号链接或 junction 的路径拒绝写入。

恢复保留历史副本，按哈希校验原文，原路径内容变化时拒绝覆盖。重复恢复安全返回。恢复后移除退役登记，后续再次归档须重新登记。归档执行按文件提交，批次中断后已完成项保留，待完成项显示 `pending` 并可用对应编号恢复。

若进程被强制终止，先核实无 Gamebench 进程运行，再手动移除工位 `.gamebench.lock`，运行 `check`，按提示 `restore` 或 `status render`。锁文件本身含进程号。多人协作优先各用独立 Git 工作树，合并 `workspace.json` 时人工核对状态与文档登记。

## 定时运行
可在本机任务计划程序或 cron 中调用绝对路径的 `python .../scripts/stable/gamebench.py trash --root ... --apply`，捕获退出码和输出。先验证预览结果。第一版提供执行命令，定时任务安装需按所在环境单独配置。

## 固化操作
重复需求先验证已有步骤，再写脚本与技能说明。说明包含输入、输出、失败条件和恢复方式。执行遵循脚本，修改脚本走 PR 审查。密钥与私人资料按工位边界管理。

开发任务参阅[质量控制与场景复用](workflow.md)，按需复用调研、计划和验收记录。
