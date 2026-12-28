"""Install one verified release of Clean Doc Writing. Python 3.9+, standard library."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import urllib.request
import uuid
import zipfile

NAME = "clean-doc-writing"
URL = "https://playbook.garychen.org/kits/Clean_Doc_Writing_Skill.zip"
SHA256 = "b25b5fa14678d9a2f72d9b47011a16fe1e81e7f9cb7a519f9b1958e39e9baaab"
FILES = ("SKILL.md", "references/skill-mechanics.md", "references/claude-md-mechanics.md")
TOOLS = {"claude": ".claude", "codex": ".agents"}
LIMIT = 1024 * 1024


def fetch(source=None):
    if source:
        stream = source.open("rb")
    else:
        stream = urllib.request.urlopen(URL, timeout=30)
    with stream:
        if not source and not stream.geturl().startswith("https://"):
            raise ValueError("下载被重定向到非 HTTPS 地址")
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("文件超过下载上限")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        raise ValueError(f"ZIP 与核对版本不一致，已停止。收到 SHA-256 {digest}")
    return unpack(raw)


def unpack(raw):
    allowed = {NAME + "/" + f for f in FILES}
    folders = {NAME + "/", NAME + "/references/"}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        seen = set()
        for info in archive.infolist():
            p = info.orig_filename
            if p in seen or p not in allowed | folders:
                raise ValueError(f"多余或重复的归档条目 {p!r}")
            seen.add(p)
            kind = stat.S_IFMT(info.external_attr >> 16)
            expected = stat.S_IFDIR if p in folders else stat.S_IFREG
            if kind not in (0, expected) or info.file_size > LIMIT or info.flag_bits & 1:
                raise ValueError(f"归档条目不符合要求 {p!r}")
        if allowed - seen:
            raise ValueError(f"缺少文件 {sorted(allowed - seen)}")
        payload = {f: archive.read(NAME + "/" + f) for f in FILES}
    for rel, data in payload.items():
        if not data.decode("utf-8-sig").strip():
            raise ValueError(f"文件为空 {rel}")
    lines = payload["SKILL.md"].decode("utf-8-sig").splitlines()
    if lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("SKILL.md 缺少开头的 frontmatter")
    header = lines[1:lines.index("---", 1)]
    names = [line for line in header if re.match(r"^name\s*:", line)]
    if len(names) != 1 or not re.fullmatch(r"""name\s*:\s*(["']?)clean-doc-writing\1\s*""", names[0]):
        raise ValueError("SKILL.md 的 name 必须是 clean-doc-writing")
    return payload


def state(path):
    # Refuse symlinks and Windows junctions between the confirmed root and the skill.
    for item in (path.parent.parent, path.parent, path):
        try:
            meta = item.lstat()
        except FileNotFoundError:
            return None
        if not stat.S_ISDIR(meta.st_mode) or getattr(meta, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"不是普通目录，无法安全安装 {item}")
    return meta.st_dev, meta.st_ino, meta.st_mtime_ns


def verify(path, payload):
    for rel, original in payload.items():
        dest = path / rel
        if dest.read_bytes() != original:
            raise ValueError(f"安装后文件不一致 {dest}")


def targets(root, tool):
    root = root.expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"目录不存在 {root}")
    keys = TOOLS if tool == "both" else (tool,)
    return [root / TOOLS[key] / "skills" / NAME for key in keys]


def plan(paths):
    result = []
    for dest in paths:
        before = state(dest)
        backup = None
        print("安装位置", dest)
        if before is not None:
            backup = dest.parent.parent / (NAME + "-backup-" + uuid.uuid4().hex[:12])
            print("已存在，旧目录将完整移到", backup)
            if input("确认备份并替换这一份？输入 REPLACE 继续，其他输入取消全部安装。 ").strip() != "REPLACE":
                return []
        result.append((dest, before, backup))
    print("将按需创建父目录，在各工具的 skills 目录旁临时暂存并校验。")
    if input("确认以上位置并安装？输入 YES 继续。 ").strip() != "YES":
        return []
    return result


def deploy(items, payload):
    """Retain the old version outside skill discovery and undo earlier targets on failure."""
    changes = []
    try:
        for dest, before, backup in items:
            if state(dest) != before:
                raise ValueError(f"确认后目录已变化 {dest}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dest.parent.parent, prefix=".cdw-") as tmp:
                stage = Path(tmp) / NAME
                for rel, data in payload.items():
                    file = stage / rel
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_bytes(data)
                verify(stage, payload)
                if state(dest) != before:
                    raise ValueError(f"写入前目录已变化 {dest}")
                if backup:
                    if os.path.lexists(backup):
                        raise FileExistsError(str(backup))
                    dest.rename(backup)
                changes.append((dest, backup, False))
                stage.rename(dest)
                changes[-1] = (dest, backup, True)
                verify(dest, payload)
    except BaseException:
        for dest, backup, written in reversed(changes):
            try:
                if written:
                    quarantine = dest.parent.parent / ("cdw-incomplete-" + uuid.uuid4().hex)
                    dest.rename(quarantine)
                    print("未完成版本已移出技能目录", quarantine, file=sys.stderr)
                if backup:
                    if os.path.lexists(dest):
                        raise FileExistsError(str(dest))
                    backup.rename(dest)
            except OSError as error:
                print("需手动恢复", dest, "备份", backup, error, file=sys.stderr)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="使用本地原版 ZIP，保留原文件")
    parser.add_argument("--check", action="store_true", help="只校验 ZIP，不安装")
    parser.add_argument("--project-root", type=Path, help="项目模式的项目根目录")
    args = parser.parse_args()
    if args.check:
        files = fetch(args.zip)
        print("原包校验通过", SHA256)
        for rel, data in files.items():
            print(rel, len(data), "bytes")
        return
    default = "claude" if os.getenv("CLAUDECODE") else "codex" if os.getenv("CODEX_THREAD_ID") else ""
    tool = input(f"安装给 claude / codex / both [{default or '请选择'}]？ ").strip().lower() or default
    if tool not in (*TOOLS, "both"):
        raise ValueError("请选择 claude、codex 或 both")
    scope = input("安装范围 global（全局）或 project（当前项目）？ ").strip().lower()
    if scope not in ("project", "global") or (scope == "global" and args.project_root):
        raise ValueError("请选择正确的范围，--project-root 只适用于 project")
    root = Path.home() if scope == "global" else args.project_root or Path.cwd()
    items = plan(targets(root, tool))
    if not items:
        print("已取消，未进行安装。")
        return
    payload = fetch(args.zip)
    deploy(items, payload)
    for dest, _, backup in items:
        print("安装成功，3 个文件逐字节核对通过", dest)
        if backup:
            print("保留备份", backup)
    if tool in ("claude", "both"):
        print("Claude Code 输入 /clean-doc-writing")
    if tool in ("codex", "both"):
        print("Codex 输入 $ 并选择 clean-doc-writing")
    print("如未显示，请新开会话。试试只读检查常用 Skill 或 CLAUDE.md。可随时编辑 SKILL.md 调整习惯。")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt, ValueError, OSError, zipfile.BadZipFile) as exc:
        sys.exit(f"已停止。{exc or '输入中断'}")
