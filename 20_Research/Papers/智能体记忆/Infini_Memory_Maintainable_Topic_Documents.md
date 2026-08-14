---
date: "2026-07-09"
paper_id: "arXiv:2606.10677"
title: "Infini Memory: Maintainable Topic Documents for Long-Term LLM Agent Memory"
authors: "Suozhao Ji, Baodong Wu, Zehao Wang, Lei Xia, Qingping Li, Ruisong Wang, Wenbo Ding, Zhenhua Zhu, Boxun Li, Guohao Dai, Yu Wang (Infinigence AI / 清华大学 / 上海交通大学)"
domain: "智能体记忆"
tags: ["论文笔记","智能体记忆","持久记忆","事实修订","主题文档","缓冲巩固","AgenticRetrieval","BM25","记忆维护"]
quality_score: "8.3/10"
created: "2026-07-09"
updated: "2026-07-09"
status: analyzed
---

# Infini Memory: Maintainable Topic Documents for Long-Term LLM Agent Memory

## 核心信息

- **论文标题**：Infini Memory: Maintainable Topic Documents for Long-Term LLM Agent Memory
- **arXiv 编号**：arXiv:2606.10677v1 [cs.AI]（2026-06-09）
- **机构**：Infinigence AI（无问芯穹）、清华大学、上海交通大学
- **通讯作者**：Baodong Wu、Yu Wang
- **开源代码**：https://github.com/infinigence/Infini-Memory
- **基座模型**：gpt-5-mini（评测用 gpt-5 作为 LLM-as-Judge）
- **核心基准**：MemoryAgentBench，总分 **64.7%**（超越最强基线 +19.2 个百分点）
- **一句话概括**：把智能体持久记忆表示为「按主题组织的纯文本文档库」，通过缓冲写入 + 周期性巩固维护，并用智能体式多步检索读取，兼顾可维护性、事实修订能力与基础设施轻量化。

## 摘要翻译

**英文原文**：
> Long-term LLM agents need persistent memory that can track changing facts and provide relevant evidence across sessions. Existing memory systems often store observations as isolated records, summaries, or indexed fragments, which makes evidence aggregation, fact revision, and memory maintenance difficult. We propose Infini Memory, a maintainable text-based persistent memory architecture that treats agent memory as topic-structured documents. Each topic document serves as a semantic unit for collecting related evidence, preserving metadata, and revising facts over time. New observations are first staged in a buffer and periodically consolidated into coherent textual contexts. At inference time, an agentic retrieval procedure lets the LLM read memory through iterative tool calls rather than a single retrieval step. On MemoryAgentBench, Infini Memory achieves 64.7% overall score. Ablations show that topic-structured maintenance and iterative evidence inspection improve complementary aspects of long-term memory use.

**中文翻译**：
> 长期运行的 LLM 智能体需要能够追踪变化事实、并在跨会话中提供相关证据的持久记忆。现有记忆系统往往把观测存为孤立记录、摘要或索引片段，导致证据聚合、事实修订和记忆维护困难。我们提出 Infini Memory——一种可维护的、基于文本的持久记忆架构，将智能体记忆视为「按主题组织的结构化文档」。每个主题文档作为一个语义单元，用于收集相关证据、保留元数据并随时间修订事实。新观测首先暂存于缓冲区，再被周期性地巩固为连贯的文本上下文。在推理时，一套「智能体式检索」流程让 LLM 通过多轮迭代的工具调用来读取记忆，而非一次性检索。在 MemoryAgentBench 上，Infini Memory 取得 64.7% 的总分。消融实验表明，主题化的结构维护与迭代式证据审查在长期记忆使用的不同侧面上起到互补作用。

**核心要点**：
1. 记忆单元 = 主题文档（topic document），是收集相关证据、保留元数据、修订事实的语义容器。
2. 写入路径分层：高频写入先进 buffer（`CURRENT`），低频结构巩固再并入主题库，解耦「提取频率」与「维护频率」。
3. 读取路径 = 智能体式多步检索：LLM 自主调用 `grep / grep_doc / search / list_docs / read_lines` 等工具，迭代审查、扩展局部上下文后再作答。
4. 后端轻量：默认仅需纯文本存储 + 词法索引（BM25），无需向量库或图数据库。

