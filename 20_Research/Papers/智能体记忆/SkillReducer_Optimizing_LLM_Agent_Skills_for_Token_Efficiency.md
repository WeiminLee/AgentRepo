---
date: "2026-08-07"
paper_id: "arXiv:2603.29919"
title: "SkillReducer: Optimizing LLM Agent Skills for Token Efficiency"
authors: "Yudong Gao, Zongjie Li, Yuanyuan Yuan, Zimo Ji, Pingchuan Ma, Shuai Wang"
institution: "香港科技大学（HKUST）等"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-compression
  - skill-debloating
  - token-efficiency
  - routing
  - progressive-disclosure
  - delta-debugging
  - skill-bloat
  - 技能压缩
  - 技能库
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# SkillReducer: Optimizing LLM Agent Skills for Token Efficiency

## 基础信息
- **论文ID**：arXiv:2603.29919
- **作者**：Yudong Gao, Zongjie Li, Yuanyuan Yuan, Zimo Ji, Pingchuan Ma, Shuai Wang
- **机构**：香港科技大学（HKUST）等（Affiliation 待源码确认）
- **发布时间**：2026-03-29
- **会议/期刊**：arXiv (cs.SE, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2603.29919)

## 摘要

### 英文摘要
LLM-based coding agents rely on skills, pre-packaged instruction sets that extend agent capabilities, yet every token of skill content injected into the context window incurs both monetary cost and attention dilution. To understand the severity of this problem, we conduct a large-scale empirical study of 55,315 publicly available skills and find systemic inefficiencies: 26.4% lack routing descriptions entirely, over 60% of body content is non-actionable, and reference files can inject tens of thousands of tokens per invocation. Motivated by these findings, we present SkillReducer, a two-stage optimization framework. Stage 1 optimizes the routing layer by compressing verbose descriptions and generating missing ones via adversarial delta debugging. Stage 2 restructures skill bodies through taxonomy-driven classification and progressive disclosure, separating actionable core rules from supplementary content loaded on demand, validated by faithfulness checks and a self-correcting feedback loop. Evaluated on 600 skills and the SkillsBench benchmark, SkillReducer achieves 48% description compression and 39% body compression while improving functional quality by 2.8%, revealing a less-is-more effect where removing non-essential content reduces distraction in the context window. These benefits transfer across five models from four families with a mean retention of 0.965, and generalize to an independent agent framework.

### 中文翻译
基于 LLM 的编码 agent 依赖 **skills**（预打包的指令集，扩展 agent 能力），但注入上下文窗口的每个技能 token 既产生货币成本又稀释注意力。为理解问题严重性，作者对 **55,315 个公开技能**做大规模实证研究，发现系统性低效：**26.4% 完全没有路由描述**、**超过 60% 的 body 内容不可操作**、reference 文件单次调用可注入数万 token。受此启发提出 **SkillReducer**，一个两阶段优化框架。**阶段一**优化路由层：用**对抗式 delta debugging** 压缩冗余描述、生成缺失描述。**阶段二**重构技能 body：基于 taxonomy 分类 + **渐进披露**，把可操作核心规则与按需加载的补充内容分离，用**保真检查**与**自纠正反馈环**验证。在 600 个技能与 SkillsBench 基准上评估，SkillReducer 达到 **48% 描述压缩**与 **39% body 压缩**，同时功能质量提升 **2.8%**，揭示一个 **"less-is-more"** 效应——移除非必要内容减少上下文窗口中的注意力分散。这些收益跨四个族五个模型迁移（平均保留 0.965），并泛化到独立 agent 框架。

## 1. 解决什么问题？

### 背景
基于 LLM 的编码 agent（Claude Code、Cursor、Windsurf 等）支持 **skill** 机制：预打包的指令集，含领域规则、代码模板、参考文档。设计初衷是省 token——不用每次对话重复指令，技能把可复用知识封装、按需加载。技能生态快速增长（SkillHub 等市场 + 社区分享数千个）。技能因此成为一种**新兴软件工件**：被编写、版本化、经市场分享、被开发者维护，却缺乏传统源代码享有的成熟优化生态。

