#!/usr/bin/env python3
"""Gamebench workspace lifecycle CLI. Python 3.10+, standard library only."""
import argparse
from contextlib import contextmanager
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import uuid


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(prefix=".gb-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(text.encode("utf-8") if isinstance(text, str) else text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def safe_path(root, value):
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError(f"需要工位内的相对路径: {value}")
    target = root / relative
    # Reject links even when they currently resolve inside the workspace.
    for part in (target, *target.parents):
        if part == root:
            break
        if part.is_symlink() or (hasattr(part, "is_junction") and part.is_junction()):
            raise ValueError(f"路径含符号链接或 junction: {value}")
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"路径越出工位: {value}")
    return target


@contextmanager
def lock(root):
    path = safe_path(root, ".gamebench.lock")
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError("工位正在写入或上次操作中断。确认无进程运行后再移除 .gamebench.lock")
    try:
        with os.fdopen(descriptor, "w") as stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        path.unlink()


def load(root):
    data = read_json(safe_path(root, "workspace.json"))
    if data.get("schema_version") != 1:
        raise ValueError("不支持此 workspace.json 版本")
    return data


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def status_text(data):
    state = data["status"]
    lines = [f"# {data['name']} 当前状态", "", "本文件由 Gamebench 生成，请通过 status update 更新。", "",
             f"- 修订号：{data['revision']}", f"- 更新时间：{data['updated_at']}"]
    labels = {"phase": "阶段", "goal": "当前目标", "next": "下一步", "blockers": "阻碍", "evidence": "依据"}
    lines.extend(f"- {label}：{state.get(key, '待填写')}" for key, label in labels.items())
    return "\n".join(lines) + "\n"


def save(root, data, action):
    data["revision"] += 1
    data["updated_at"] = timestamp()
    # Commit source of truth first. check reports a stale view after interruption;
    # status render repairs it without changing the source state.
    atomic_write(safe_path(root, "workspace.json"), json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    atomic_write(safe_path(root, "docs/status.md"), status_text(data))
    event = {"time": data["updated_at"], "revision": data["revision"], "action": action, "status": data["status"]}
    events = safe_path(root, "logs/events.jsonl")
    events.parent.mkdir(parents=True, exist_ok=True)
    with events.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False) + "\n")


def one_line(value):
    if not value.strip() or len(value) > 1000 or "\n" in value or "\r" in value:
        raise ValueError("字段须为 1 至 1000 字符的单行文本")
    return value


