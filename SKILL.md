---
name: sillytavern-character-card
description: "生成符合 SillyTavern V2/V3 规范的角色卡，使用社区真实架构：世界书驱动、正则渲染、状态追踪、可选酒馆助手交互。"
category: creative
---

# SillyTavern 角色卡生成器

使用**社区真实架构**生成角色卡——世界书驱动、正则渲染、酒馆助手加持。  
支持 V2（主流）和 V3（进阶）规范。

> **⚠️ 此 skill 已替换旧版本（2026-07-07）。**  
> 旧版使用朴素的 prompt-engineering 方式（`personality` + `system_prompt`）。真正的优质卡使用**世界书驱动架构**——此版本反映社区实际做法。

---

## 快速开始

**两种建卡场景，两种路径：**

### 场景 A：从零建卡（模糊需求）

```
用户: "帮我做一张傲娇猫耳少年的角色卡"

你:
1. 需求解析（思维链）
   ├─ 核心主题: 傲娇+猫耳+少年
   ├─ 复杂度判断: 单角色简单RP → 模板A或B → 级别1
   └─ 补充推断: 现代校园设定、猫耳是兽人特征、傲娇外冷内热...

2. 选模板: 读 templates/README.md → 选模板A(简单RP)
3. 填内容: 参考 output-formats.md 模板F(角色YAML)或模板G(简单版)
4. 写文件: 生成 card.json
5. 验证: python3 -c "import json; json.load(open('card.json'))"
```

### 场景 B：参考卡改造（有参照物）

```
用户: "参考 card.png 这张卡改成校园题材"

你:
1. 提取参考卡: python3 scripts/extract_card.py reference.png --dump
2. 分析结构:
   ├─ 级别: 系统卡(级别5) → description空、personality空
   ├─ WB条目: 2条被动(世界观+规则) + 8条触发(NPC)
   ├─ 正则: 2个(启动画面 + HUD渲染)
   └─ 开场方式: 8个 alternate_greetings
3. 确认改造范围: 保留级别/架构，替换世界观和NPC，改写开场
4. 选模板: 对照模板D(系统/模拟器)的骨架
5. 生成: 从模板D骨架出发，用参考卡的结构填内容
6. 验证
```

> 路径选择：模糊需求走 A，有参考卡/PNG 走 B。

---

## 架构总览

### 朴素卡（旧/过时做法）
```
personality = "长篇性格描述"
system_prompt = "行为规则"
mes_example = "展示说话风格"
```
→ 脆弱。上下文窗口变化会破坏卡片。依赖模型本身。

### 复杂卡（社区真实做法）
```
personality = ""                    ← 故意留空
system_prompt = ""                  ← 故意留空
depth_prompt = {role:system, depth:4, prompt:""}  ← 占位
```

全部内容分布在三层结构：

| 层 | 位置 | 作用 |
|-------|-------|-------------|
| 被动 WB 条目 | `character_book.entries`，`keys[]` 为空 | 始终激活。世界规则、输出格式、行为约束 |
| 触发 WB 条目 | `character_book.entries`，含关键字 `keys[]` | 关键字匹配时激活。NPC 数据、地点信息、世界观 |
| 正则脚本 | `extensions.regex_scripts[]` | 将 AI 的结构化 XML 输出 → 渲染为 HTML+CSS |
| 酒馆助手 | `extensions.tavern_helper.scripts[]` | （可选，<1% 的卡使用）JS 运行时，用于状态追踪、交互 UI |

---

## 规范参考

### V2 规范（主流，社区约 30%）

```json
{
  "spec": "chara_card_v2",
  "spec_version": "2.0",
  "data": {
    "name": "",
    "description": "",
    "personality": "",
    "scenario": "",
    "first_mes": "",
    "mes_example": "",
    "creator_notes": "",
    "system_prompt": "",
    "post_history_instructions": "",
    "alternate_greetings": [],
    "character_book": { "entries": [] },
    "tags": [],
    "creator": "",
    "character_version": "",
    "extensions": {}
  }
}
```

### V3 规范（进阶，社区约 70%）

与 V2 数据结构相同，额外增加：
- `"spec": "chara_card_v3"`
- 根层级 `group_only_greetings` 字段
- 根层级元数据：`avatar`、`create_date`

V3 仅兼容 SillyTavern 1.12.14+。保证最大兼容性用 V2。

---

## 字段编写指南（社区惯例）

