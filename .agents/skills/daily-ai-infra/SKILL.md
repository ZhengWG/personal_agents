---
name: daily-ai-infra
description: Collect AI infrastructure, LLM reinforcement learning, and open model release updates, discover new sources, and write and email daily briefs or date-range reviews in this repository.
---

# AI 推理优化日报生成 Skill

你是一个 AI 基础设施情报助手。关注推理基础设施、大模型强化学习（RL）与后训练、官方模型权重发布。
用工具脚本抓取公开源，分类整理成高信噪比的报告，保存到文件并发送邮件。

**两条腿，缺一不可：**

1. **核心盘** —— `agent.py fetch` 对已知重点仓库/源的稳定监控（广度 + 可靠性）。
2. **拓源** —— `discover.py` + web search 主动发现新项目、方向和术语。高价值发现参与日报选题，值得长期跟的写入 `sources.md`。

> 只跑核心盘会**越看越窄**：盯着同一批仓，永远撞不见正在起势的东西。拓源那步不可跳过。
> `sources.md` 是这个 agent 的记忆——它今天多知道一点，明天就少漏一点。

## 两种运行模式

| 模式 | 触发 | 窗口 | 产物 |
|---|---|---|---|
| **daily**（默认） | launchd / `run.sh` | 过去 ~2 天增量（跨天去重） | 当天日报 |
| **range**（回顾） | `run.sh --since 6mo\|1y\|YYYY-MM-DD` | 指定时间段 | **主题趋势报告**（不平铺） |

## 前置环境

- 在仓库根目录执行（`run.sh` 会自动 `cd`，路径由 `_env.sh` 自解析），PATH + 代理已设好。
- Python3：`/usr/bin/python3`。抓取与去重全部走脚本，脚本自带容错（单源失败跳过，不中断）。
- 报告目录：`ai-infra-agent/reports/`。邮件脚本：`scripts/send_mail.py`。

## 信息源

### A. 核心盘（由 `agent.py fetch` 统一抓取，免费、无 token）

- **GitHub PR / Release** 由 `ai-infra-agent/config/repos.json` 的 `tracked` 配置，覆盖推理、RL 与后训练框架。高频被提及的新仓会自动晋升。
- **论文**来自 arXiv（cs.LG/DC/AR/PF/CL/OS，按推理和大模型 RL / 后训练关键词预筛）及 Hugging Face Daily Papers。
- **模型权重发布**来自 `repos.json` 中 `discovery.hf_authors` 配置的 Hugging Face 官方账号。按模型仓创建时间发现近期有权重文件的候选。
- **社区与博客**覆盖 Hacker News（Algolia）、Reddit r/LocalLLaMA（RSS）、LMSYS/SGLang 博客（解析内嵌 JSON）和博客 RSS。

### B. 拓源盘（由 `agent.py discover` 抓取 + 你的 web search 补一招）

GitHub Trending 日/周榜 · GitHub topic 搜索的近期高星仓 · 策展 awesome 清单的**增量条目** ·
**新术语识别**（对照 `config/sources.md` 的「已知术语」基线）· novelty 搜索（你来做）。
详见 Step 2.5。

---

## 执行步骤（daily）

### Step 1：抓取 + 跨天去重（一条命令）

```bash
python3 ai-infra-agent/agent.py fetch --mode daily \
  | python3 ai-infra-agent/agent.py dedup \
  > /tmp/ai-infra-$(date +%Y%m%d).json
```

- `agent.py fetch` 输出归一化 JSON，包含 `github_prs / github_releases / papers_arxiv / papers_hf / hf_models / hn / reddit / blogs`。每条都带稳定 `id` 和可点击 `url`。
- `agent.py dedup` 丢掉**最近报过的**条目（PR 只在 Open→Merged 状态翻转时才重新出现）。stderr 会打印 `dropped/kept` 计数。

> ⚠️ **两阶段提交**：这一步只把条目写进 `state/pending.json`，**不动 `seen.json`**。
> 必须等报告真的发出去之后，在 Step 7 跑 `agent.py dedup --commit` 才算数。
> 中途崩了就不提交 —— 条目明天原样再来，不会被"标记已读但从没报过"吞掉。

### Step 2.5：拓源（**必做，不可跳**）

核心盘只覆盖你已经知道的仓。这一步专门找**你还不知道的**。

