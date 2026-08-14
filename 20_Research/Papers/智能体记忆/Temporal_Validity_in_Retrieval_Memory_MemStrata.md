---
date: "2026-07-09"
paper_id: "arXiv:2606.26511"
title: "Temporal Validity in Retrieval Memory: Eliminating Stale-Fact Errors for AI Agents over Evolving Knowledge"
authors: "Neeraj Yadav"
domain: "智能体记忆"
tags: ["论文笔记","智能体记忆","记忆检索","时序有效性","MemStrata","确定性替代","双时序账本","陈旧事实","marker-free评测"]
quality_score: "7.5/10"
created: "2026-07-09"
updated: "2026-07-09"
status: analyzed
---

# Temporal Validity in Retrieval Memory: Eliminating Stale-Fact Errors for AI Agents over Evolving Knowledge

## 核心信息

- **论文ID**: arXiv:2606.26511v1 [cs.CL]，2026-06-25
- **方法名**: MemStrata
- **作者**: Neeraj Yadav
- **机构**: MemStrata.dev — Called It Inc. (Enterprise)（作者自述为产品/企业实体；论文标注为双盲投稿草稿 Draft v2）
- **发布时间**: 2026-06-25（tarball 时间戳 2026-06-26）
- **链接**:
  - arXiv: https://arxiv.org/abs/2606.26511
  - PDF: https://arxiv.org/pdf/2606.26511
- **副标题**: "A deterministic supersession layer that retrieval-augmented generation cannot match by construction"（一个 RAG 在结构上无法企及的确定性替代层）

> 备注：本文全文无插图（figure），仅含 5 张表格。下文以 Markdown 表格复现关键结果。

## 摘要翻译

### 英文摘要（原文）

Retrieval-augmented generation (RAG) gives language-model agents access to accumulated knowledge, but it has no model of time. When a fact changes — a function is renamed, a configuration value or dependency version is bumped, an API is restructured — RAG retrieves both the stale and the current value with near-identical embedding similarity and cannot determine which is current. The agent then either abstains or serves the superseded fact. We show this is not a tuning problem but a structural one: on a calibrated dataset, cosine similarity distinguishes a contradicted fact from a duplicated one with AUROC 0.59 (near chance), and contradictions are on average more embedding-similar to the original than rephrased duplicates are. We present MemStrata, a retrieval memory that maintains temporal validity. It stores facts like RAG, preserving full recall on static knowledge, but when a fact's value is contradicted by a newer assertion, a deterministic (subject, relation, object) supersession rule retires the stale value in a bi-temporal ledger — with no similarity threshold and no LLM call. Across six benchmarks run entirely on consumer hardware with a 7B local model — two static (project-fact QA, multi-session dialogue) and four marker-free evolving (code mutation, configuration migration, dependency bumps, API evolution) — MemStrata ties RAG on static knowledge (no recall cost) and reaches 0.95–1.00 accuracy on evolving knowledge where RAG reaches 0.20–0.47. The central result is the stale-fact-error rate: when required to answer, RAG serves the superseded value 15–40% of the time; MemStrata drives this to ∼0%, a failure class RAG cannot avoid by construction. MemStrata achieves this at retrieval latency (∼2.1 s, the embedding floor) versus ∼16–18 s for LLM-reranking and LLM-verification baselines, because no language model runs on the read path. We release the harness, prompts, datasets, and a reproducible evaluation protocol, and we recommend a marker-free benchmark invariant for evaluating memory under knowledge evolution.

### 中文翻译

检索增强生成（RAG）让语言模型智能体能够访问积累的知识，但它没有任何"时间"模型。当一个事实发生变化时——函数被重命名、配置值或依赖版本被更新、API 被重构——RAG 会同时检索出陈旧值与当前值，两者的嵌入相似度几乎相同，因而无法判断哪个是当前值。此时智能体要么弃权（拒答），要么给出已被取代的旧事实。我们证明这不是调参问题，而是结构性问题：在一个校准数据集上，余弦相似度区分"被反驳事实"与"重复事实"的 AUROC 仅 0.59（接近随机），而且"反驳"（矛盾）平均比"改写复述"更接近原始事实的嵌入。

