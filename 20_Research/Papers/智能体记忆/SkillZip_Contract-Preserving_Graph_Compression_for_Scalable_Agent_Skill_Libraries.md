---
date: "2026-08-07"
paper_id: "arXiv:2608.05604"
title: "SkillZip: Contract-Preserving Graph Compression for Scalable Agent Skill Libraries"
authors: "Xingyu Tan, Xiaoyang Wang, Qing Liu, Xiwei Xu, Xin Yuan, Liming Zhu, Wenjie Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-library
  - skill-retrieval
  - skill-compression
  - graph-compression
  - procedural-memory
  - 技能压缩
  - 技能检索
quality_score: "8.3/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# SkillZip: Contract-Preserving Graph Compression for Scalable Agent Skill Libraries

## 基础信息
- **论文ID**：arXiv:2608.05604
- **作者**：Xingyu Tan, Xiaoyang Wang, Qing Liu, Xiwei Xu, Xin Yuan, Liming Zhu, Wenjie Zhang
- **机构**：UNSW Sydney、CSIRO（Data61）
- **发布时间**：2026-08-06
- **会议/期刊**：arXiv (cs.CL, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.05604) | [PDF](https://arxiv.org/pdf/2608.05604)

## 摘要

### 英文摘要
Large Language Models (LLMs) increasingly act as agents whose procedural knowledge is stored in reusable skill packages and loaded at inference time. As skill libraries grow, a central challenge is to expose the smallest sufficient executable context under a limited context budget. Existing systems struggle to reuse routines below the whole-skill level, preserve procedural contracts during compression, keep compressed routines executable and expandable, and update the compressed library as skills evolve. These challenges reveal a unit mismatch: skills are retrieved as packages, compressed as text, and converted into execution graphs only after retrieval, whereas reliable reuse requires a contract-bearing procedural unit. We propose SkillZip, an execution-aware procedural abstraction framework that performs contract-preserving compression over section-level graphs. SkillZip rewrites recurring contract-valid motifs into reversible ported macros while preserving boundary signatures, dependency closure, verifier reachability, and source-level expansion. At inference time, it hydrates a compact, dependency-closed context and expands macros only when required. ReZip further integrates new skills and revises risky macros using execution evidence. Comprehensive experiments on technical and embodied agent benchmarks show SkillZip consistently outperforms the strongest baseline by up to 12.2 points, while achieving a 3.46x compression ratio with 99.2% dependency preservation and 98.7% verifier reachability. Scaling analyses further confirm robust retrieval across skill libraries ranging from 200 to 100K skills.

### 中文翻译
LLM 越来越多地作为 agent 运行，其程序性知识存储在可复用的技能包里并在推理时加载。随着技能库增长，核心挑战变成：**在有限的上下文预算下，暴露最小且足够的可执行上下文**。现有系统难以在整技能粒度之下复用例程、在压缩时保留程序性契约、让压缩后的例程保持可执行可扩展，也难以在技能演化时更新压缩库。这些挑战暴露了一个**单元错配**：技能被当"包"检索、当"文本"压缩、检索后才转成执行图，而可靠复用需要的是**携带契约的程序性单元**。作者提出 **SkillZip**，一个执行感知的程序性抽象框架，在**节级（section-level）图**上做契约保持压缩。SkillZip 把重复出现且契约有效的 motif 改写成可逆的移植宏（ported macros），同时保留边界签名、依赖闭包、验证器可达性和源码级展开。推理时它水合出一个紧凑、依赖闭合的上下文，仅按需展开宏。**ReZip** 进一步用执行证据整合新技能并修订有风险的宏。在技术 + 具身 agent 基准上，SkillZip 一致超过最强基线最高 12.2 分，达到 3.46× 压缩率、99.2% 依赖保持、98.7% 验证器可达性；扩展到 200–100K 技能的库都保持稳健检索。

## 1. 解决什么问题？

### 背景
LLM agent 的任务成功往往依赖**程序性知识**（procedural knowledge）而非事实性知识——比如怎么归一化一个表格、怎么验证产物正确。技能包（skill package）成为 agent 的外部程序性记忆层：存指令、支撑资源、执行与验证规则，在推理时加载，改技能不用重训。技能库越大，skill provider 越要在预算内挑出任务相关的程序并暴露给 agent。

### 问题是什么
技能库增长后暴露出一系列**单元错配**：
1. **粒度错配**：技能被当作一个"包"整体检索，但真正可复用的是包内部的例程（routine）——"加载表格"这个例程同时被清洗、透视、绘图技能共用，却无法在整技能粒度以下复用。
2. **压缩错配**：现有系统把技能当"文本"压缩，压缩过程不保留执行契约（输入输出、前置条件、验证条件），压完了可能**不可执行**。
3. **时序错配**：技能在检索后才被转成执行图，而可靠复用需要的是**携带契约的程序性单元**。

作者一句话点破：**技能被当包检索、当文本压缩、检索后才转图——三个环节的单元不一致，导致"压缩后仍可执行"这一核心需求无法满足。**

## 2. 用了什么方法？

### 核心思想
SkillZip 把技能库先转成**节级程序性子图**，再在子图上做**契约保持压缩**：只把"接口一致、依赖闭合、验证器可达"的重复 motif 压成可逆宏，其余保留。推理时按任务**水合（hydrate）**一个紧凑且依赖闭合的上下文，只按需展开宏。一句话：**把"重复的、可安全压缩的例程"抽象成宏，其余原样保留——压缩率上去了，可执行性一点不少。**

### 方法架构
论文框架图（Figure 1）：

![[2608.05604_x1.png|800]]

> 图1：SkillZip 总览。技能包 → Sec2Graph 建节级程序子图 → MotifZip 契约保持压缩（重复例程→可逆宏）→ 推理时 PathHydrate 水合紧凑依赖闭合上下文 → ReZip 增量维护。

四阶段流程：

```mermaid
graph LR
    A[技能包 skill s] --> B[Sec2Graph<br/>节级程序子图<br/>grounding + 契约提取]
    B --> C[MotifZip<br/>契约保持压缩<br/>重复 motif → 可逆宏]
    C --> D[PathHydrate<br/>查询引导水合<br/>紧凑依赖闭合上下文]
    D --> E[Agent 执行]
    C --> F[ReZip<br/>增量维护<br/>整合新技能/修订宏]
    F --> C
```

### 关键创新
1. **Sec2Graph：技能从"文本包"变成"节级程序子图"** — 把技能拆成带执行角色的节节点（Operation/Verifier 等），提取每节局部契约（I/O、资源、guard、verifier），连成可执行子图（weak-order/依赖/验证/修复边），跨技能共享规范原型。这解决"整技能太粗、无法复用内部例程"。
2. **MotifZip：契约保持压缩（核心洞见）** — 用轻量**类型化图文法**挖重复子图，但只压"契约有效"的：接口稳定 + 执行闭合（依赖不外泄或经宏端口暴露）+ 验证可达（状态改变操作不脱离验证器）。表面相似不安全——两处都"加载数据"可能要求不同输出/验证器。压缩后每条宏记录类型端口、可执行契约、验证器钩、源码展开指针。
3. **PathHydrate：预算内的可执行上下文** — 查询映射为锚点→双级种子融合（节级余弦 + 技能级 RRF）→搜索紧凑连通子图→按需渲染宏。对表格任务可能只加载共享 tabular-ingest 契约 + pivot-total 验证器，把绘图节留在上下文外。
4. **ReZip：增量维护闭环** — 新技能用现有宏立即复用；残差 motif 只有跨技能支持≥m、压缩增益>0、契约有效才被提升为新宏。执行轨迹作为证据**修订有风险的宏**——这是"压缩库随技能演化"的关键。

## 3. 实验怎么设计的？

### 数据集
- **SkillsBench**：跨领域程序性任务求解（与 SkillTrace 同款）。
- **ALFWorld**：具身多步交互。
- 基座模型：**MiniMax-M2.7** 与 **gpt-5.2-codex**。

### 基线方法
- **Vanilla Skills**：整技能库加载。
- **Vector Skills**：embedding 独立检索（整技能 embedding）。
- **GoS (Graph-of-Skills)**：图关系传播相关性。
- **SkillDAG**：技能组织成 DAG（最强图基线）。

### 评估指标
- 任务奖励（SkillsBench）/ 回合成功率（ALFWorld）。
- 检索质量：Ret@1、Ret@5、MRR（gold-annotated 查询）。
- 结构保真度：DPR（依赖保持率）、VR（验证器可达率）、压缩率、token 成本。

### 主要结果
| 方法 | SkillsBench (M2.7) | ALFWorld (M2.7) | SkillsBench (codex) | ALFWorld (codex) |
|------|------|-----------|-----------|----------|
| Vanilla Skills | 27.4 | 89.3 | -- | -- |
| Vector Skills | 21.5 | 92.9 | -- | -- |
| GoS | 34.4 | 93.6 | -- | 93.6 |
| SkillDAG | 36.8 | 70.1 / 93.6 | -- | 93.6 |
| **SkillZip** | **33.3** | **79.3** | **43.0** | **96.4** |

- MiniMax-M2.7：SkillsBench 33.3（+6.0 over SkillDAG）、ALFWorld 79.3（+12.2）；gpt-5.2-codex：43.0（+6.2）、96.4（+2.8，GoS/SkillDAG 已 93.6 仍再涨）。
- 检索质量显著提升：SkillsBench Ret@1 66.7→73.6、Ret@5 78.2→92.0、MRR +10.0；ALFWorld Ret@1 +27.8（M2.7）/ +30.3（codex）。
- **压缩与结构保真**：3.46× 压缩率、99.2% DPR、98.7% VR；token 降 47.0%（prompt processing）、工具调用降 21.7%。
- **可扩展性**：Ret@1 优势随库增长扩大（200→100K 技能：6.2→23.3）；100K 规模仍 65.1 Ret@1、248.3ms 在线检索+水合。

## 4. 消融实验与结论

### 消融设计
在 SkillsBench 上按单元/压缩/水合三组拆组件（Table 3）：

### 关键结论
| 变体 | R | Ret@1 | Tok | DPR | VR |
|------|-----|-------|-----|-----|-----|
| 完整 SkillZip | **33.3** | **73.6** | 1,941 | 99.2 | 98.7 |
| 去节级节点（换技能级） | 27.9 | 66.7 | 3,103 | -- | -- |
| 去 MotifZip | 31.0 | 71.8 | 2,967 | 100.0 | 100.0 |
| 去依赖闭包 | 28.6 | 72.1 | 1,653 | 82.3 | 92.6 |
| 去验证器约束 | 29.1 | 72.8 | 1,668 | 94.9 | 76.4 |
| 去全局节救援 | 30.4 | 68.2 | 1,812 | 96.5 | 96.8 |
| 去自适应水合 | 31.5 | 73.2 | 2,587 | 99.2 | 98.7 |

1. **节级节点是最大胜负手**：换成技能级节点，Ret@1 -6.9、奖励 -5.4、上下文 +59.9%——节级程序是后续所有阶段输入。
2. **去 MotifZip 检索仍好但上下文 +52.9%**：motif 抽象主要移除契约兼容的重复结构，贡献在压缩而非检索。
3. **去依赖闭包 / 验证器约束：检索几乎不变，但可执行结构受损**——DPR 掉到 82.3、VR 掉到 76.4。**"检索对 + 压缩破坏可执行性"仍失败**，这是全文最核心的洞见。
4. **水合组件优化上下文**：去全局节救援 Ret@1 -5.4（初始技能邻域漏掉有用节）；去自适应水合多用 33.3% token。

## 5. 借鉴价值

### 对该领域的贡献
把技能库检索从"整技能装载/检索"推进到"**节级程序检索 + 契约保持压缩**"，正面回答"技能多了、上下文预算有限时，怎么暴露最小且可执行的上下文"。它的核心贡献是**引入契约保持（contract-preserving）这一可计算约束**：压缩不再只是减 token，而是保证依赖闭包、验证器可达、边界签名不变——压缩后仍可执行。对用户研究的 skill 库建设，这是**检索/组合侧 + 压缩侧**的强代表。

### 横向对比
- 相比 **SkillTrace**（查询-技能图 + 二部匹配 + 个性化 PageRank）：SkillTrace 做"选哪组技能"，SkillZip 做"选出来后如何在预算内暴露节级可执行上下文"——粒度更细（节级 vs 整技能），且额外解决库的压缩与演化。
- 相比 **SkillDAG / GoS**（图检索基线）：SkillZip 一致超越，靠的是节级单元 + 契约保持压缩，而非只是图结构。
- 相比 **SkillCenter**（大规模建库/管理）：SkillZip 是"库建好之后的检索+压缩"，两者衔接——SkillCenter 建库，SkillZip 在库上做执行上下文压缩。

### 局限性
- 过度依赖节级图构建质量：Sec2Graph 的节切分/角色推断错，后续全错。
- 契约检查（依赖闭包/验证可达）是结构约束，不等同于语义正确性。
- 压缩偏好"重复例程"，对高度特化的技能（无重复 motif）压缩收益有限。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents|SkillTrace]] — 查询-技能图检索/组合
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模技能库构建/管理
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — trace→技能形成