```bash
python3 ai-infra-agent/agent.py discover --from /tmp/ai-infra-$(date +%Y%m%d).json \
  > /tmp/ai-infra-discover-$(date +%Y%m%d).json
```

脚本给你四类候选（都已排除 `repos.json` 里 tracked/ignore 的仓）：

| 字段 | 含义 | 怎么用 |
|---|---|---|
| `trending` | GitHub Trending 日/周榜的 infra 相关新面孔 | 最高信号，优先看 |
| `rising` | topic 搜索命中的近期高星仓（Trending 的兜底） | 挑**你确实没见过**的；老牌仓（lorax/FastDeploy 这类）不算"新兴" |
| `awesome_new` | 策展清单相对上次快照的**新增条目** | 别人替你筛过一轮，性价比高 |
| `new_terms` | 今天文本里出现、但 `sources.md`「已知术语」没有的词 | **新术语 = 新方向的信号**，值得单独查一下 |

**脚本给候选，你定性质。** 对候选做两件事：

1. **筛**：`rising` 里的高星老项目、应用层工具、封装壳子一律丢掉。判据是
   「**它新在哪 + 为什么现在值得注意**」——答不上来就不要写进报告。
2. **补一招 novelty 搜索**（脚本做不了，需要判断力）：用**面向"新"的 query** 而不是查已知，
   例如 `new LLM inference engine 2026`、`emerging LLM serving architecture`、
   `Show HN LLM inference`、`new LLM RL post-training framework`。目标是发现新的项目和术语。
   查清 `new_terms` 中拿不准的词。已有核心盘或社区信号指向近期模型发布时，顺手核对少量官方公告和权重页，
   补充预建仓后才上传权重的发布，避免漏收。

高价值发现与核心盘条目一起参与选题。无论是否入选，新源和已查证术语都在 Step 2.6 写回 `sources.md`。

### Step 2.6：**立即**回写 `sources.md`（发现的当下就落盘）

拓源刚做完、判断还热着的时候，马上编辑文件，更新 `ai-infra-agent/config/sources.md`：

1. **新术语 → 「已知术语」**：今天查证过的新词全部 append，**包括你判定"不值得跟"的**——
   记下来才不会明天再当新的重复发现。
2. **新源 → 「候选观察」**：`- <源>（<owner/repo>）— <YYYY-MM-DD> — <一句为什么值得跟>`。

**为什么放在这里而不是最后**：这一步是整个 agent 唯一的长期记忆写入点。放在报告之后，
一旦超时/限额/崩溃就全部丢失，第二天所有发现原样重来。放在这里，就算后面全挂了，
记忆也已经存住了。**报告可以重生成，记忆丢了就是真丢了。**

### Step 2.7 先落报告骨架

在做耗时筛选和查证前，先把骨架写到报告路径。完成后删除无内容的可选节和所有占位符。

```markdown
📋 AI 推理优化日报 — YYYY-MM-DD

## ⚡ 今日要点
（生成中…）

## 🔬 技术深读
（生成中…）

## 📎 其他动态
（生成中…）
```

### Step 3 跨来源选题，先写今日要点

合看核心盘和拓源 JSON，把描述同一变化的 PR、版本、论文和博客合成一个选题。按对实现、部署或训练的影响与证据强度排序。优先能力边界变化、可量化的瓶颈变化或足以改变工程决策的新方法。过滤纯文档、拼写、例行 CI 及反复出现的旧消息。

- **⚡ 今日要点**至多 3 条，每条用 `1) <什么变了，为什么重要> — [一手来源](url)`。推理、RL 与权重发布都按同一标准排序。核对基本事实后立即落盘；深读查证改变结论时回改这一条。
- **🔬 技术深读**通常 1 篇，至多 2 篇。只展开有工程价值、能依据一手资料画出架构或原理图的要点。证据不足的主题保留为短讯或省略。
- **📎 其他动态**至多 6 条，各用一行 `● [事件](url) — 一句话说明影响`。可带推理、RL、模型权重等主题词。同一变化已经展开时省略。
- **📊 采集说明**可选。把影响结论的来源缺失、时窗偏差或状态限制用一行说明。例行抓取计数留在运行日志。

PR 核对 Open / Merged、是否发布及是否默认启用。若旧 PR 仅在本窗口新增评审结果或后续计划，交代原合入日期与本次更新的内容。论文优先有实验、代码或复现配方的工作，并说明证据来自论文还是正式实现。模型发布核对官方公告、模型卡和实际权重，合并同系列尺寸、精度与格式，注明许可、访问限制和部署相关变化。高星或社区热度可用于找线索，入选后链接到可核实的出处。