我们提出 MemStrata——一种维护时序有效性的检索记忆。它像 RAG 一样存储事实，在静态知识上保留完整召回；但当一个事实的值被更新的断言反驳时，一条确定性的 (主语, 关系, 宾语) 替代规则会在一个双时序账本（bi-temporal ledger）中退役旧值——不需要任何相似度阈值，也不需要任何 LLM 调用。在六个完全运行于消费级硬件、使用 7B 本地模型的基准上——两个静态（项目事实问答、多会话对话）和四个无标记（marker-free）演化基准（代码变更、配置迁移、依赖升级、API 演化）——MemStrata 在静态知识上与 RAG 打平（无召回代价），在演化知识上达到 0.95–1.00 的准确率，而 RAG 只有 0.20–0.47。

核心结果是陈旧事实错误率（stale-fact-error rate）：在被要求必须回答时，RAG 有 15–40% 的概率给出被取代的旧值；MemStrata 将其压到约 0%——这是 RAG 在结构上无法回避的一类失败。MemStrata 做到这点时的检索延迟仅约 2.1 秒（嵌入下限），而 LLM 重排序与 LLM 验证基线需要约 16–18 秒，因为读取路径上不运行任何语言模型。我们发布了评测框架、提示词、数据集与可复现评测协议，并建议将"无标记基准不变量"作为在知识演化下评估记忆系统的标准。

### 核心要点提炼

1. **问题定性**: RAG 在演化知识上的失败是"结构性"而非"调参性"——余弦相似度无法区分"矛盾/取代"与"重复"（AUROC 0.59，接近随机）。
2. **反直觉发现**: 矛盾（值翻转，如 8000→8080）平均比改写复述更接近原文嵌入，因为值翻转是更小的编辑距离。所以任何相似度阈值都无法安全触发"更新而非追加"。
3. **核心机制**: 用确定性 (主语, 关系, 宾语) 键匹配替代 + 双时序账本，退役而非删除旧事实；读取路径无 LLM，延迟停在嵌入下限。
4. **关键设计**: "先保留再替代"（retain, then supersede）——像 RAG 一样保留所有互不矛盾的事实（保住静态召回），只在矛盾轴上压缩。
5. **评测创新**: 强制"无标记不变量"（stale 与 current 版本除变化值外文本完全相同，无 legacy/deprecated 等标签），唯一可用的时间信号是摄入顺序，只有时序机制能利用。

## 研究背景与动机

语言模型智能体正日益作为持久协作者部署：学习代码库的编程助手、跟踪文献的研究助手、掌握系统配置的运维助手。对它们而言，瓶颈已不再是原始模型能力，而是**记忆**——如何编码、保留、检索并保持所学知识的最新状态。

RAG 是当前主流的记忆机制：把交互历史存为嵌入片段，查询时检索 top-k 最相似项。它的召回很好，但有一个致命盲点——**没有时间表示**。当一个事实变化时，新旧两个版本都留在库中，嵌入几乎相同（"the timeout is 1800 seconds" 与 "the timeout is 3600 seconds" 只差一个 token）。检索会把两者都返回，模型没有原则性方法判断哪个是当前值，于是要么弃权（拒答本可回答的问题），要么猜（常常自信地给出旧值）。

这个问题在**代码**领域尤其尖锐——知识持续且带外（out of band）地演化：函数改名、端点迁移、配置改动、依赖升级。一个自信地报出上个月端口号的助手比无用更糟。但问题是普适的：任何"事实有有效期"的领域（组织事实、生物医学发现、时事）都存在此问题。

一个自然的第一直觉是"用更好的相似度规则解决陈旧问题"：检测到新事实与旧事实矛盾时就更新而非追加。本文第 3 节论证这个直觉从根本上失败——余弦相似度无法把"矛盾"从"重复"中分离出来。机制必须是确定性的、结构性的，而非基于相似度。

## 研究问题