## 研究背景与动机

LLM 智能体日益跨多个会话长时运行，但上下文窗口只决定单次前向能「看到」多少输入，并不能回答三个关键问题：**哪些信息应被保留、过期信息如何修订、相关证据如何组织以备将来使用**。作者用「持久记忆（persistent memory）」指代一个跨会话存续、可被智能体在推理时写入/更新/查询的外部可编辑记忆状态。

现有外部记忆设计（摘要式对话记忆、向量检索、分层记忆管理器 MemGPT、知识图谱记忆层等）虽有效，但存在四类反复出现的失效模式（见 Figure 1）：

1. **记忆碎片化（Memory Fragmentation）**：同一用户/任务/事件的证据分散在众多小记录里，检索只能拿回片段而缺乏局部上下文。
2. **记忆冲突（Memory Conflict）**：追加式存储让同一事实的新旧版本并存，无法协调，检索时可能同时命中矛盾条目。
3. **长历史压缩损失（Compression Loss）**：把长历史压缩成摘要，会削弱时序、来源与上下文线索。
4. **检索不足以支撑推理（Insufficient Retrieval）**：基于向量相似度、关键词或固定 top-k 的检索只返回孤立片段，不足以支撑「时序锚定」的多跳推理。

由此，作者主张把持久记忆当成一个**生命周期维护问题（lifecycle maintenance problem）**，要求记忆模块支持三类耦合操作：**写（write）** 持久信息、**维护（maintain）**（分组相关证据、协调新旧矛盾、保留时序与来源线索）、**读（read）**（返回带足够局部上下文的证据而非孤立片段）。

## 研究问题

- 如何用一种**可维护、可编辑、可移植**的记忆表示，同时缓解碎片化、冲突、压缩损失、检索不足四类问题？
- 如何在「提取频率高、维护成本高」之间取得平衡，避免每条新记忆都触发昂贵的重写/路由/冲突检查？
- 如何在**不依赖向量库/图数据库**的前提下，让检索能聚合足够证据支撑多跳与时序推理？
- 事实修订（尤其是选择性遗忘 / 知识更新）能否在写入时的巩固阶段被大部分解决？

## 方法概述

Infini Memory 围绕四个环节组织记忆流水线：**表示（representation）→ 写入（writing）→ 巩固（consolidation）→ 检索（retrieval）**。

### 1. 主题文档表示（Topic Document Representation）

「主题（topic）」被定义为一个**维护范围（maintenance scope）**，把将被后续操作（路由、拆分、合并）统一处理的条目归到一组；该范围由「记忆未来将如何被使用」来界定（例如某个稳定的用户偏好或某个进行中的项目构成一个主题）。这规避了两个极端：（1）纯孤立记录 → 证据被割裂、检索返回缺上下文的片段；（2）单一时序日志 → 后续操作需扫描/重写大量无关历史。

每个主题文档（Figure 2）包含：
- **元数据头（metadata header）**：`{id, summary, token_count, created_time, update_log, aux}`。
- **层级化正文（hierarchical body）**：用主题 / 子主题标题（`# Header`）组织无序列表条目；每个条目带可解析签名 `<seq=..., time=..., source=...>`。

**条目级元数据**：
- `seq`：单调递增的序号（每次写入调用 +1），提供排序线索。
- `time`：当交互内容含时间信息时记录。
- `source=AI`：当信息来自模型回复时打标。
- 可扩展领域字段：实体类型、命名空间、机器标识、IP、敏感级别等。

三个实用收益：① 摘要与正文可在维护时一起刷新，保持检索元数据与底层证据对齐；② 时序与来源线索随条目一起被搬移（重写/拆分/合并时不丢失）；③ 每个条目携带元数据使**后续修订显式化**——新证据更新旧内容时，`seq` 与 `time` 提供覆盖旧条目或应用显式删除规则的排序依据。

![[2606.10677_Memory_Document_Format_page1.png|600]]

### 2. 缓冲写入与巩固（Buffered Writing & Consolidation）

设计核心是应对「**记忆提取频率**」与「**记忆维护范围**」的错配：提取可在每次交互后发生，但巩固不该如此频繁。若每条新条目都立刻更新主题库，会反复触发主题路由、冲突检查与文档重写，且可能在矛盾稳定前引入不稳定编辑。