def initialize(target, name):
    target = target.absolute()
    if target.exists():
        raise ValueError("目标已存在，请选择一个新目录，避免覆盖已有内容")
    one_line(name)
    template = Path(__file__).resolve().parent.parent / "templates/workspace"
    if not template.is_dir():
        raise ValueError("缺少工位模板，请保留 Gamebench 仓库完整目录")
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".gamebench-init-", dir=target.parent))
    try:
        shutil.copytree(template, staging, dirs_exist_ok=True)
        for folder in ("scripts/stable", "scripts/staging", "trash"):
            (staging / folder).mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(__file__), staging / "scripts/stable/gamebench.py")
        data = {"schema_version": 1, "layout_version": 2, "name": name, "revision": 0, "updated_at": timestamp(),
                "status": {"phase": "筹备", "goal": "定义首个可验收切片", "next": "填写项目定义与需求卡", "blockers": "待核实", "evidence": "工位初始化"},
                "documents": [], "archives": []}
        save(staging, data, "init")
        staging.rename(target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return {"root": str(target), "revision": 1}


def document_path(root, value):
    path = safe_path(root, value)
    relative = path.relative_to(root).as_posix()
    if not relative.startswith("docs/") or relative.startswith("docs/archive/") or path.suffix != ".md":
        raise ValueError("生命周期管理仅支持 docs/ 下的 Markdown 文档")
    if relative.casefold() in {"docs/status.md", "docs/decisions.md", "docs/core/decisions.md",
                               "docs/core/project.md", "docs/project.md", "docs/skills/readme.md"}:
        raise ValueError("状态看板与决策记录是常驻入口")
    if not path.is_file():
        raise ValueError(f"文档不存在: {relative}")
    return relative


def retire(root, data, source, replacement, after):
    source = document_path(root, source)
    replacement = document_path(root, replacement)
    date.fromisoformat(after)
    if source == replacement:
        raise ValueError("替代文档须与旧文档不同")
    if any(item["path"] in (source, replacement) for item in data["documents"]):
        raise ValueError("旧文档已登记，或替代文档也在退役队列中")
    if any(item["replacement"] == source for item in data["documents"]):
        raise ValueError("仍有待归档文档依赖此替代文档")
    if any(item["source"] in (source, replacement) and item["state"] != "restored" for item in data["archives"]):
        raise ValueError("文档已有归档或未完成操作")
    item = {"path": source, "replacement": replacement, "archive_after": after, "sha256": digest(safe_path(root, source))}
    data["documents"].append(item)
    save(root, data, "retire")
    return item


def archive_plan(root, data):
    plan = []
    for item in data["documents"]:
        if date.fromisoformat(item["archive_after"]) > date.today():
            continue
        source = safe_path(root, item["path"])
        replacement = safe_path(root, item["replacement"])
        if not replacement.is_file() or not source.is_file() or digest(source) != item["sha256"]:
            raise ValueError(f"文档已变化或替代文档缺失，请重新核实退役登记: {item['path']}")
        plan.append(item)
    return plan


def stub_text(entry):
    parent = Path(entry["source"]).parent.as_posix()
    archived = os.path.relpath(entry["archive"], parent).replace("\\", "/")
    replacement = os.path.relpath(entry["replacement"], parent).replace("\\", "/")
    return f"# 文档已归档\n\n[当前文档](<{replacement}>) · [历史原文](<{archived}>)\n\n归档编号 `{entry['id']}`。\n"


def archive(root, data, apply):
    if any(entry["state"] == "pending" for entry in data["archives"]):
        raise ValueError("存在中断的归档，请先用 restore 恢复对应编号")
    plan = archive_plan(root, data)
    if not apply:
        return {"dry_run": True, "candidates": plan}
    completed = []
    for item in list(plan):
        identifier = uuid.uuid4().hex
        entry = {"id": identifier, "source": item["path"], "replacement": item["replacement"],
                 "archive": f"trash/{date.today().isoformat()}/{identifier}/{item['path']}",
                 "sha256": item["sha256"], "state": "pending", "time": timestamp()}
        source = safe_path(root, entry["source"])
        destination = safe_path(root, entry["archive"])
        data["archives"].append(entry)
        save(root, data, "archive_pending")
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation prevents accidental replacement of another archive.
        with destination.open("xb") as output:
            output.write(source.read_bytes())
            output.flush()
            os.fsync(output.fileno())
        atomic_write(source, stub_text(entry))
        entry["state"] = "archived"
        data["documents"].remove(item)
        save(root, data, "archive")
        completed.append(entry)
    return {"archived": completed}


def restore(root, data, identifier):
    entry = next((item for item in data["archives"] if item["id"] == identifier), None)
    if entry is None:
        raise ValueError("归档编号不存在")
    if entry["state"] == "restored":
        return {"restored": identifier, "already_restored": True}
    source = safe_path(root, entry["source"])
    archived = safe_path(root, entry["archive"])
    source_original = source.is_file() and digest(source) == entry["sha256"]
    if source.exists() and not source_original and source.read_text(encoding="utf-8") != stub_text(entry):
        raise ValueError("原路径内容已变化，恢复将覆盖新内容，操作已停止")
    if not source_original:
        if not archived.is_file() or digest(archived) != entry["sha256"]:
            raise ValueError("归档缺失或哈希不符，无法恢复")
        atomic_write(source, archived.read_bytes())
    # Keep the immutable archive as recovery evidence. Retiring again requires
    # an explicit registration, so the restored file will not be archived daily.
    entry["state"] = "restored"
    data["documents"] = [item for item in data["documents"] if item["path"] != entry["source"]]
    save(root, data, "restore")
    return {"restored": identifier}


def check(root, data):
    problems = []
    required = ["AGENTS.md", "workspace.json", "docs/status.md", "docs/skills/README.md",
                "logs/handoffs.md", "logs/file-operations.md", "run/README.md", "projects/README.md"]
    layout = data.get("layout_version", 1)
    if layout == 1:
        required.extend(["docs/project.md", "docs/decisions.md", "scripts/gamebench.py"])
    elif layout == 2:
        required.extend(["docs/core/project.md", "docs/core/decisions.md", "scripts/stable/gamebench.py"])
        for folder in ("docs/work", "scripts/staging", "trash"):
            if not safe_path(root, folder).is_dir():
                problems.append(f"缺少目录 {folder}")
    else:
        problems.append(f"未知工位布局 {layout}")
    for value in required:
        if not safe_path(root, value).is_file():
            problems.append(f"缺少 {value}")
    status = safe_path(root, "docs/status.md")
    if status.is_file() and status.read_text(encoding="utf-8") != status_text(data):
        problems.append("状态视图与源数据不一致，请运行 status render")
    if status.is_file() and len(status.read_text(encoding="utf-8").splitlines()) > 60:
        problems.append("状态看板超过 60 行")
    for entry in data["archives"]:
        if entry["state"] == "pending":
            problems.append(f"归档中断，请 restore {entry['id']}")
        if entry["state"] == "archived":
            path = safe_path(root, entry["archive"])
            if not path.is_file() or digest(path) != entry["sha256"]:
                problems.append(f"归档内容异常 {entry['id']}")
            source = safe_path(root, entry["source"])
            if not source.is_file() or source.read_text(encoding="utf-8") != stub_text(entry):
                problems.append(f"归档索引异常 {entry['source']}")
    if not any(entry["state"] == "pending" for entry in data["archives"]):
        archive_plan(root, data)
    return {"ok": not problems, "problems": problems, "revision": data["revision"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("target", type=Path)
    init.add_argument("--name", required=True)
    for name in ("check", "status", "retire", "trash", "archive", "restore"):
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, default=Path.cwd())
        if name == "status":
            command.add_argument("operation", choices=("show", "update", "render"))
            command.add_argument("--expected-revision", type=int)
            for field in ("phase", "goal", "next", "blockers", "evidence"):
                command.add_argument(f"--{field}", type=one_line)
        elif name == "retire":
            command.add_argument("path")
            command.add_argument("--replacement", required=True)
            command.add_argument("--after", required=True)
        elif name in ("trash", "archive"):
            command.add_argument("--apply", action="store_true")
        elif name == "restore":
            command.add_argument("id")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            result = initialize(args.target, args.name)
        else:
            root = args.root.resolve(strict=True)
            # All reads share the lock to avoid reading between transaction steps.
            with lock(root):
                data = load(root)
                if args.command == "check":
                    result = check(root, data)
                elif args.command == "retire":
                    result = retire(root, data, args.path, args.replacement, args.after)
                elif args.command in ("trash", "archive"):
                    result = archive(root, data, args.apply)
                elif args.command == "restore":
                    result = restore(root, data, args.id)
                elif args.operation == "show":
                    result = {"revision": data["revision"], "status": data["status"]}
                elif args.operation == "render":
                    atomic_write(safe_path(root, "docs/status.md"), status_text(data))
                    result = {"rendered": True, "revision": data["revision"]}
                else:
                    if args.expected_revision != data["revision"]:
                        raise ValueError("状态修订号已变化或未提供 --expected-revision，请先 status show")
                    changes = {key: getattr(args, key) for key in data["status"] if getattr(args, key) is not None}
                    if not changes or not args.evidence:
                        raise ValueError("状态更新须提供字段及 --evidence")
                    data["status"].update(changes)
                    save(root, data, "status_update")
                    result = {"revision": data["revision"], "status": data["status"]}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result.get("ok") is False else 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