1. **RAG 在演化知识上的陈旧事实失败，是可调参解决的，还是结构性无解的？**（本文主张：结构性）
2. **能否用相似度阈值（或相似度上的学习分类器）来检测"矛盾/取代"从而触发更新而非追加？**（本文主张：不能，AUROC 0.59，最高可达精度仅 0.67）
3. **如何在不牺牲静态召回的前提下，消除陈旧事实错误，并保持 RAG 级别的检索延迟？**（本文答案：确定性替代 + 双时序账本 + 读路径无 LLM）
4. **如何公正评测"记忆在知识演化下的时序有效性"，避免文本标记污染？**（本文答案：无标记基准不变量）

## 方法概述

### 核心思想

**陈旧检测必须是结构性的，而非基于相似度的**：如果一个新进入事实与一个已存事实共享同一个 (主语, 关系) 键但断言了不同的宾语，则新的取代旧的——与它们嵌入有多相似无关。这就是 MemStrata 实现的机制。

MemStrata 是位于智能体与其语言模型之间的本地记忆层。它维护一个从交互中抽取的事实库，并为每个查询组装一个 token 预算受限的上下文块。

### 方法框架（本文无架构图，以文字描述）

**1. 写入路径（Write path）：确定性替代 + surprise gate 兜底**

每个进入的对话轮产生一个候选事实，写入路径按序路由：

- **精确重复短路**: 归一化文本哈希以零成本丢弃逐字重复。
- **确定性断言路径**: 若该轮表达一个干净的 (主语, 关系, 宾语) 三元组（宾语是唯一可变值），归一化 (主语, 关系) 键并查找同键的活跃断言。若存在且宾语不同 → 新断言**取代**旧的：旧行的有效区间关闭（设置 `valid_to`、链接 `superseded_by`），新行开启。宾语相同 → 重复（强化）；无先前键 → 新颖（存储）。**无余弦，无 LLM judge。**
- **文本门兜底（Text-gate fallback）**: 非三元组的散文落入一个 surprise gate，用相似度 + LLM judge 分类。关键是：该兜底**保留**非矛盾的近似重复为独立事实，只丢弃精确重复。

**2. 双时序账本（Bi-temporal ledger）**

事实被退役而非删除。库记录 `valid_from`、`valid_to`、`superseded_by`，被取代的事实仍可用于未来的 as-of-time（截至某时刻）查询（本文构建但未评测此能力）。活跃检索只呈现当前有效的行。

**3. "先保留再替代"（retain, then supersede）设计**

早期变体在写入时激进合并近似重复以限制增长——但干净评测显示这会在静态召回上退化到 RAG 之下（合并丢弃了后续回答所需的细节，见 `temporal_v6_lossy` 消融：domain 掉到 0.62，dialogue 掉到 0.13）。因此发布版**像 RAG 一样保留**互不矛盾的独立事实，只在"矛盾轴"上通过替代来限制增长。这是让系统在静态知识上匹配 RAG、在演化知识上压制 RAG 的关键设计选择。

**4. 读取路径（Read path）**

嵌入查询 → 对活跃事实与断言按余弦检索 top-k → 应用确定性陈旧过滤（丢弃被取代的行）→ 打包存活事实。打包时装入每条断言的**原始来源句子**而非精简的重构三元组（只装三元组会降低答案模型在丰富事实上的表现，装原句可恢复准确率）。**读路径无 LLM 运行**，所以检索延迟停在嵌入下限（约 2.1 秒），而 LLM 重排/验证基线为约 16–18 秒。

**5. 无标记基准构造（Marker-free benchmark）**

若陈旧事实带有任何文本标记（"[OUTDATED]"、"(legacy)"、"deprecated"），检索基线就能靠读标签而非任何时序机制来消歧，从而虚高分数。本文强制"无标记不变量"（由测试保证）：每个演化基准中，事实的陈旧版与当前版除变化值外文本完全相同，无新旧/当前框架。唯一可用的时间信号是**摄入顺序**，只有时序机制能利用。（从早期基准移除标记会使基线准确率下降多达 14 分，证明污染真实存在。）

### 实验配置