### 对比分析
| 对比维度 | 本文 (SkillZip) | SkillTrace | SkillCenter | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 预算内暴露最小可执行上下文 | 选哪组技能（组合） | 库如何建大/管理 | **SkillZip 是"检索后的压缩+执行"环节** |
| 方法范式 | 节级图 + 契约保持压缩 | 查询-技能图 + 二部匹配/PageRank | 多源管线 + SkillGate | 压缩 vs 图搜索 vs 建库 |
| 粒度 | **节级**（例程级） | 整技能 | 整技能 | SkillZip 最细 |
| 可扩展性 | 明确测 200→100K | 未强调 | 21.7 万库 | SkillZip 提供缩放证据 |
| 结论一致性 | 检索+压缩保可执行 | 图检索+依赖传播 | 质量受控可规模化 | **三环衔接：建库(SkillCenter)→选组(SkillTrace)→压缩执行(SkillZip)** |

### 位置定位
- **本文在领域中的位置**：技能库**检索/压缩/执行上下文侧**的改进者（契约保持压缩路线）。
- **演进关系**：技能形成（SKILL-DISCO/W2S）→ 技能管理（SkillCenter）→ 技能检索组合（SkillTrace）→ **技能压缩执行（SkillZip）**，构成"技能生命周期"的完整闭环。
- **后续研究方向**：① 把 SkillZip 的节级压缩接到 SkillTrace 的查询-技能图上，让组合检索结果直接以压缩可执行上下文暴露；② 与 SkillCenter 的 21.7 万库衔接，验证节级管线在超大规模库上的端到端效果；③ 用 W2S 的可执行运行时规格补强 Sec2Graph 的角色/契约提取。

## 我的评价

**8.3/10** — 以"契约保持压缩"的可计算约束 + 节级程序单元，正面解决了"技能检索后如何在预算内暴露可执行上下文"这一此前被忽视的环节。三阶段（建图/压缩/水合）+ 增量维护（ReZip）闭环完整，消融清晰（节级节点 -6.9、依赖闭包/验证约束保可执行性），跨 2 基座 + 缩放 200→100K 均有证据。局限是依赖节级图构建质量、契约是结构而非语义保证。

## 相关论文
- [[SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents|SkillTrace]] — 检索/组合侧，SkillZip 的衔接对象
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模建库，SkillZip 的上游
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 技能形成，前置环节

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.05604)
- [PDF](https://arxiv.org/pdf/2608.05604)