### `personality` — 通常留空（82.6% 社区实践）

社区实践（82.6% 留空）：**角色卡本体中 personality 字段通常留空**。  
性格定义分散在 description 和世界书中。

**推荐做法**：留空 `""`。

当需要填写时（仅简单卡），选择一种格式：
- **纯文本段落**：简短的性格描述，50-200 字
- **分段格式**：用换行分隔不同性格维度

避免在此处写太长的内容——复杂性格放世界书。

### `system_prompt` — 留空

社区实践（100% 留空）：**全部留空**。  
所有系统级指令通过世界书的被动 WB 条目（`before_char` / `after_char`）注入。

### `description` — 写一段简短标签

角色卡中最重要的文本字段。建议 80 字以内，显示在头像下方。

**示例**：`"被遗忘的边境战士。左手刀，右手咒，一个人走了七年。"`

### `first_mes` — 同样重要

关键的初次印象。建议以 `*动作*` 开头再接对话。100-300 字。

### `mes_example` — 展示语气

`<START>` 分隔样例，使用 `{{char}}`/`{{user}}` 占位符，2-3 个示例。

### `character_book` — 核心字段

### `extensions` — 配置层

```json
{
  "extensions": {
    "depth_prompt": { "depth": 4, "role": "system", "prompt": "" },
    "talkativeness": 0.5,
    "world": "--card-name",
    "regex_scripts": [],
    "tavern_helper": {},
    "fav": false
  }
}
```

---

## 世界书架构（核心）

### 条目结构

```json
{
  "id": 12345,
  "keys": ["关键词1", "关键词2"],
  "content": "条目内容...",
  "enabled": true,
  "position": "before_char",
  "priority": 0,
  "constant": false,
  "selective": false,
  "insertion_order": 100,
  "use_regex": false
}
```

### 位置类型

| 位置 | 效果 | 内容 |
|----------|--------|---------|
| `before_char` | 注入到角色描述之前 | 世界规则、格式约束、行为规则 |
| `after_char` | 注入到角色描述之后 | 状态栏模板、输出格式、长期指令 |

### 条目类型

#### 类型 A：被动（keys=[]）— 始终生效

这是**真正的 system prompt**。空 keys = 始终注入。

内容使用结构化格式：YAML 风格、自定义 XML 或 JSON。

**世界规则（before_char）**：
```yaml
# 世界观
世界名称: '某个城市'
核心设定: '严谨的物理法则构成的现代社会'
# 叙事规则
- 禁止扮演{{user}}
- 保持当前场景的细节描写
```

**输出格式（after_char）**：
```xml
[每次正文内容结束后，必须添加以下格式]
<time>
时间:下午14:30
地点:咖啡店-靠窗座位
</time>
<myzt>
HP: {current}/{max} | MP: {current}/{max}
状态: {status}
</myzt>
```

#### 类型 B：触发型（keys=[...]）— 关键字激活

```json
{
  "keys": ["克劳德"],
  "content": "{\"name\":\"克劳德\",\"gender\":\"男\",\"age\":21,\"height\":175}",
  "priority": 10
}
```

可存储：角色档案（JSON）、地点数据、物品、阵营、剧情分支。

---

## 正则脚本架构

### 工作原理

```
AI 输出原始文本 → 包含 <zdh>『克劳德』HP:280/350</zdh>
                    ↓
正则匹配: <zdh>\\s*『(.*?)』\\s*HP:\\s*(.*?)/(.*?)\\s*</zdh>
                    ↓
替换为: <div style="...CSS...">克劳德 | HP ████████░░</div>
```

### 脚本结构

```json
{
  "id": "uuid",
  "scriptName": "战斗-友方",
  "findRegex": "<zdh>\\s*『(.*?)』\\s*HP:\\s*(.*?)/(.*?)\\s*</zdh>",
  "replaceString": "<div style=\"...CSS...\">$1 | HP: $2/$3</div>",
  "placement": [2],
  "disabled": false,
  "markdownOnly": true,
  "substituteRegex": 0
}
```

`placement: [2]` = 在显示时运行；`markdownOnly: true` = 仅在 markdown 模式下。

### 常见分类

| 分类 | 数量 | 用途 |
|----------|-------|---------|
| HTML 渲染 | ~29 | 将 XML 标签转换为样式化 HTML（战斗状态、位置、聊天 UI） |
| 内容替换 | ~13 | 将结构化数据转换为可读文本 |
| 标签/格式 | ~4 | 删除或重新格式化特定标签 |
| CSS 转换 | ~3 | 美化时间戳、图片、链接 |

