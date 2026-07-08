# SillyTavern 角色卡生成指南

一份面向 AI 辅助角色卡创作的系统性指南——基于对社区 600+ 真实卡片和 936 份世界书的深度分析。

## 这是什么

这是一套**角色卡生成知识库**，包含经过社区验证的角色卡模板、设计模式和最佳实践。它可以作为任何 AI 对话系统的技能/知识库文件，帮助 AI 生成符合 SillyTavern V2/V3 规范的角色卡。

## 功能

- **4 套 JSON 模板** — 覆盖全部复杂度级别（简单RP → 系统模拟器）
- **4 套 YAML 输出模板** — 用于结构化内容生成（世界观、角色详细/简单版、规则）
- **PNG 提取工具**（`scripts/extract_card.py`）— 从 SillyTavern PNG 卡片中提取 JSON
- **质量保障模式** — 思维链分析、格式强制、防崩规则
- **社区数据洞察** — 基于 178 张真实角色卡和 936 份世界书的扫描分析
- **5 种世界书条目原型** — 命令触发/关键词触发/常驻模板/场景专属/行为约束
- **4 种正则脚本模式** — UI 渲染/上下文清理/内容水印/捕获组重组

## 文件结构

```
├── SKILL.md                             # 技能主文档（角色卡生成完整指南）
├── scripts/
│   └── extract_card.py                  # PNG → JSON 提取工具
├── references/
│   └── png-extraction.md                # PNG 提取原理说明
└── templates/
    ├── README.md                        # 模板使用指南 + 设计模式详解
    ├── output-formats.md                # YAML 输出模板（E-H）
    ├── template-a-simple-rp.json        # 简单RP卡模板
    ├── template-b-story-driven.json     # 叙事驱动卡模板
    ├── template-c-world-rpg.json        # 世界观驱动卡模板
    └── template-d-system-simulator.json # 系统/模拟器卡模板
```

## 使用方式

`SKILL.md` 可作为 Hermes、Claude Code、OpenCode 等 AI Agent 的技能/知识文件直接加载。AI 加载后自动掌握：

- 社区主流的建卡策略（personality 留空、世界书驱动）
- 根据需求选择合适的复杂度级别和模板
- 使用思维链分析 → 选模板 → 填内容 → 验证的完整工作流
- 防崩和质量保障规则

例：
- **"帮我做一张傲娇猫耳少年的角色卡"** — 从零建卡
- **"参考这张卡改成校园题材"** — 参考现有卡片改造

### 直接使用模板

`templates/` 目录下的 JSON 文件可以直接作为角色卡骨架使用：

1. 选择合适的模板（A=简单角色 / B=多场景 / C=开放世界 / D=系统模拟器）
2. 将占位内容替换为你的角色设定
3. 用 `python3 -c "import json; json.load(open('card.json'))"` 验证

### 提取 PNG 中的角色卡

```bash
python3 scripts/extract_card.py card.png        # 单张提取
python3 scripts/extract_card.py ./cards/         # 批量提取
python3 scripts/extract_card.py card.png --dump  # 仅查看不写文件
```

## 支持的规范

- `chara_card_v2` — 最广泛兼容
- `chara_card_v3` — SillyTavern 1.12.14+（推荐，社区 71% 使用率）

## 数据来源

所有模板和策略均基于对真实社区角色卡的系统性分析：

| 数据来源 | 数量 |
|------|------|
| 真实角色卡分析 | 178 张（spec-verified） |
| 世界书文件分析 | 936 份（含 37,122 条条目） |
| 社区卡架构研究 | 600+ 张 |

## 许可证

MIT