### 问题是什么
讽刺的是，**当前编写的技能往往增加而非减少 token 消耗**。一个技能含两个功能组件：①简短 description（agent 运行时用它路由用户查询）；②注入上下文窗口的 body 指令。上下文 token 很贵：10,000 token 技能每次调用成本 $0.03-$0.15，频繁使用 agent 的团队每月技能内容可花数百美元。对 55,315 技能的实证分析发现系统性的管理不善：
- **F1 路由层**：26.4% 技能完全没有描述（破坏路由机制、迫使 agent 盲目评估 body），44.1% 缺失或少于 20 token；另一边很多描述过度冗长（非路由内容如功能清单/冗余触发词/示例）。
- **F2 body 层**：仅 38.5% 是可操作核心规则，40.7% 是 background、12.9% 是 example、7.6% 是 template——超过 60% 是无论任务相关与否都被注入上下文窗口的非可操作内容。
- **F3 文件构成**：14.8% 技能带 reference 文件，100 个 SkillHub 技能含 505 文件共 167 万 token，单次调用可注入数万 reference token。

核心问题：**技能作为软件工件患"技能膨胀"（skill bloat，类比 software bloat），如何系统性去除非必要内容、同时保持路由正确性与任务性能？**

## 2. 用了什么方法？

### 核心思想
SkillReducer 把技能"去膨胀"当作**自动化关注点分离**问题：把技能拆成路由层与 body 层分别优化。阶段一用**对抗式 delta debugging** 把冗余描述压到 1-minimal 形式、为缺失描述生成最小充分版本；阶段二用 **taxonomy 驱动分类 + 渐进披露**把单体技能转成分层架构（核心规则常载 + 非核心按需加载）。一句话：**像软件去膨胀移除未用代码路径一样，SkillReducer 移除技能的非必要内容来降 token 成本、提注意力。**

### 方法架构
论文框架图（Figure 3 用 x4 示意）：

![[2603.29919_x1.png|800]]

> 图1：三个来源技能的 description 与 body token 长度分布。描述校准不良（26.4% 缺失/过短、另有冗余），body 超 60% 不可操作。

![[2603.29919_x2.png|800]]

> 图2：技能 body 条目的 UMAP 投影 + GMM 聚类（k=5）。五个聚类与 LLM 分配的 taxonomy 类别对齐（silhouette=0.393），说明 body 内容类型在结构上有别。

![[2603.29919_x4.png|800]]

> 图3：SkillReducer 总览。阶段一（上）用模拟 oracle 驱动的 delta debugging 压缩路由描述再经真实环境验证；阶段二（下）分类 body 内容、类型特定压缩、reference 去重、经保真与任务质量门 + 反馈环验证。

优化目标（关键公式）：

`$$\text{Cost}(s)=|s\cdot d|+|s\cdot b|+\sum_{r\in s\cdot R}|r|,\qquad \text{Cost}'(s)=|s'\cdot d|+|b^*|+\sum_{r\in R^*_{\text{used}}}|r|$$`

### 关键创新
1. **大规模实证研究（核心洞见）** — 55,315 个公开技能揭示技能膨胀的系统性：26.4% 无描述、60%+ body 不可操作、reference 可注入数万 token。技能被当作软件工件却无去膨胀生态。三个发现直接驱动两阶段设计。
2. **对抗式 delta debugging 的路由压缩（阶段一）** — 用**模拟路由 oracle**（目标技能 + 4 个 TF-IDF 相似干扰项 + 1 个 LLM 生成的"影子"对抗技能）作为单调谓词，对语义子句做 ddmin 得 1-minimal 描述；再经**真实环境验证**（Claude Code CLI 触发检测）校正模拟 oracle 的过度乐观，失败时贪婪恢复最多 3 步。缺失/过短描述则从 body 提取 3 个路由信号（主要能力/触发条件/唯一标识）生成。
3. **Taxonomy 驱动渐进披露（阶段二，核心洞见）** — 把单体技能重构为**核心模块 b\***（常载）+ 按需 reference 模块（examples/templates/background，agent 经 read_file 按需拉取）。用五类 taxonomy（core/background/example/template/redundant）做 LLM 分类 + 跨验证，类型特定压缩（示例按概念去重、背景摘要保留事实、模板去重），跨文件去重 body-reference 重叠，并给 reference 加"when 触发子句 + 3-5 主题关键词"路由元数据。
4. **保真门 + 自纠正反馈环（质量保障）** — Gate1 保真检查（每类型操作概念子集保持，失败类型回滚）；Gate2 任务评估（三条件 D 无技能/A 原始/C 压缩，retention=min(score_C/score_A,1)，52.3% 用确定性代码执行 + 47.7% 用 LLM 评测，压缩用 DeepSeek-V3、评测用 Qwen3.5 分离防偏）。Gate2 失败时把缺的非核心项**提升回核心规则**（原样保留不再压缩），循环至多 2 次——用小幅 token 开销换完整功能保留。