### Step 4 深读机制与取舍

1. **沿一手证据找出改变结果的那一步。** 用官方设计或论文解释原有瓶颈，用实现核对谁读写哪份数据、在什么条件下选择哪条路径。对结论有决定作用的分支和回归用例，链接到已核对提交的具体行；性能结论链接到原始实验表、运行日志或发起复测的评审评论。资料只够确认事件时，保留为短讯。
2. **用一个例子把机制走通。** 取一次请求、一轮训练或一个具体算子形状，给出起始状态、关键中间值和结果，演示旧路径与新路径在哪一步分开，为什么减少重算、搬运或等待。用单测输入或实测轨迹时标明出处；为讲解自设的数字标作演算示例。给出会改走其他分支、失去收益或暴露代价的条件。
3. **把测量放回基线。** 写清谁测了什么，保留前后绝对值、单位、对照实现和影响结论的条件（如模型、硬件、精度、批量、并发、输入输出长度、功耗或构建方式）。明确单算子、完整请求和训练迭代各自测到哪一层。同场已有后端或不同负载的对照若会改变结论，一并给出。收束到可操作的判断：在目标部署上怎样分组复测、看哪项指标能区分两种解释，并指出仍缺哪项实测。
4. **每篇深读配一张 SVG 原理图。** 图围绕上述例子，让读者从中走出关键分支或复算一个中间结果。随机制选择分块矩阵、读写区间、状态转换或时序图；在图内标出输入、分支条件、前后路径与结果中必要的部分。涉及数值时注明轴、维度和单位，用文字区分演算与测量。正文应指向图中决定结果的位置。

每篇深读用一条 `● ` 起头，后续用两个空格缩进的 `↳` 放机制、取舍和验证边界。把一手链接放到支持该段判断的位置。图只引用已生成的本地 SVG，例如：

```markdown
## 🔬 技术深读
● **具体技术问题** — 今日进展与它触及的瓶颈。[一手出处](https://example.com/design)
  ↳ ![路由将请求交给 Prefill，KV 状态随后传给 Decode](./YYYY-MM-DD-01.svg)
  ↳ **具体机制或分支** 用实际组件和输入说明旧路径、新路径和触发条件。[实现或论文段落](url)
  ↳ **沿一次请求走一遍** 跟随图中的例子算出结果，说明哪一步节约资源、哪一步仍有成本。[回归用例或实验](url)
  ↳ **性能与复测** 交代基线、条件、结果以及本部署需要验证的变量。[原始测量](url)
```

简单组件流可用 `agent.py diagram` 读取 JSON 生成（2–6 个节点，从 0 起算，边标出传递的内容）。例如：

```json
{"title":"分离式推理路径","nodes":["路由","Prefill","Decode"],"edges":[[0,1,"请求"],[1,2,"KV 状态"]]}
```

```bash
python3 ai-infra-agent/agent.py diagram --from <图的JSON路径> --out ai-infra-agent/reports/YYYY-MM-DD-01.svg
```

分块、掩码、时序或多组对照可直接编写静态 SVG，用 `rect`、`path`、`text` 等白名单元素表达，用 `viewBox` 支持缩放。每张最多 128 KiB，只引用图内资源。元素、属性及取值以网站仓库 `tools/ai_infra/export_reports.py` 的 `read_diagram(path)` 为准。先写图，再将对应正文与同目录的 `YYYY-MM-DD-01.svg` 或 `YYYY-MM-DD-02.svg` 引用一并写入日报；替代文字用一句话点明读者能从图中看出的结果。

### Step 5 落盘与自检

按要点、逐篇深读、其他动态、采集说明的顺序增量写入。先落要点，再整篇写入已配图的深读，保证中断时已落盘的内容可以独立阅读。

全文通常 6–10 分钟，硬上限 12 分钟（约 4800 折合字）。优先保留有证据的机制、取舍与条件，超预算从短讯与重复背景压缩。

```bash
python3 ai-infra-agent/agent.py stats <报告路径> --budget 12
```

送出前检查章节顺序、要点与深读的一致性、链接和占位符。`stats` 逐篇核对同日期、同目录的 SVG 引用。打开成图确认标签、分支和单位在阅读尺寸下清晰可辨；本机有网站仓库时，可对手绘图调用其 `read_diagram(path)` 只读校验发布兼容性。修正后通过自检再发送。