流水线（Figure 3）：

1. **提取 → 追加**：从用户对话提取结构化记忆片段，追加到短期缓冲文档 `CURRENT`。
2. **Flush 触发**：当缓冲达到 token 阈值或活跃超过时间窗口时刷新：
   $$\mathrm{flush}(C) = \big(|C| \ge \tau_{tok}\big) \;\vee\; \big(\Delta t(C) \ge \tau_{time}\big)$$
   其中 $C$ 为当前缓冲，$\tau_{tok}$ / $\tau_{time}$ 分别为 token 与时间阈值。
3. **重写（Rewrite）**：把 `CURRENT` 重写为中间草稿 `REWRITE_CURRENT`（非持久存储，仅为便于库更新的归一化视图）——分组局部相关条目、去除冗余陈述、保留有用元数据、标记对旧事实的可能更新（如把相邻多条合并为带序号区间的一句、把纠正标记为「取代」旧条目）。
4. **路由入库（Update / Split / Join）**：规划器（planner）对 `REWRITE_CURRENT` 的每个块决定「更新已有主题文档 / 新建主题文档」。若延伸已有主题则插入相应区域；若改变旧事实则记录 update 关系并重写受影响局部上下文；若不符合任何维护范围则新建主题文档。此步把**主题分配与修订合并**处理。
5. **清空与可见性**：更新后清空 `CURRENT`；巩固前 `CURRENT` 内容对检索模块仍可见，避免「提取与可检索之间的空档」。
6. **周期性 Split / Merge**：过大的文档被拆分（降低过宽局部上下文），描述同一维护范围的碎片文档被合并；每次结构更新后刷新摘要与元数据。

![[2606.10677_Memory_Extraction_Consolidation_page1.png|600]]

### 3. 推理时的智能体式检索（Agentic Retrieval）

提供两种检索变体：

- **Infini Memory-H（混合读取器）**：LLM 基于摘要选择候选文档 + BM25 分区检索补充词法匹配片段（Figure 4）。流程：文档目录（DocId + Summary）→ LLM 文档选择器 → 分块与相关度计算 → 相关 chunk → LLM 生成答案。
- **Infini Memory-A（智能体读取器）**：LLM 控制一个多步搜索过程（Figure 5）。模型自主选择工具、审查中间结果、按需扩展局部上下文，并决定何时证据充分。

检索开始时系统暴露**文档目录（catalog：id + summary）**与一组记忆工具，默认工具：全局词法搜索 `search`、文档内模式搜索 `grep_doc` / `grep`、目录浏览 `list_docs`、行区间读取 `read_lines`。三类检索行为分工：广搜找候选区域、局搜验证精确匹配、行区间读取恢复证据周边上下文。

检索循环在「工具调用」与「证据审查」间交替：早期步骤定位候选文档/标题，后期步骤读取局部区域并核验证据是否支撑查询。**停止条件**：智能体返回 stop 决策 / 达到最大迭代数（实验中为 7 轮）/ 达到证据预算 / 无法获得新有用证据。最终证据集可含文档级选择、标题级块或扩展行区间；片段级结果会被扩展到最近的连贯标题块，并**附带 `CURRENT` 的近期条目**（保证未巩固记忆仍可用）。若证据不足则触发保守的**词法 fallback（BM25）** 作为召回保障，不替代智能体检索策略。

![[2606.10677_Memory_Retrieval_Agentic_page1.png|600]]

### 4. 部署与可扩展性

默认以**结构化文本**为记忆载体：仅需普通文档存储 + 词法索引 + 确定性文件检查工具即可运行，无需预先配置向量库/图库/外部记忆服务。作者强调这是「**后端轻量（backend-light）而非零计算（computation-free）**」——智能体检索会用更多工具调用/token，周期巩固也有维护成本；收益在于默认记忆状态**可读、可编辑、可移植**。元数据区可存命名空间、实体 schema、访问规则、保留策略；也可把向量检索、图遍历、数据库查询、权限检查作为额外工具接入，同时保持主题文档作为共享记忆状态。

## 实验结果

