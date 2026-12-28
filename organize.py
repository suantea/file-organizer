#!/usr/bin/env python3
"""file-organizer：按规则把一堆散乱文件自动归档，可预览、可撤销。

设计原则（安全第一）：
- **默认只预览、不动文件**；要真正移动必须显式加 --apply。
- **绝不覆盖已有文件**：目标重名时自动加序号。
- **每次移动都记 manifest**，一条命令即可撤销。
- 纯 Python 标准库，离线可用。

用法:
    python3 organize.py <目录>                    # 预览（默认 dry-run）
    python3 organize.py <目录> --apply             # 真正移动
    python3 organize.py <目录> --by ext|date|type  # 归档维度（默认 type）
    python3 organize.py <目录> --apply --to 归档目录
    python3 organize.py --undo 归档目录/_organize-manifest.json

维度说明:
    type  按文件大类（文档/图片/音视频/压缩包/代码/表格/其它）
    ext   按原始扩展名（每个扩展名一个文件夹）
    date  另外在类别下再分 年-月 子目录（按修改时间）
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

# 大类映射：扩展名 → 类别目录名
CATEGORY = {
    "文档": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".pages", ".wps"},
    "表格": {".xls", ".xlsx", ".csv", ".ods", ".numbers", ".et"},
    "演示": {".ppt", ".pptx", ".key", ".odp", ".dps"},
    "图片": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".heic", ".svg"},
    "音视频": {".mp3", ".wav", ".flac", ".aac", ".m4a", ".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv"},
    "压缩包": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "代码": {".py", ".js", ".ts", ".json", ".yaml", ".yml", ".sh", ".go", ".rs", ".java", ".css", ".html", ".sql"},
}


def classify_by_type(name: str) -> str:
    ext = Path(name).suffix.lower()
    for cat, exts in CATEGORY.items():
        if ext in exts:
            return cat
    return "其它"


def unique_target(target: Path) -> Path:
    """目标已存在时，自动加 _1/_2 序号，绝不覆盖。"""
    if not target.exists():
        return target
    stem, suffix, parent = target.stem, target.suffix, target.parent
    i = 1
    while True:
        cand = parent / f"{stem}_{i}{suffix}"
        if not cand.exists():
            return cand
        i += 1


def build_plan(root: Path, mode: str, dest_root: Path) -> list[dict]:
    plan = []
    for p in sorted(root.iterdir()):
        if not p.is_file() or p.name.startswith("."):
            continue
        if mode == "ext":
            ext = p.suffix.lower().lstrip(".") or "无扩展名"
            sub = ext
        else:  # type / date
            sub = classify_by_type(p.name)
        parts = [sub]
        if mode == "date":
            mtime = datetime.fromtimestamp(p.stat().st_mtime)
            parts.append(mtime.strftime("%Y-%m"))
        target_dir = dest_root.joinpath(*parts)
        plan.append({"src": str(p), "dir": str(target_dir), "name": p.name})
    return plan


def apply_plan(plan: list[dict], dest_root: Path, manifest_path: Path) -> list[dict]:
    moves = []
    for item in plan:
        src = Path(item["src"])
        target_dir = Path(item["dir"])
        target_dir.mkdir(parents=True, exist_ok=True)
        target = unique_target(target_dir / item["name"])
        shutil.move(str(src), str(target))
        moves.append({"from": str(src), "to": str(target)})
    manifest_path.write_text(
        json.dumps({"created": datetime.now().isoformat(), "moves": moves},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return moves


def undo(manifest_path: Path) -> int:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    n = 0
    for mv in reversed(data.get("moves", [])):
        src, dst = Path(mv["to"]), Path(mv["from"])
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(unique_target(dst)))
            n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description="按规则把散乱文件自动归档，可预览可撤销")
    ap.add_argument("target", nargs="?", help="要整理的目录")
    ap.add_argument("--apply", action="store_true", help="真正移动文件（默认只预览）")
    ap.add_argument("--by", choices=["type", "ext", "date"], default="type", help="归档维度")
    ap.add_argument("--to", default="", help="归档根目录（默认在目标目录下建「已归档」）")
    ap.add_argument("--undo", default="", help="按 manifest 撤销一次整理")
    args = ap.parse_args()

    if args.undo:
        n = undo(Path(args.undo))
        print(f"已撤销 {n} 个文件的移动")
        return 0

    if not args.target:
        ap.error("需要指定要整理的目录（或用 --undo）")
    root = Path(args.target).expanduser()
    if not root.is_dir():
        print(f"目录不存在：{root}", file=sys.stderr)
        return 1
    dest_root = Path(args.to).expanduser() if args.to else root / "已归档"

    plan = build_plan(root, args.by, dest_root)
    if not plan:
        print("没有可归档的文件。")
        return 0

    for item in plan:
        rel = Path(item["dir"]).name if args.by == "ext" else "/".join(Path(item["dir"]).parts[-2:])
        print(f"{item['name']}  ->  {rel}/")

    if not args.apply:
        print(f"\n[预览] 共 {len(plan)} 个文件待归档。确认无误后加 --apply 执行。")
        return 0

    manifest = dest_root / "_organize-manifest.json"
    moves = apply_plan(plan, dest_root, manifest)
    print(f"\n✔ 已归档 {len(moves)} 个文件到 {dest_root}")
    print(f"  撤销命令：python3 organize.py --undo \"{manifest}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
