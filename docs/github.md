# GitHub 连接

Git HTTPS 使用系统 Git Credential Manager。若 Git 正常而 `gh` 返回 401，可能是进程环境变量 `GH_TOKEN` / `GITHUB_TOKEN` 或 `gh` 保存的凭据失效。避免在诊断输出、命令参数、文件和日志中打印凭据。

本仓库提供 Git Credential Manager 到 GitHub CLI 的进程内适配器。

```sh
python scripts/github.py api user --jq .login
python scripts/github.py repo view wochenlong/Gamebench --json nameWithOwner,viewerPermission
python scripts/github.py pr list --repo wochenlong/Gamebench
```

适配器通过 `git credential fill` 非交互读取 github.com 凭据，仅在 `gh` 子进程内设置 `GH_TOKEN`，退出后释放。凭据由系统凭据管理器维护，仓库仅保存适配代码。继承的失效环境变量因此可被当前有效凭据覆盖。

`gh auth login --with-token` 可能要求 `read:org` 等额外 scope。已有凭据能访问目标仓库时，可通过适配器使用实际所需 API。每个写操作仍以目标仓库实际权限为准，API 返回权限失败时重新核对凭据范围。

部分 `gh pr edit` 的 GraphQL 查询会附带组织字段并触发额外 scope 要求。可改用已有 `repo` 权限支持的 REST 接口，例如 `python scripts/github.py api --method PATCH repos/OWNER/REPO/pulls/NUMBER --input 本地JSON文件`。请求文件只包含需要更新的 PR 字段，正文保留真实换行，按现有权限完成操作。

2026-12-17 已在本机验证 `api user` 返回制作人账号，仓库查询返回 `ADMIN`。本机直接运行 `gh` 的旧登录配置与当前宿主进程环境变量仍需用户在对应环境中重新登录或清理，Gamebench 后续操作统一使用适配器。