**设置**：基准 MemoryAgentBench（四大能力：Accurate Retrieval / Test-Time Learning / Long-Range Understanding / Selective Forgetting）；基座 gpt-5-mini；chunk size 4096 tokens；LLM-as-Judge 用 gpt-5 给二值判定。记忆配置：`CURRENT` 达 5000 tokens 或时间阈值触发重写；主题文档 >5000 tokens 拆分、<1000 tokens 按摘要相似度合并；检索最多 7 轮工具调用，不足时 BM25 补充。

### 主结果（Table 1，全部为 accuracy 除特别注明）

| 方法 | AR-SH | AR-MH | AR-LME | AR-Event | **AR 均** | TTL-MCC | TTL-Rec | **TTL 均** | LRU-Summ | LRU-DetQA | **LRU 均** | SF-FC-SH | SF-FC-MH | **SF 均** | **总分** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RAPTOR | 32.0 | 39.0 | 38.2 | 48.2 | 39.4 | 56.8 | 14.0 | 35.4 | 25.3 | 45.6 | 35.5 | 16.0 | 2.0 | 9.0 | 29.8 |
| MemoRAG | 35.0 | 36.0 | 25.0 | 54.4 | 37.6 | 75.0 | 15.7 | 45.4 | 15.3 | 53.5 | 34.4 | 25.0 | 8.0 | 16.5 | 33.5 |
| HippoRAG-v2 | 78.0 | 70.0 | 54.7 | 72.2 | 68.7 | 65.2 | 12.3 | 38.8 | 32.1 | 54.3 | 43.2 | 58.0 | 5.0 | 31.5 | 45.5 |
| Mem0 | 28.0 | 36.0 | 42.0 | 35.5 | 35.4 | 35.2 | 11.2 | 23.2 | 12.4 | 42.3 | 27.4 | 25.0 | 3.0 | 14.0 | 25.0 |
| MemGPT | 49.0 | 30.0 | 42.7 | 45.6 | 41.8 | 65.6 | 14.3 | 40.0 | 10.9 | 40.2 | 25.6 | 32.0 | 3.0 | 17.5 | 31.2 |
| LightMem | 57.0 | 34.0 | 69.2 | 39.2 | 49.9 | 58.0 | 12.7 | 35.4 | 27.5 | 41.0 | 34.2 | 29.0 | 6.0 | 17.5 | 34.2 |
| REMem | 62.0 | 42.0 | 62.3 | 41.2 | 51.9 | 80.0 | 13.2 | 46.6 | 23.4 | 47.6 | 35.5 | 32.0 | 9.0 | 20.5 | 38.6 |
| **Infini Memory-H** | 77.0 | 76.0 | 76.0 | 83.0 | 78.0 | 81.0 | 15.8 | 48.4 | 57.2 | 78.4 | 67.8 | 80.0 | 22.0 | 51.0 | 61.3 |
| **Infini Memory-A** | **83.0** | **79.0** | **79.3** | **83.6** | **81.2** | **84.0** | **18.0** | **51.0** | **59.9** | 77.2 | **68.6** | **81.0** | **35.0** | **58.0** | **64.7** |

> 子集：SH/MH-QA=单/多跳文档 QA；LME=LongMemEval(S⋆) 多会话对话重构变体；Event=EventQA 时序事件推理；MCC=多分类；Rec=电影推荐(Recall@5)；Summ=小说摘要(Fluency×F1)；DetQA=侦探推理 QA；FC-SH/MH=FactConsolidation 单/多跳选择性遗忘。

**要点**：Infini Memory-A 总分 64.7%，超最强基线（HippoRAG-v2 45.5%）+19.2 个百分点，四大能力全部领先：AR +12.5、TTL +4.4、LRU +25.4、SF +26.5。相较 -H（61.3%），智能体检索平均再 +3.4，最大增益在选择性遗忘（+7.0）——显式时序与来源线索帮助读取器追踪被修订的事实。LRU 内部呈权衡：-A 在摘要类问题领先，-H 在细节 QA 领先（分区级覆盖更广）。

**FC-MH 结构性局限**：FC-SH 81.0% vs FC-MH 35.0% 的差距揭示了**写时巩固的结构上限**——单跳遗忘可在写时用「近期覆盖（recency override）」在单文档内解决；多跳遗忘的推理链常跨多个在不同时间更新的主题文档，没有单次重写能强制跨文档一致性，缺任一跳即级联失败。该困难对任务本身是内在的（作者引 MemoryAgentBench：即便 o4-mini 也随上下文从 6K→32K 在 FC-MH 上从 80.0% 跌到 14.0%）。