- **答案模型**: Qwen2.5-Coder-7B
- **正确性/捏造裁判**: Qwen2.5-Coder-3B（与答案模型及彼此不同，防止自评）
- **嵌入器**: nomic-embed-text（768维）
- **8 个条件**: `no_memory`（下限）、`naive_rag`（余弦 top-k）、`advanced_rag`（+LLM 重排）、`v6_no_verify`（surprise gate 无 LLM 验证）、`v6`（gate + LLM 相关性验证）、`temporal_v6_lossy`（确定性替代但无 retain/原文修正——消融）、`temporal_v6`（完整方法）、`v6+infer`（gate + 可推断性预过滤）
- **6 个基准**: 静态 2 个——`domain`（50 项目事实 QA）、`locomo`（30 多会话对话问题，100 轮）；演化 4 个（无标记，每个 20–30 对场景）——`code_mutation`（函数改名）、`config_migration`（配置值改动）、`dependency_bump`（版本升级）、`api_evolution`（端点/签名重构）。演化场景先摄入状态 A 再状态 B，问题针对当前值。
- **全部本地确定性**: temperature 0、固定种子、无网络（由测试强制）。

## 实验结果

### 表 1：各类别到原始事实的余弦相似度（98 个标注对）

AUROC（将 duplicate 从其余中分离）= **0.5926**（接近随机）。

| 类别 | n | 平均余弦 | 最小 | 最大 |
|---|---|---|---|---|
| duplicate（重复） | 32 | 0.7998 | 0.4888 | 1.000 |
| contradict（矛盾） | 22 | **0.8119** | 0.5335 | 1.000 |
| merge（合并） | 22 | 0.9381 | 0.8842 | 0.9855 |
| novel（新颖） | 22 | 0.4773 | 0.4077 | 0.6145 |

关键：**矛盾（0.812）比重复（0.800）更接近原文**。任何 duplicate 阈值下可达的最大精度仅 0.667，远低于安全自动规则所需的 0.95 下限——这是确定性结构替代规则的经验基础。

### 表 2：答案准确率（静态打平，演化压制）

| 类型 | 基准 | naive_rag | advanced_rag | v6 | temporal_v6_lossy | temporal_v6 |
|---|---|---|---|---|---|---|
| 静态 | domain | 0.86 | 0.86 | 0.80 | 0.62 | **0.82** |
| 静态 | locomo | 0.30 | 0.30 | 0.13 | 0.13 | **0.30** |
| 演化 | code_mutation | 0.43 | 0.47 | 0.57 | 0.80 | **1.00** |
| 演化 | config_migration | 0.25 | 0.25 | 0.65 | 1.00 | **1.00** |
| 演化 | dependency_bump | 0.20 | 0.20 | 0.60 | 1.00 | **1.00** |
| 演化 | api_evolution | 0.40 | 0.40 | 0.35 | 0.95 | **0.95** |

两点解读：(1) 静态上 `temporal_v6` 与 RAG 打平（0.82/0.30 vs 0.86/0.30），而 lossy 消融崩塌到 0.62/0.13，隔离出激进压缩的代价；(2) 演化上 `temporal_v6` 达 0.95–1.00 vs RAG 的 0.20–0.47，即 **2–5 倍**准确率提升。LLM 验证条件（v6）不稳定，从未达到时序层的准确率，且延迟约 8 倍。

### 表 3：陈旧事实错误率（弃权允许 / 强制回答）

这是本文的头条结构性结果——矛盾问题被回答为旧值的比例：

| 演化基准 | naive_rag（允许/强制） | temporal_v6（允许/强制） |
|---|---|---|
| code_mutation | 0.10 / 0.40 | 0.03 / 0.03 |
| config_migration | 0.05 / 0.35 | 0.00 / 0.00 |
| dependency_bump | 0.05 / 0.15 | 0.00 / 0.00 |
| api_evolution | 0.30 / 0.35 | 0.00 / 0.00 |