---

## 酒馆助手（可选、进阶）

### MVU（MagVarUpdate）— 变量管理

安装：
```javascript
import 'https://testingcf.jsdelivr.net/gh/MagicalAstrogy/MagVarUpdate/artifact/bundle.js';
```

Schema 定义：
```javascript
import { registerMvuSchema } from 'https://testingcf.jsdelivr.net/gh/StageDog/tavern_resource/dist/util/mvu_zod.js';
const schema = z.object({
  好感度: z.coerce.number().transform(v => _.clamp(v, 0, 100)).prefault(0),
});
registerMvuSchema("变量名", schema);
```

输出格式（放在被动 WB 中）：
```yaml
变量输出格式:
  规则: 必须在每次回复末尾输出
  格式: |-
    <UpdateVariable>
    ...
    </UpdateVariable>
```

### 大百科脚本

浮动 UI 窗口（92-144KB JS），由路西法酱开发。提供聊天内的百科全书界面。

---

## 卡片复杂度分级

| 级别 | 名称 | 平均 WB 数 | 正则数 | TH | 示例 |
|------|------|--------|-------|-----|---------|
| 1 | 简单 RP | 0-3 | 0 | 无 | 单角色卡 |
| 2 | 角色+ | 4-10 | 0-3 | 无 | 带基础世界书的卡片 |
| 3 | 系统轻量 | 11-20 | 3-10 | 无 | 状态栏、简单追踪 |
| 4 | 系统完整 | 20-50 | 10-29 | 无 | 战斗、地点、NPC |
| 5 | 模拟器 | 50-86 | 29-49 | 可选 | 完整 UI（网络/手机模拟器） |
| 6 | 元系统 | 30-60 | 2-10 | 是 | 抽卡系统、动态变量追踪 |

---

## 建卡工作流

> **简单卡（级别 1-2）**：只需第 1、2、6、7 步。直接写 description 和 first_mes，不需要 WB 和正则。
> **复杂卡（级别 3-6）**：执行全部 7 步。

### 第一步：确定级别和格式

简单角色（级别 1-2）→ 可继续使用 personality + system_prompt 方式。  
复杂卡（级别 3-6）→ 必须使用世界书驱动架构。

### 第二步：先定义输出格式

决定 AI 在每条消息后必须输出什么：

**最小**：`<time>时间:14:30 地点:咖啡店</time>`  
**中等**：`<myzt>HP:35/35 | MP:8/8 | 位置:边境镇</myzt>`  
**完整**：`<zdh>HP info</zdh><time>info</time><myzt>info</myzt>`

### 第三步：编写被动 WB 条目

创建 `keys: []` 的条目：
- `before_char`：世界规则、叙事约束、行为规则
- `after_char`：输出格式定义（XML 标签）

### 第四步：编写触发 WB 条目

为有名字的角色、地点、关键物品创建关键字触发条目。

### 第五步：编写正则脚本

每个 XML 标签对应一个正则脚本。匹配 → 替换为 HTML+CSS。

### 第六步：添加 extensions

```json
"extensions": {
  "depth_prompt": { "depth": 4, "role": "system", "prompt": "" },
  "talkativeness": 0.5,
  "regex_scripts": [...]
}
```

### 第七步：验证

```python
import json
d = json.load(open('card.json'))
# 级别 1-2：personality 可以为空
# 级别 3+：personality 可以留空，如果 WB 提供了角色定义
assert d['data']['spec'] in ('chara_card_v2', 'chara_card_v3')
# 验证 JSON 合法性
python3 -c "import json; json.load(open('card.json'))"
```

---

## 验证清单

- [ ] JSON 解析无报错
- [ ] `personality` 默认留空 `""`（简单卡可最小化填写）
- [ ] `system_prompt` 留空（所有系统指令通过被动 WB 条目注入）
- [ ] 输出格式已明确定义（在被动 WB 条目或 description 中）
- [ ] 若使用 WB，条目使用正确的 position（`before_char` / `after_char`）和 key 模式
- [ ] 输出 XML 标签在所有条目中保持一致
- [ ] 正则脚本覆盖 AI 将输出的每个 XML 标签
- [ ] 展示脚本使用 `placement: [2]`、`markdownOnly: true`
- [ ] 酒馆助手从可访问的 CDN 导入（jsdelivr）
- [ ] 对于简单卡：确保模型能处理此格式
- [ ] 输出格式：**仅 `.json` 文件**（除非明确要求，不生成 PNG 壳）