### 消融实验（Table 2 / 3，基于 LongMemEval S⋆）

**组件消融**：

| 变体 | 维护 | 检索 | Acc | Δ vs -A |
|---|---|---|---|---|
| Infini Memory-A（完整） | ✓ | Agentic | 79.3 | — |
| Infini Memory-H | ✓ | Summary+BM25 | 76.0 | −3.3 |
| Summary-only | ✓ | Summary | 41.7 | −37.6 |
| w/o Split & Merge | — | Summary+BM25 | 69.3 | −10.0 |

- **结构维护消融**（读取固定为 -H）：关闭 split/update 与小文档 merge 后，准确率 76.0→69.3（−6.7）。缺口集中在「知识更新」与「多会话」问题（依赖远距离回合的证据并在读时协调）；单会话内问题退化很小，因为 `CURRENT` 重写已能清理局部重复与矛盾。
- **检索策略消融**：单次摘要选择仅 41.7%（摘要丢细粒度事实：精确数值、时间戳、实体）；加 BM25 分区（-H）→76.0%；智能体读取器（-A）→79.3%（后续搜索 + 局部审查 + 互补证据拼接）。

**拆分阈值敏感性（Table 3）**：曲线不对称——降到 ≥3000/≥1000 仅损失 1.7/2.0 分（即便库膨胀到 762 个文档，分区仍主题聚类、过碎可恢复）；升到 ≥7000/≥9000 却损失 5.3/6.3 分（少数超大文档混入不相关子主题，同时损害巩固时的主题路由与读时的分区检索）。默认 ≥5000 恰好略高于 4096 chunk 预算，使拆分成为对少数「吸收了多个 chunk」文档的安全阀。

| 拆分阈值(tokens) | #Docs | Acc | Δ vs 默认 |
|---|---|---|---|
| ≥1000 | 762 | 74.0 | −2.0 |
| ≥3000 | 319 | 74.3 | −1.7 |
| ≥5000（默认） | 322 | 76.0 | — |
| ≥7000 | 280 | 70.7 | −5.3 |
| ≥9000 | 255 | 69.7 | −6.3 |

**结论归因**：固定 -H 读取器时，移除结构维护损失 6.7 分（76.0→69.3）；固定维护记忆时，从 -H 升级到 -A 增益 3.3 分（76.0→79.3）。**结构维护贡献大于检索升级，且两者缺一不可**。

## 深度分析

### 创新点

1. **把记忆表示为「主题文档」这一有界语义单元**：介于「孤立记录」与「单一时序日志」之间，既保留局部上下文，又便于重写/拆分/合并。这是对 A-MEM「原子笔记 + 动态链接」、知识图谱记忆的一种反向选择——用**可读可编辑的纯文本**换取可维护性与基础设施简洁性。
2. **写入/巩固解耦（buffer → 周期巩固）**：显式区分「提取频率」与「维护范围」，用 `CURRENT` 缓冲吸收高频写入，`REWRITE_CURRENT` 作为一次性归一化草稿，把主题路由与事实修订合并处理，减少在线维护开销与不稳定编辑。设计动机与 LightMem 相近，但强调纯文本主题文档与显式巩固算子。
3. **把「智能体式检索」延伸到结构化文本记忆的读路径**：LLM 迭代选工具、审查中间结果、扩展局部上下文、组装答案导向的证据，并带明确的停止预算；BM25 fallback 作召回保障。相比 REMem（在图上做 agentic 检索）与 A-MEM（agency 主要在记忆构建），本文把 agency 落在纯文本读路径上。
4. **元数据驱动的事实修订**：`seq`/`time`/`source` 随条目搬移使修订显式化，写时「近期覆盖」在单文档内解决单跳遗忘——这是 SF 大幅领先的直接原因。
5. **后端轻量、可移植**：默认无需向量库/图库，记忆状态可读可编辑可移植，且元数据/工具留有扩展位（命名空间、访问规则、向量/图工具可插拔）。

### 局限性