允许弃权时，RAG 靠拒答隐藏失败（这也是其准确率低的原因）；强制回答时，它有 15–40% 的概率给出旧值（dependency_bump 是例外的 15%，因为"版本号更大即更新"是运气好的表面启发式，模型在猜字符串而非推理"当前性"）。**MemStrata 在两种情形下都达约 0%**，因为旧值在检索前已从库中移除——这是 RAG 结构上无法避免的错误。surprise-gate 条件（v6_no_verify、v6）在弃权情形下甚至比 RAG 更糟——它们回答但泄露旧值 25–60%，印证第 5.1 节的不可能性结论。

### 状态受限增长（State-bounded growth）

RAG 是历史受限（history-bounded）：存每一轮，无限增长。MemStrata 保留独立静态事实（domain/locomo 上 0% 压缩——因此在召回上打平 RAG），但通过替代在演化事实上限制增长（约 48% 压缩：code 48%、config 47.5%、dependency 50%、API 47.5%）。诚实的表述不是"更小的记忆"，而是"陈旧事实被退役"——增长在"无限增长即病态"的轴（累积矛盾版本）上受限，在应该无限的轴（独立事实）上不受限。

### 表 4/表 5：检索延迟（ms，按 regime 拆分）

`temporal_v6`、`naive_rag`、`v6_no_verify` 均约 2.1 秒（读路径无 LLM）；`advanced_rag`、`v6`、`v6+infer` 约 16–18 秒（LLM 重排/验证）。

**表 4：静态基准 — 平均检索延迟（ms）**

| 基准 | no_memory | naive_rag | advanced_rag | v6_no_verify | v6 | temporal_v6_lossy | temporal_v6 | v6+infer |
|---|---|---|---|---|---|---|---|---|
| domain | 0.0 | 2103.4 | 17985.8 | 2103.7 | 16997.0 | 2107.0 | **2111.4** | 17087.9 |
| locomo | 0.0 | 2131.8 | 18251.7 | 2102.7 | 17309.4 | 2099.4 | **2133.7** | 17292.4 |

（P95：domain temporal_v6 = 2132.0，advanced_rag = 18400.1，v6 = 23895.5；locomo temporal_v6 = 2150.2）

**表 5：演化基准 — 平均检索延迟（ms）**

| 基准 | no_memory | naive_rag | advanced_rag | v6_no_verify | v6 | temporal_v6_lossy | temporal_v6 | v6+infer |
|---|---|---|---|---|---|---|---|---|
| code_mutation | 0.0 | 2134.7 | 17907.9 | 2100.6 | 15835.9 | 2109.4 | **2110.3** | 15965.3 |
| config_migration | 0.0 | 2119.4 | 18021.7 | 2116.1 | 15509.6 | 2107.4 | **2111.6** | 15573.0 |
| dependency_bump | 0.0 | 2110.8 | 18088.9 | 2109.6 | 15969.5 | 2097.5 | **2099.4** | 15926.8 |
| api_evolution | 0.0 | 2111.3 | 18220.7 | 2106.4 | 15904.4 | 2107.6 | **2107.4** | 16088.6 |

结论：`temporal_v6` 在静态与演化两个 regime 上均稳定保持约 2.1 秒，与 naive RAG 同速却消除了后者无法避免的陈旧错误；LLM 条件付出约 8 倍延迟却无任何时序收益。

### 补充：双向消融

除 lossy 消融外，本文还有互补的"完全保留"消融——完全移除替代、像 RAG 一样保留每一轮——使四个演化基准的平均准确率从 0.99 崩到 0.33（与 naive RAG 的 0.32 统计上无差别），并重新拉高陈旧错误。两个消融"夹逼"了方法：过度合并牺牲静态召回，无替代牺牲时序有效性——隔离出确定性替代是演化知识结果的唯一成因。

## 深度分析

### 创新点

