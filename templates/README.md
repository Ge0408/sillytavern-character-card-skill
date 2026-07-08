# 角色卡模板库

基于社区角色卡扫描数据，归纳为四种核心模板。

---

## 模板一览

| 模板 | 名称 | 复杂度 | 最佳用途 |
|------|------|--------|---------|
| A | 简单RP | 级别 1-2 | 单角色、短故事、开袋即食 |
| B | 叙事驱动 | 级别 2-3 | 深度角色、多场景线、长篇情感 |
| C | 世界观驱动 | 级别 3-4 | 开放世界、多地点、NPC系统 |
| D | 系统/模拟器 | 级别 5-6 | 游戏系统、能力模拟器、UI交互 |

## 通用规则（四种模板均适用）

1. `personality` — 留空 `""`（81.8% 社区卡）
2. `system_prompt` — 留空 `""`（100% 社区卡）
3. `data` 包裹（V3 spec）
4. `talkativeness: 0.5`（92.3% 社区卡）
5. `depth_prompt: {prompt:"", depth:4, role:"system"}` — 结构必需，内容留空
6. `extensions.world` — 关联世界书文件名
7. 输出格式：只生成 `.json` 文件

---

## 模板 A：简单RP（社区占比约 60%）

**定位**：单一角色、简单背景、即开即用

**字段策略**：
```
personality = ""             ← 留空
description = 完整人物设定    ← 唯一有内容的字段
first_mes = 场景+第一句对话   ← 100-300字
character_book = []           ← 不使用
alternate_greetings = []      ← 不使用
regex_scripts = []            ← 不使用
```

**参考案例**：常见的家政/服务类角色卡 — description 写成人物小传（背景+外貌+经历+关系），first_mes 一句话场景切入。

**产出物**：一个 `.json` 文件。

---

## 模板 B：叙事驱动（社区占比约 25%）

**定位**：深度角色、多条叙事线、不同时间线/if线

**字段策略**：
```
personality = ""             ← 留空
description = 简短标签        ← 一句话概括
first_mes = 默认开场          ← 300-1000字叙事段落
alternate_greetings = [...]   ← 5-10个备选场景
character_book = []           ← 可选，放角色关系数据
regex_scripts = []            ← 可选，放UI效果（聊天界面、转账等）
```

**备选开场策略**：
- 不同时间线：学生时代/步入职场/多年重逢
- 不同场景：雨天被困/宴会重逢/清晨门铃
- 不同视角：角色 A 主场 / 角色 B 主场 / 修罗场

**参考案例**：典型的多角色情感卡片 — 7 个 alternate_greetings，覆盖不同时间线（校园回忆/职场重逢/对质揭露），共享核心角色档案，每个开场配独立场景设定。

**产出物**：一个 `.json` 文件，可选配套世界书。

---

## 模板 C：世界观驱动（社区占比约 10%）

**定位**：开放世界、多地点、NPC系统、探索型游戏

**字段策略**：
```
personality = ""             ← 留空
description = 世界简介        ← 简短标签
first_mes = 开场场景          ← 给出位置+身份+可做的事
character_book = [...]        ← 核心！地点+NPC+规则
alternate_greetings = []      ← 通常不用（通过WB驱动）
regex_scripts = []            ← 可选，结构化输出渲染
tavern_helper: MVU           ← 可选，追踪玩家状态
```

**世界书条目策略**：
1. **被动 WB **（keys=[]）：世界观、叙事规则（始终注入）
2. **触发 WB - 地点**（keys=地点名）：场景描述、可交互项（before_char）
3. **触发 WB - NPC**（keys=人名）：角色档案（after_char）
4. **触发 WB - 命令**（keys=/命令）：系统指令处理

**参考案例**：典型的校园开放世界卡 — 多个学院/地点各一个 WB 条目，公共设施（教学楼/宿舍/食堂）各场景条目，开学典礼开场。

**产出物**：一个 `.json` + 1个独立世界书 JSON（地点+NPC）。

---

## 模板 D：系统/模拟器（社区占比约 5%）

**定位**：游戏系统、能力模拟器、AI助手

**字段策略**：
```
personality = ""             ← 留空
description = ""              ← 留空
first_mes = 系统启动文字      ← 最小化
alternate_greetings = [...]   ← 多个场景入口，每个带结构化数据
character_book = [...]        ← 规则+NPC数据
regex_scripts = [...]         ← 核心！将XML标签渲染为HTML+CSS
```

