#!/usr/bin/env python3
"""只读检查本项目 SDD 配置和文档连接；不判断视觉质量或用户确认。"""

import argparse
import re
import shutil
import tempfile
from pathlib import Path


ACTIONS = (
    "start", "spec", "prototype", "design", "plan", "implement",
    "review", "deliver", "change", "handoff", "status",
)
STATES = {"待开始", "进行中", "已完成", "已取消"}
ROOT_DOCS = (
    "AGENTS.md", "README.md", "ui-workflow.md", "sdd-workflow.md",
    "sources.md", "changes.md", "tasks.md", "reviews.md", "references.md",
)


def prose(text):
    return re.sub(r"^```[^\n]*\n.*?^```\s*$", "", text, flags=re.M | re.S)


def validate(root):
    errors = []
    files = set()

    def require(relative):
        path = root / relative
        if not path.is_file():
            errors.append(f"缺少文件：{relative}")
        else:
            files.add(path)
        return path

    for name in ROOT_DOCS:
        require(name)
    for folder in (
        ".trae/rules", ".trae/commands", ".trae/agents",
        ".trae/skills/ui-sdd", ".trae/specs", "tasks", "reviews",
    ):
        files.update((root / folder).rglob("*.md"))

    skill = require(".trae/skills/ui-sdd/SKILL.md")
    stages = require(".trae/skills/ui-sdd/references/stages.md")
    operations = require(".trae/skills/ui-sdd/references/operations.md")
    for name in ("spec-design", "task-review", "records"):
        require(f".trae/skills/ui-sdd/assets/{name}.md")

    def metadata(path):
        if not path.is_file():
            return {}
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n(.+)", text, re.S)
        if not match:
            errors.append(f"缺少 frontmatter 或正文：{path.relative_to(root)}")
            return {}
        result = {}
        # 本项目入口统一使用简单、无引号的 YAML 标量。
        for line in match[1].splitlines():
            field = re.fullmatch(r"([A-Za-z]+): ([^\n]+)", line)
            if not field:
                errors.append(f"不符合本项目标量格式：{path.relative_to(root)}")
                continue
            key, value = field.groups()
            if key in result or value.startswith(("'", '"')) or ": " in value:
                errors.append(f"无效或重复字段 {key}：{path.relative_to(root)}")
            result[key] = value
        expected = path.parent.name if path.name == "SKILL.md" else path.stem
        if result.get("name") != expected:
            errors.append(f"name 与文件位置不一致：{path.relative_to(root)}")
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", result.get("name", "")):
            errors.append(f"name 格式错误：{path.relative_to(root)}")
        description = result.get("description", "")
        if not description or any(word in description for word in ("<", ">", "TODO")):
            errors.append(f"description 无效：{path.relative_to(root)}")
        return result

    metadata(skill)
    for action in ACTIONS:
        command = require(f".trae/commands/sdd-{action}.md")
        metadata(command)
        if command.is_file():
            text = command.read_text(encoding="utf-8")
            if f"动作 `{action}`" not in text or ".trae/skills/ui-sdd/SKILL.md" not in text:
                errors.append(f"命令路由不完整：{command.name}")
        if operations.is_file() and not re.search(
            rf"^## {action}：", operations.read_text(encoding="utf-8"), re.M
        ):
            errors.append(f"缺少动作步骤：{action}")

    for name in ("sdd-spec-reviewer", "sdd-evidence-reviewer"):
        agent = require(f".trae/agents/{name}.md")
        fields = metadata(agent)
        if fields.get("tools") != "Read, Glob, Grep":
            errors.append(f"专项检查工具范围发生变化：{name}")

    if stages.is_file():
        text = stages.read_text(encoding="utf-8")
        for number in range(1, 12):
            if not re.search(rf"^\| G{number} \|", text, re.M):
                errors.append(f"缺少节点：G{number}")

    rule_ids = {}
    for path in sorted(files):
        text = path.read_text(encoding="utf-8")
        body = prose(text)
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", body):
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                continue
            dest = target.split("#", 1)[0]
            if dest and not (path.parent / dest).exists():
                errors.append(f"断链：{path.relative_to(root)} → {target}")
        for identifier in re.findall(r"\*\*([A-Z]+-\d+)｜", body):
            if identifier in rule_ids:
                errors.append(f"规则重号：{identifier}")
            rule_ids[identifier] = path
        is_template = (root / ".trae/skills/ui-sdd/assets") in path.parents
        if "{{" in body and not is_template:
            errors.append(f"正文含未填写占位符：{path.relative_to(root)}")

    tasks_path = root / "tasks.md"
    if tasks_path.is_file():
        seen = set()
        for line in tasks_path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("| TASK-"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) != 4:
                errors.append("tasks.md 应只有编号、名称、状态、详情四列")
                continue
            identifier, _, state, detail = cells
            if not re.fullmatch(r"TASK-\d+\.\d+\.\d+", identifier) or identifier in seen:
                errors.append(f"任务编号无效或重复：{identifier}")
            seen.add(identifier)
            if state not in STATES:
                errors.append(f"任务状态无效：{state}")
            link = re.search(r"\[[^\]]+\]\((tasks/[^)]+)\)", detail)
            if not link or not Path(link[1]).name.startswith(identifier + "-"):
                errors.append(f"任务详情与编号不对应：{identifier}")
        for path in (root / "tasks").glob("TASK-*.md"):
            match = re.match(r"(TASK-\d+\.\d+\.\d+)-", path.name)
            if not match or match[1] not in seen:
                errors.append(f"任务未登记：{path.name}")

    return errors, len(files), len(rule_ids)