## 3. 实验怎么设计的？

### 数据集
- 实证研究：**Wild**（55,315 用户技能，GitHub 爬取）+ **SkillHub**（100 个策展技能）+ **Community**（620 社区技能）。
- 优化评估：**600 个技能** + 外部 **SkillsBench** 基准。
- 每技能 5 个评估任务（core-only + needs-reference 混合），rubric 派生自原 body。

### 基线方法
- LLMLingua（token 级剪枝）、直接 LLM 压缩、截断、随机删除（等 token 预算下对比）。
- 三种条件：D（无技能，下界）/ A（原始 body+references）/ C（压缩 core + 按需 references）。

### 评估指标
描述压缩率、body token 压缩率、功能质量（pass rate）、retention（相对原始的性能保留）、跨模型/跨框架泛化。

### 主要结果
- **token 节省**：描述 **48%** 平均压缩、body **39%** 平均 token 减少。
- **质量保持或提升**：任务评估 86.0% pass rate、SkillsBench **100%** pass rate；压缩后功能质量相对原始提升 **2.8%**——**less-is-more** 效应（移除非必要内容减少上下文注意力分散，对更长更冗长的技能尤其明显）。
- **跨模型泛化**：收益跨四个族五个模型迁移，平均 retention **0.965**；并泛化到独立 agent 框架。
- **等 token 预算基线对比**：显著优于 LLMLingua、直接 LLM 压缩、截断、随机删除。
- **案例分析**：marketing-strategy-pmm 技能 description 87→32 token（63%）、body 2543→540 token（79%），调用成本 core-only 从 12,019 降到 540 token；Gate2 确认 score_C=1.0 vs score_A=0.93（less-is-more）。

## 4. 消融实验与结论

### 消融设计
实证研究 + 等 token 预算基线对比 + 跨模型/跨框架迁移验证 + 自纠正反馈环行为分析。

### 关键结论
1. **技能膨胀是系统性的（核心发现）**：26.4% 无路由描述、60%+ body 不可操作、14.8% 带 reference 可注入数万 token——根因是技能编写缺**关注点分离**（作者把 spec/文档/数据混进单体文件）。
2. **less-is-more 效应**：压缩后的技能功能质量反而 +2.8%，因为移除非必要内容减少上下文窗口里的注意力分散——不是"多技能就好"而是"少而精更好"。
3. **结构感知优于统一剪枝**：相比 token 级（LLMLingua）或句子级剪枝，taxonomy 驱动 + 渐进披露保留路由正确性与任务性能。
4. **对抗 oracle + 真实验证补洞**：模拟 oracle 快速但过度乐观，真实环境触发验证 + 选择性恢复达到 100% 路由保留（除过时技能）。
5. **自纠正反馈环保证功能保留**：提升缺失项回核心规则，用小幅 token 开销换完整 retention，循环单调收敛。

## 5. 借鉴价值

### 对该领域的贡献
把技能当作**软件工件**做系统性去膨胀优化：用 55,315 技能的实证研究揭示"技能膨胀"问题，用两阶段框架（对抗式 delta debugging 路由压缩 + taxonomy 驱动渐进披露）降 token 成本、提注意力，并揭示 less-is-more 效应。对用户研究的 skill 生命周期，这是**技能压缩/执行侧**的强代表——直接回答了"技能库怎么在不伤功能的前提下瘦身、怎么把单体技能转成按需加载的分层架构"。

