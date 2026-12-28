#!/usr/bin/env python3
"""file-organizer 自动化测试：预览 → 归档 → 重名不覆盖 → 撤销还原。"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TOOL = HERE / "organize.py"


def run(args):
    return subprocess.run([sys.executable, str(TOOL), *args],
                          capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for name in ["a.pdf", "b.docx", "c.png", "d.mp3", "e.zip", "f.py", "noext"]:
            (root / name).write_text("x", encoding="utf-8")
        # 制造一个已存在的同名目标（在归档目标目录内），验证不覆盖
        (root / "已归档" / "文档").mkdir(parents=True)
        (root / "已归档" / "文档" / "a.pdf").write_text("OLD", encoding="utf-8")

        # 1. 预览不应移动任何文件
        r = run([str(root)])
        assert r.returncode == 0, r.stderr
        assert (root / "a.pdf").exists(), "预览阶段不应移动文件"

        # 2. 执行归档
        r = run([str(root), "--apply"])
        assert r.returncode == 0, r.stderr
        assert not (root / "b.docx").exists(), "文件应已被移走"
        assert (root / "已归档" / "文档" / "b.docx").exists()
        assert (root / "已归档" / "图片" / "c.png").exists()
        # 重名不覆盖：原 a.pdf 保留，新来的变成 a_1.pdf
        assert (root / "已归档" / "文档" / "a.pdf").read_text() == "OLD", "不得覆盖已有文件"
        assert (root / "已归档" / "文档" / "a_1.pdf").exists(), "重名应加序号"

        # 3. 撤销
        manifest = root / "已归档" / "_organize-manifest.json"
        r = run(["--undo", str(manifest)])
        assert r.returncode == 0, r.stderr
        assert (root / "b.docx").exists(), "撤销后文件应回到原位"

    print("all tests passed")


if __name__ == "__main__":
    main()