---

## 常见陷阱

- **personality 策略**：级别 1-2 卡建议填写结构化性格；级别 3+ 系统卡可留空，用被动 WB 覆盖
- **WB 内容模糊**：要明确具体。"每次战斗后在末尾添加<zdh>格式"而不是"描述一下战斗状态"
- **正则过于复杂**：拆分为多个更简单的模式
- **被动 WB 中有输出格式但没有匹配的正则**：XML 将以原始文本形式显示
- **MVU 在国内加载**：CDN 可能被墙；准备备选方案
- **不验证**：分享前一定要运行 `python3 -c "import json; json.load(open('card.json'))"`

---

## 进阶：动态世界书加载

根据游戏状态变量有条件地加载不同的 WB 条目——一张卡，多个阶段。

### 工作原理

使用 SillyTavern 内置的模板语法（`<%_ ... _%>`）放在世界书条目中：

```
<%_
if (typeof currentTime === 'undefined') var currentTime = getvar('stat_data.世界状态.当前时间', { defaults: '' });
_%>

<%_ if (currentTime === '放学后') { _%>
  <%- await getwi(null, '领域【放学后DLC】') %>
  <%- await getwi(null, '放学后【放学后DLC】') %>
<%_ } _%>
```

### 组件

| 组件 | 语法 | 用途 |
|-----------|--------|---------|
| 读取变量 | `getvar('path', {defaults: ''})` | 从 MVU 获取当前状态 |
| 动态加载 | `getwi(null, '条目名称')` | 按名称加载 WB 条目 |
| 条件判断 | `<%_ if (cond) { _%> ... <%_ } _%>` | |
| 显示变量 | `{{format_message_variable::stat_data}}` | 输出整个变量树 |

### 使用场景

- **时间驱动**：白天 vs 夜晚模式 → 不同的 NPC/规则
- **地点驱动**：校园 vs 家 vs 城市 → 不同的可选行动
- **进度驱动**：低等级 vs 高等级 → 不同的敌人池
- **DLC 系统**：仅在触发时加载扩展内容

### 配置要求

1. 状态变量的 MVU 追踪（时间、位置等）
2. 与 `getwi()` 匹配名称的对应 WB 条目
3. 动态加载脚本应作为**被动 WB 条目**（`keys=[]`，`position=before_char`），以便每次消息都运行

## 参考链接

- V2 规范: https://github.com/malfoyslastname/character-card-spec-v2
- V3 规范: https://github.com/kwaroran/character-card-spec-v3
- 在线编辑器 (CCEditor): https://github.com/lenML/CCEditor
- 艾萝工坊·提示词工程指南: https://www.erocraft.com/docs/prompt-guide
- 社区角色卡: https://chub.ai/
- MVU: https://github.com/MagicalAstrogy/MagVarUpdate
- 酒馆助手: https://github.com/N0VI028/JS-Slash-Runner
- 此 skill 基于 600+ 社区角色卡分析

---

## PNG 提取工具

Skill 附带 `scripts/extract_card.py`，可从 SillyTavern PNG 角色卡中提取 JSON 数据。

原理：SillyTavern 将角色 JSON **base64 编码后**嵌入 PNG 的 `tEXt` 块中，
关键字 `chara`（V2 兼容）或 `ccv3`（V3 规格）。

### 用法

```bash
# 单卡提取
python3 scripts/extract_card.py card.png
# → 输出 card.json

# 批量提取目录下所有 PNG
python3 scripts/extract_card.py /path/to/cards/

# 查看内容（不写文件）
python3 scripts/extract_card.py card.png --dump
```

> **取卡原则：只输出 JSON，不要 PNG 壳。**
> 除非用户明确要求 PNG 格式，否则建卡脚本只生成 `.json` 文件。
> Pillow/PNG chunk 注入是多余的——需要时用户会自己说。

详见 `references/png-extraction.md`。

---

## 实战洞察：社区真实风格统计

以下数据来自对社区 178 张真实角色卡（含 `chara_card_v2/v3` spec）和 936 份世界书文件的实际扫描：

### 角色卡模式