### 横向对比
- 相比 **SkillZip**（契约保持节级图压缩）：SkillZip 用图压缩保留依赖契约，SkillReducer 用 taxonomy 分类 + 渐进披露分离核心/非核心，且聚焦**路由层 + body 层 token 优化**与**把单体转分层**（不一定压缩成图）。
- 相比 **LLMLingua / Gisting**（通用 prompt 压缩）：这些是 token 级/嵌入级统一剪枝，SkillReducer 针对技能的结构化（路由描述 + 可操作规则 vs 示例/背景）做结构感知处理，保留路由正确性与任务性能。
- 相比 **SkillCenter**（技能库质量门控）：SkillCenter 用 SkillGate 门控入库，SkillReducer 优化已入库技能的内部 token 效率——一个管"收不收"、一个管"瘦不瘦"。
- 相比 **SkillCenter/GSE**（技能库规模演化）：SkillReducer 不增删技能，而是压缩单个技能的内容，是技能库"瘦身"的补位。

### 局限性
- 评估聚焦编码 agent 技能，更宽 agent 形态未验证。
- 依赖 LLM 分类器（DeepSeek-V3）做 taxonomy 分类，分类质量影响压缩保持。
- 自纠正反馈环至多 2 次迭代，极复杂技能的压缩可能保守。
- 机构信息待源码确认（Affiliation 未在抓取文本中显示）。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 契约保持节级图压缩
- [[SkillCenter_SkillHub_Open_Source_Skill_Library|SkillCenter]] — 开源技能库质量门控
- [[SkillTrace_Query-Skill_Graph_Composition_Retrieval|SkillTrace]] — 查询-技能图组合检索
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|SPARK]] — 轨迹级验证（对照）

### 对比分析
| 对比维度 | 本文 (SkillReducer) | SkillZip | SkillCenter | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能 token 膨胀去化 | 技能库图压缩保契约 | 技能库质量门控 | **SkillReducer 聚焦"单技能内容瘦身"** |
| 方法范式 | 对抗 delta debugging + taxonomy 渐进披露 | 节级图压缩 | SkillGate 门控 + 来源接地 | 结构感知压缩 vs 图契约 vs 门控 |
| 优化对象 | 路由描述 + body 层 token | 库内技能依赖图 | 入库技能质量 | 内容层 vs 结构层 vs 库层 |
| 关键洞见 | **less-is-more** 注意力分散 | 压缩破坏可执行性仍失败 | 无人类验证可扩展 | 三者在"技能库瘦身"互补 |
| 领域 | 编码 agent 技能 | 通用技能库 | 开源技能库 | 编码 vs 通用 vs 开放 |

### 位置定位
- **本文在领域中的位置**：技能**压缩/执行上下文管理**侧的代表（单体→分层的 token 效率优化）。
- **演进关系**：技能形成（trace→skill）→ 建库检索（SkillCenter/SkillTrace）→ **压缩执行（SkillZip 图压缩 / SkillReducer 内容渐进披露）** → 演化维护（CODESKILL/GSE）。SkillReducer 补上"技能库内部单技能怎么瘦身、怎么转按需加载"这一环，与 SkillZip 的图压缩互补（一个动结构、一个动内容）。
- **后续研究方向**：① 把 SkillReducer 的渐进披露与 SkillZip 的契约保持图压缩结合，Content+Structure 双管齐下；② 把 SkillReducer 的 taxonomy 分类与 CODESKILL 的可学习管理策略结合，让压缩决策也适应下游 agent；③ 把 less-is-more 效应与 D2Skill/UCOB 的"技能增益可内化"结合，量化压缩后技能对策略的因果效用。

## 我的评价

**8.0/10** — 以 55,315 技能的实证研究揭示"技能膨胀"问题 + 两阶段去膨胀框架（对抗式 delta debugging 路由压缩 + taxonomy 渐进披露），达 48% 描述/39% body 压缩且功能质量 +2.8%（less-is-more），跨五模型/独立框架泛化。局限是聚焦编码 agent、依赖 LLM 分类器、机构信息待确认。

## 相关论文
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩，结构层对照
- [[SkillCenter_SkillHub_Open_Source_Skill_Library|SkillCenter]] — 技能库质量门控，库层互补
- [[SkillTrace_Query-Skill_Graph_Composition_Retrieval|SkillTrace]] — 技能检索，检索侧对照
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护，维护侧互补

## 外部资源
- [论文链接](https://arxiv.org/abs/2603.29919)