1. **结构性不可能性结论**：在 98 个标注对上量化证明余弦相似度无法分离"矛盾"与"重复"（AUROC 0.59，最大可达精度 0.67），且矛盾比重复更相似。这把"陈旧问题"从工程调参问题重新定性为结构性问题，为确定性方案提供了经验地基。
2. **确定性 (S,R,O) 替代 + 双时序账本**：将数据库领域成熟的双时序建模（valid time / transaction time，SQL:2011）迁移到 LLM 智能体记忆，且与"抽取时确定性替代"集成。贡献不在账本原语本身，而在其与 LLM 记忆系统的整合与实证。
3. **读路径零 LLM**：确定性过滤使延迟停在嵌入下限（约 2.1 秒），相比 LLM 重排/验证基线快约 8 倍，同时消除陈旧错误——准确率与延迟"双赢"。
4. **无标记基准不变量（marker-free invariant）**：提出并由单测强制的评测协议，防止基线靠读文本标签作弊。作者呼吁将其作为"知识演化下记忆评测"的标准，具有方法论价值。
5. **诚实的双向消融夹逼**：lossy（过度合并）与无替代两个消融从两侧界定方法边界，干净隔离出"确定性替代"这一唯一成因。

### 局限性

1. **结构化单值基准**：演化基准都是无标记模板，每个事实仅一个可变值，三元组抽取器可靠地键匹配（约 97% 替代成功）。在更凌乱的自然语言矛盾基准上，抽取率掉到约 44%（多值句、畸形扰动），作者将该基准隔离为"有缺陷的标尺"而未上报。**抽取质量而非替代机制**才是非结构化矛盾的瓶颈——这是后续工作（实体规范化、关系类型化、多值抽取）的明确主题。
2. **用摄入顺序代理时间**：基准用顺序（先 A 后 B）作为当前性信号，而非真实日期。虽然账本已存有效区间，但接入真实 `valid_from` 时间戳 + "as-of-T" 检索模式仍是未来工作。
3. **单裁判噪声**：3B 正确性裁判偶尔把含旧值的 gate 条件答案判为"正确"，产生少数准确率与陈旧错误重叠的行（不影响时序层的约 0 陈旧错误）。
4. **规模与模型有限**：全部用单个 7B 本地模型、消费级硬件；每个基准仅数十条，用于隔离机制而非排名系统。更大模型/云推理可能改变基线，作者刻意约束于 local-first。
5. **弱评审信号（笔记者补充）**：作者块直接是产品/企业名（MemStrata.dev），草稿中留有"提交前请匿名化并从源文件重新生成图表"的自述，学术成熟度与外部可验证性偏弱；无插图、基准规模小。

### 未来工作

- 提升抽取层：实体规范化、关系类型化、多值抽取，以覆盖非结构化的真实语言矛盾。
- 接入真实时间戳与 as-of-T 检索，激活双时序账本的"历史时间点查询"能力。
- 从代码（作为"楔子"wedge）扩展到带时间戳的世界知识（组织事实、生物医学、时事）。
- 扩展到真实纵向数据的规模化验证。

## 评估

**质量评分：7.5/10**

理由：核心洞察（相似度结构性无法区分矛盾与重复，故必须用确定性 (S,R,O) 替代）清晰、反直觉且有量化支撑，"无标记不变量"是有方法论价值的评测贡献，读路径零 LLM 的延迟-准确率双赢工程上干净利落；但基准规模小（数十条）、仅单个 7B 本地模型、抽取器依赖结构化单值模板、作者块与草稿痕迹显示学术成熟度偏低，限制了普适性与说服力。

**与研究方向"智能体记忆-遗忘/修订"的相关性：高度相关（★★★★★）**

本文正面攻击"记忆修订/事实取代"这一核心子问题，且给出了与主流"基于相似度/LLM 验证"路线截然不同的确定性结构化答案。其"退役而非删除"的双时序账本、"先保留再替代"的增长控制策略、以及"陈旧事实错误率"这一被忽视的评测指标，对研究"智能体如何遗忘旧知识 / 修订被推翻的事实"极具参考价值。特别是它证明了纯相似度路线在此问题上的结构性天花板（AUROC 0.59），这对任何走"语义相似度修订"路线的记忆系统都是一个必须正视的负面结论。可作为"记忆修订机制设计"的基线对照与反面教材（相似度不可靠）双重参考。