def self_test(root):
    """在临时副本中验证校验器，不改动项目。"""
    cases = (
        ("断链", "README.md", "\n[缺失文件](missing-sdd-file.md)\n", "断链："),
        ("非法状态", "tasks.md",
         "\n| TASK-9.9.9 | 样例 | 已阻塞 | [详情](tasks/TASK-9.9.9-example.md) |\n",
         "任务状态无效："),
        ("重复规则", ".trae/rules/sdd.md", "\n- **SDD-01｜重复**：样例。\n", "规则重号："),
        ("占位符", "README.md", "\n{{未填写}}\n", "正文含未填写占位符："),
    )
    with tempfile.TemporaryDirectory(prefix="ui-sdd-check-") as directory:
        fixture = Path(directory) / "project"
        for name in ROOT_DOCS:
            destination = fixture / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / name, destination)
        for folder in (".trae", "tasks", "reviews"):
            shutil.copytree(root / folder, fixture / folder,
                            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        errors, _, _ = validate(fixture)
        if errors:
            raise AssertionError(f"正常副本未通过：{errors}")
        print("PASS 正常副本")
        for label, relative, addition, expected in cases:
            path = fixture / relative
            original = path.read_text(encoding="utf-8")
            path.write_text(original + addition, encoding="utf-8")
            errors, _, _ = validate(fixture)
            path.write_text(original, encoding="utf-8")
            if not any(expected in item for item in errors):
                raise AssertionError(f"未检出{label}：{errors}")
            print(f"PASS 检出{label}")
        command = fixture / ".trae/commands/sdd-start.md"
        original = command.read_bytes()
        command.unlink()
        errors, _, _ = validate(fixture)
        command.write_bytes(original)
        if not any("缺少文件：.trae/commands/sdd-start.md" in item for item in errors):
            raise AssertionError("未检出缺失命令")
        print("PASS 检出缺失命令")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--self-test", action="store_true", help="在临时副本验证负向样例")
    args = parser.parse_args()
    errors, count, rules = validate(args.root.resolve())
    if errors:
        for error in errors:
            print(f"FAIL {error}")
        return 1
    print(f"PASS {count} 份 Markdown、{len(ACTIONS)} 个命令、{rules} 个规则编号；"
          "入口、节点、相对链接和任务总表检查通过。")
    print("范围：静态结构检查；不代表 TRAE 加载、实际 UI 执行或用户验收通过。")
    if args.self_test:
        self_test(args.root.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