1. **多跳选择性遗忘的结构性瓶颈**：FC-MH 仅 35.0%。写时巩固无法强制跨文档一致性，跨多个不同时间更新的主题文档的推理链会级联失败；作者坦承这对任务是内在困难，但也意味着当前架构对「跨主题的事实一致性维护」缺乏机制。
2. **成本非零且未系统量化**：智能体检索（最多 7 轮工具调用）与周期巩固都引入额外 LLM token / 延迟；论文承认「backend-light 非 computation-free」，但缺少对 token 成本、延迟、维护开销的定量对比（相对基线的效率账未展开）。
3. **主题/维护范围的定义偏经验**：「主题」由「未来如何使用」界定，路由/拆分/合并阈值（5000/1000）依赖经验设定；拆分敏感性显示阈值偏高会显著掉分，对不同数据分布的鲁棒性未充分验证。
4. **评测范围有限**：主要基于 MemoryAgentBench（单基准），作者自述应「作为基准级证据而非对全部长期记忆场景的完整刻画」；且强依赖 gpt-5 系列（-mini 作基座、gpt-5 作 judge），对更弱模型的可迁移性未知。
5. **规划器/重写全靠 LLM 忠实度**：巩固的正确性依赖写侧 prompt 的四条不变式（忠实源文本、保留元数据、按近期规则解决矛盾、只输出机器可解析结果），LLM 出错会污染持久状态，缺乏纠错/回滚讨论。

### 未来方向

- 面向**跨文档一致性**的巩固机制（如全局一致性检查、跨主题事实图叠加），以攻克 FC-MH 级联失败。
- 自适应的主题划分与拆分/合并阈值（按数据分布/查询模式动态调整）。
- 系统化的**成本-效果**权衡分析与检索预算自适应（何时停、何时触发 fallback）。
- 混合后端：在纯文本主题文档之上按需接入向量/图工具，验证「可插拔扩展」的实际收益。
- 更广基准与更弱基座上的泛化验证，以及巩固错误的检测与回滚。

## 评估

**质量评分：8.3/10**

**理由**：
- **问题定义清晰、动机扎实（+）**：把持久记忆抽象为「write / maintain / read」的生命周期维护问题，并用四类失效模式（碎片化/冲突/压缩损失/检索不足）组织全文，逻辑自洽、切中长期记忆痛点。
- **方法有工程审美（+）**：主题文档 + buffer 解耦 + agentic 读取三件套设计合理，纯文本、无向量/图库的「后端轻量」路线在可维护性、可编辑性、可移植性上有明显实用价值，贴合工业落地。
- **实验有说服力（+）**：MemoryAgentBench 上总分领先最强基线 19.2 分，四大能力全面领先；消融清晰地把增益拆解为「结构维护 6.7 分 + 检索升级 3.3 分」，并诚实分析了 FC-MH 的结构性上限与拆分阈值敏感性。
- **诚实度高（+）**：主动披露「backend-light 非 computation-free」、单基准局限、FC-MH 瓶颈，学术诚信良好。
- **扣分项（−）**：仅单一基准 + 强依赖 gpt-5 系列，效率/成本无定量对比，多跳事实一致性缺机制，主题划分与阈值偏经验。属于「设计优雅、工程价值高但理论新意中等、评测面偏窄」的强应用型工作。

**与「智能体记忆-事实修订/巩固」的相关性：极高（9.5/10）**
- 本文正面攻击**事实修订**：条目级 `seq`/`time`/`source` 元数据使修订显式化，写时「近期覆盖」在单文档内解决单跳选择性遗忘，SF 指标大幅领先（+26.5），是「事实修订」主题的高价值参考。
- 本文的**巩固（consolidation）** 设计（buffer → REWRITE_CURRENT → 路由入库 → 周期 split/merge）是「缓冲巩固」范式的清晰样板，且消融证明结构维护是主要增益来源。
- FC-MH 的失败分析为「跨文档事实一致性」这一未解难题提供了明确的问题定位，可直接对接本库 [[paper-workflow-keyword-evolution]] 之外的记忆维护研究线索。
- 与 Mem0 / MemGPT / A-MEM / LightMem / REMem 的对比与定位清晰，适合作为「持久记忆表示 + 维护 + 检索」三位一体的对照锚点。