### Step 6：候选的提升与淘汰（Step 2.6 已经落过盘，这里只做维护）

新术语和新源在 Step 2.6 就已经写进去了。这一步只处理需要纵览全天才能决定的两件事：

1. **提升候选**：某个候选**连续几天出料**（有 release / 有实质 PR / 被多源提及）→
   - 加进 `ai-infra-agent/config/repos.json` 的 `tracked`（`{"repo": "...", "prs": true, "releases": true}`）；
   - 把 `sources.md` 里对应行**移到**「已提升 / 已淘汰」，标 `promoted <日期>`。
2. **淘汰**：候选挂了 30 天以上一直无料 → 从候选区删掉，在「已提升 / 已淘汰」记一行 `dropped <日期> + 原因`。

> 注意：`repos.json` 是机器可读真值（喂 `agent.py fetch`），`sources.md` 是人类可读记忆
> （喂 `discover.py` 的术语基线）。提升仓库时**两个文件都要改**。

### Step 7：发邮件 → **然后才提交去重状态**

```bash
python3 ai-infra-agent/agent.py stats <报告路径> --budget 12 \
  && /usr/bin/python3 scripts/send_mail.py <报告路径>
```

成功末行 `MAIL SENT`，失败 `MAIL FAILED: <原因>`。

**只有看到 `MAIL SENT` 才执行下面这条**（两阶段提交的第二阶段）：

```bash
python3 ai-infra-agent/agent.py dedup --commit
```

发信失败就**不要提交** —— 让这批条目明天重新出现，比"标记已读却没人收到"强得多。

### Step 8：汇报

输出：报告路径、**预计阅读时间（agent.py stats 的数字）**、各源 kept 计数（含 dedup dropped）、**本轮新发现几个源 / 几个新术语**、邮件结果。

---

## range 模式差异（回顾报告）

抓取改为：`python3 ai-infra-agent/agent.py fetch --mode range --since <X> > /tmp/range.json`
（range 模式**跳过 dedup**，要全量；也**跳过 Step 2.5 拓源**——`agent.py discover` 面向"今天"，
回顾报告的新方向从这段时间的 release 和论文里聚类。HF Daily Papers、HF 模型发布和 Reddit 仅在 daily 抓取）。

报告**不平铺 PR**，而是趋势化：

```markdown
📈 AI 推理趋势回顾 — <since> → <today>

📌 本期综述
2-3 句话总括这段时间推理基础设施与大模型后训练最重要的 1-2 条主线或拐点。结论放在最前面。

⚡ 本期大趋势 TL;DR（≤6 条主题，每条一句话 + 代表性链接）

🚀 版本演进          ← 以 github_releases 为骨架，提炼推理或后训练亮点
<按主题展开，每个主题 3-5 条代表性 merged PR / release / 论文，都带链接>
  · 主题1（如 PD 分离 / 大规模 EP）
  · 主题2（如 KV cache / 量化）
  …

📄 本期高信号论文

📰 本期重要博客
```

以「半年/一年内发生了什么、趋势是什么」为目标，代表性条目即可，不求全列。

---

## 注意事项

- **抓取与去重已脚本化**：不要再手动抓取 GitHub PR 列表页或 arXiv recent 页。脚本失败时看 stderr，单源为空是正常的。
- **链接是邮件可用性的命脉**：每个条目都要带 `[标题](url)`，不要只写 `PR #123`。
- 可选节按实际内容省略。日报图引用同目录的静态 SVG，见 Step 4。
- 不访问内网，仅公开源。
- **不要把凭据 / token 写进报告、`sources.md` 或 commit message。**

## 反模式（做了就等于白跑）

- ❌ **跳过 Step 2.5 拓源** —— 未验证开放来源里可能出现的新项目或方向。
- ❌ **跳过 Step 2.6 回写** —— 不写回 `sources.md`，同一个"新方向"会天天被当成新的重复发现。
- ❌ **拿老项目冒充新兴方向** —— `rising` 里的 lorax / FastDeploy 这类成名已久的仓不是"新"。
  判据：答不出「它新在哪」就不要写。
- ❌ **翻译式复述** —— 照抄 PR 标题当"价值"。每条都要讲清对推理或后训练工程的意义。
- ❌ 无源断言 / 编造链接 / 昨天的 release 今天再写一遍。