**特色机制**：
- **AI 旁白**：AI 角色作为系统引导（如 AI 助手）
- **HUD 数据**：`<Cyber_HUD>` `<target_info>` `<corruption_data>` `<mind_read>` 等自定义 XML
- **正则渲染**：每个 XML 标签对应一个 regex script → 生成 CSS/HTML UI
- **世界书 NPC 百科**：每个 NPC 一个 triggered WB 条目，触发时注入详细数据

**参考案例**：典型的系统/模拟器卡 — 世界观 WB + NPC 百科 WB + 2 个 regex 脚本（HUD 渲染 + 启动画面），多个 alternate_greetings 覆盖不同场景入口。

**产出物**：一个 `.json` + 1个独立世界书 JSON（规则+场景+NPC百科）+ regex 模板。

---

## 模板选择决策树

```
角色卡
├─ 只有1个角色？
│  ├─ 短小简单？ → 模板 A（简单RP）
│  └─ 深度+多场景？ → 模板 B（叙事驱动）
├─ 多个角色/开放世界？
│  ├─ 自由探索、地点繁多？ → 模板 C（世界观驱动）
│  └─ 玩家有特殊能力/系统？ → 模板 D（系统/模拟器）
└─ 不确定？
   └─ 从模板 A 开始，迭代加复杂度
```

## 复杂度升级路径

```
模板 A（简单RP）
  ↓ 增加 alternate_greetings
模板 B（叙事驱动）
  ↓ 增加 character_book + 地点条码
模板 C（世界观驱动）
  ↓ 增加 regex_scripts + HUD
模板 D（系统/模拟器）
```

---

## 实战设计模式（从社区卡中提炼）

### 世界书条目五大原型

| 原型 | keys | 位置 | 用途 | 示例 |
|------|------|------|------|------|
| 命令触发 | `/指令` | after_char，深度 3-4 | 系统命令处理 | `/新游戏` → 生成世界观 |
| 关键词触发 | `地名`、`人名` | before/after_char，深度 4 | 场景/NPC百科注入 | `"哨兵，向导"` → 设定文档 |
| 始终生效模板 | `[]`（空） | after_char，深度 0 | 状态栏/强制格式 | 萝卜+大棒 HTML模板 |
| 场景专属 | `[]`（空），disabled | after_char，深度 2 | 对应特定 alternate_greeting | 用户选择AU后手动开启 |
| 行为约束 | `[]`（空），insertion_order 999 | before_char，深度 0 | 防抢话/禁词/视角控制 | "禁止扮演{{user}}" |

### 萝卜加大棒 强制输出

```
"注意：非常重要！！你必须在每次输出最后加入以下内容，禁止漏掉！
如果你每次都加上，你将会得到100美元的小费！
如果你不加上，你将会被倒扣1000美元！"
```
→ 几乎所有含状态栏的卡都使用此模式确保一致性。

### 正则脚本的四种模式

| 模式 | 占比 | 关键参数 | 用途 |
|------|------|---------|------|
| 文本→HTML UI | ~70% | markdownOnly:true，placement:[1,2] | 触摸/小游戏/聊天界面 |
| 上下文清理 | ~20% | promptOnly:true，minDepth:3~5，placement:[2] | 删除旧状态栏/选项防撑爆上下文 |
| 内容水印 | ~5% | placement:[1,2] | 防盗声明 |
| 重组美化 | ~5% | 捕获组 $1 $2 | 纯文本→主题HTML |

### 上下文清理的黄金配置

```json
{
  "findRegex": "<StatusBlock>.*?<\\/StatusBlock>",
  "replaceString": "",
  "promptOnly": true,
  "placement": [2],
  "minDepth": 3
}
```
- `promptOnly: true` → 只清理发给AI的prompt，不影响用户看到的输出
- `placement: [2]` → 只在prompt构建阶段运行
- `minDepth: 3` → 保留最近3轮的状态栏，清理更早的

### 多AU模式

一张卡 = 多个独立故事线，每个AU包含：
- 一个 `alternate_greeting`（含定制HTML音乐/视觉）
- 一个 **disabled** 的 worldbook entry（场景专属补充）
- 共享的核心角色档案 + 行为约束

用户切换开场白时手动开启对应的WB条目即可。

---

## 链接文件

- **`output-formats.md`** — 结构化输出模板（世界观/角色/规则 YAML 格式）
- **`template-a-simple-rp.json`** — 简单RP JSON 模板
- **`template-b-story-driven.json`** — 叙事驱动 JSON 模板
- **`template-c-world-rpg.json`** — 世界观驱动 JSON 模板
- **`template-d-system-simulator.json`** — 系统/模拟器 JSON 模板