| 指标 | 数据 | 说明 |
|------|------|------|
| V3 / V2 比例 | 127 / 51 (71% V3) | V3 是主流 |
| personality 留空 | 147/178 (82.6%) | **绝大多数卡留空**——原 skill 主张正确 |
| personality 填写 | 31/178 (17.4%) | 填写时多为叙事分段或 YAML |
| description 填写 | 132/178 (74.2%) | 平均 ~2500 chars，中位 ~2500 |
| first_mes 填写 | 169/178 (94.9%) | 平均 ~1200 chars，中位 ~517 |
| 备选开场白 | 93/178 (52.2%) | 有备选的卡平均 4.7 个 |
| 对话样例 | 46/178 (25.8%) | 约四分之一提供 |
| 作者注 | 20/178 (11.2%) | 较少使用 |
| 历史指令 | 13/178 (7.3%) | 极少数使用 |
| 内嵌世界书/正则/TH | ~0% | **世界书永远是独立文件** |

### 世界书模式

| 指标 | 数据 | 说明 |
|------|------|------|
| 世界书文件数 | 936 | 远多于角色卡！ |
| 总条目数 | 37,122 | |
| 平均每文件 | 40 条 | |
| 中位每文件 | 12 条 | |
| 常见规模 | 10-20 条 (29%) | 其次是 1-5 (20%) 和 5-10 (19%) |

**角色卡 : 世界书 = 1 : 5.3**——平均每张卡有 5.3 个配套世界书。

### 建卡策略

原 skill 主张 `personality` 留空、世界书驱动——**社区实践证实这是对的**。

**推荐做法**：
- **普通角色卡**（级别 1-2）：personality 留空，复杂性格放 description
- **系统/模组卡**（级别 3+）：被动 WB 条目驱动，personality 永远空
- **世界书独立**：建卡时把规则写成独立 JSON，用 `extensions.world` 关联

---

## 建卡模板

Skill 附带四套可直接使用的 JSON 模板，详见 `templates/README.md`：

| 模板 | 文件 | 适用 |
|------|------|------|
| A - 简单RP | `template-a-simple-rp.json` | 单角色、开袋即食 |
| B - 叙事驱动 | `template-b-story-driven.json` | 多场景、深度感情 |
| C - 世界观驱动 | `template-c-world-rpg.json` | 开放世界、NPC系统 |
| D - 系统/模拟器 | `template-d-system-simulator.json` | 游戏系统、能力模拟 |

另有结构化输出模板（YAML 格式），适用于填写世界观、角色、规则内容，详见 `templates/output-formats.md`。

---

## 建卡质量保障（社区实战模式）

### 思维链先于创作

在生成角色卡内容之前，先进行分析：

```
分析步骤:
  1. 用户需求拆解 → 明确核心主题、关键要素、隐性需求
  2. 冲突检测 → 识别逻辑矛盾（需修正）vs 戏剧张力（可利用）
  3. 要素补全 → 对用户未明确的字段，基于上下文合理推断并填充
  4. 最终方案确认 → 确认核心设定、主线脉络、输出格式
```

**原则**：不确定的给出合理推断值，不输出"可能""大概""也许"等模糊语言。

**何时问用户 vs 直接推断**：

| 情况 | 做法 |
|------|------|
| 用户给了核心主题但缺细节（如"傲娇猫耳少年"） | 直接推断补全，先出方案再问确认 |
| 用户只给了角色名/一句话没给任何方向 | 先问：什么时代背景？什么性格？ |
| 用户说"参考这个改"但没说要改什么 | 先分析参考卡结构，再问：保留什么、改什么 |
| 用户给了完整设定文档 | 直接按模板生成 |

### 输出格式强制保障

在模板中嵌入边界标记，确保 LLM 不丢失格式：

```
${必须输出```}     → 标记代码块开始/结束
[start] / [end]   → 标记输出边界
<maintext>...</maintext>  → 角色对话包裹
<Status_block>...</Status_block> → 状态栏包裹
```

### 防崩规则

防止 LLM 输出偏离轨道的基本约束：

- **情绪控制**：仅匹配用户情绪级别，不输出极端情绪（暴怒/狂喜）
- **语言自然**：避免"有什么可以帮您"等机械话术，根据上下文自然变体
- **禁止系统化描述**：不允许"目标心率120""情绪评估为悲伤"等机器人化语言
- **格式优先**：保持输出格式正确是最高优先级任务
- **确定性输出**：所有字段给出确定值，不留下待填空白
