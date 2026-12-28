# file-organizer · 一键归档散乱文件

![License](https://img.shields.io/badge/license-MIT-blue.svg) ![Python](https://img.shields.io/badge/python-3.8%2B-3776ab.svg) [![CI](https://github.com/suantea/file-organizer/actions/workflows/test.yml/badge.svg)](https://github.com/suantea/file-organizer/actions/workflows/test.yml) ![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

![demo](assets/demo.png)

> 把「桌面/下载/收件箱」里堆成山的文件，按规则自动归档到干净的子目录。
> **默认只预览、不动文件；确认无误加 `--apply` 才执行；一条命令就能撤销。**

纯 Python 标准库，离线可用，无需安装任何依赖。

## 为什么不用现成的重命名/整理软件

大多数整理工具的三个坑：

| 坑 | 后果 | 本工具的做法 |
|---|---|---|
| 一按就动文件，没预览 | 移完才发现分错了 | **默认 dry-run**，先看清每个文件去哪 |
| 目标重名直接覆盖 | 文件被悄悄覆盖，找不回 | 重名自动加 `_1`、`_2`，**绝不覆盖** |
| 移完没法还原 | 只能手工一个个拖回来 | 每次记 manifest，`--undo` 一键还原 |

## 快速开始

```bash
# 1. 先看它会怎么分（不动任何文件）
python3 organize.py ~/Downloads

# 2. 没问题，再执行
python3 organize.py ~/Downloads --apply

# 3. 分错了？一键撤销
python3 organize.py --undo ~/Downloads/已归档/_organize-manifest.json
```

## 归档维度

| 维度 | 命令 | 效果 |
|---|---|---|
| 按大类（默认） | `--by type` | 文档 / 表格 / 演示 / 图片 / 音视频 / 压缩包 / 代码 / 其它 |
| 按扩展名 | `--by ext` | 每个扩展名一个文件夹（pdf/、docx/ …） |
| 按大类 + 年月 | `--by date` | 大类下再按修改时间分 `2026-12/` |

## 参数

| 参数 | 说明 |
|---|---|
| `--apply` | 真正移动（不加则只预览） |
| `--by type\|ext\|date` | 归档维度，默认 `type` |
| `--to 目录` | 归档根目录，默认在目标目录下建 `已归档/` |
| `--undo manifest` | 按记录撤销一次整理 |

## 安全边界（重要）

- **不处理隐藏文件**（`.` 开头）和子目录，只整理当前目录下的文件。
- **不删除任何东西**，只移动。
- 跨盘移动由 `shutil.move` 处理，大文件会慢一些。
- 建议第一次先在一份**拷贝**上跑，确认规则符合预期再用于真实目录。

## 文件说明

| 文件 | 内容 |
|---|---|
| `organize.py` | 主程序（预览 / 归档 / 撤销） |
| `tests/test_organize.py` | 自动化测试：预览→归档→重名不覆盖→撤销还原 |
| `README.md` | 本说明 |

## 运行测试

```bash
python3 tests/test_organize.py
```

---

> 本工具由 AI 辅助整理，经实际使用验证。
> 免费使用（MIT License），欢迎反馈哪里不好用。

---

## 本地示例

仓库没有内置可直接运行的散乱文件，因为不想把你机器上的真实文件打进公开仓库。你可以照下面两步在本地造一个迷你沙盒：

```bash
# 1. 造一批“桌面/下载”式的散乱文件
mkdir demo-organizer && cd demo-organizer
touch 年度总结.pdf 会议记录.docx 现场照片.png 产品演示.mp4 合同.zip 数据.csv 备份.tar.gz

# 2. 预览、归档、撤销
python3 <path-to>/organize.py .
python3 <path-to>/organize.py . --apply
python3 <path-to>/organize.py --undo 已归档/_organize-manifest.json
```

跑完你会看到：`已归档/` 下按 文档 / 图片 / 音视频 / 压缩包 / 表格 / 代码 / 其它 分好，`_organize-manifest.json` 记录每一步，撤销即可还原。


## 更多作品

本仓库是 [suantea 作品集](https://suantea.github.io/portfolio/) 的一部分。

- [ai-doc-kit](https://github.com/suantea/ai-doc-kit) · 长文档三层拆解 + PDF 拆页
- [meeting-minutes-kit](https://github.com/suantea/meeting-minutes-kit) · 会议纪要三层提炼
- [writing-checklist](https://github.com/suantea/writing-checklist) · AI 写作自检清单 + 体检脚本
- [ai-tool-guide](https://github.com/suantea/ai-tool-guide) · AI 工具选型对照表
- [tietie-virus](https://github.com/suantea/tietie-virus) · 防艾科普桌游 + 平衡仿真

> 全部作品免费开源（MIT）。
