---
date: "2026-08-06"
paper_id: "2607.21447v1"
title: "RUMBA: Russian User Memory Benchmark"
authors: "Elizaveta Shevtsova, Inna Glebkina, Mark Baushenko, Pavel Gulyaev, Alena Fenogenova"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 基准测试
  - 长期记忆
  - 对话记忆
quality_score: "7.5/10"
related_papers: []
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# RUMBA: Russian User Memory Benchmark

## 基础信息
- **论文ID**：2607.21447v1
- **作者**：Elizaveta Shevtsova, Inna Glebkina, Mark Baushenko, Pavel Gulyaev, Alena Fenogenova
- **机构**：--
- **发布时间**：2026-07-23
- **会议/期刊**：cs.CL, cs.AI（arXiv 预印本）
- **链接**：[arXiv](https://arxiv.org/abs/2607.21447v1) | [PDF](https://arxiv.org/pdf/2607.21447v1)

## 摘要

### 英文摘要
The ability to handle long-term memory in LLMs is becoming increasingly critical, yet existing benchmarks remain English-centric and rely on aggregate retrieval metrics, failing to capture interactions between long-range context, temporal information, and reasoning. To address this, we introduce RUMBA (Russian User Memory BenchmArk) - a new benchmark for long-term conversational memory that provides a fine-grained taxonomy of memory-centric question types and a unified methodology accounting for semantic type, session scope, temporal reasoning, and the explicitness of temporal expressions. RUMBA consists of timestamped user-assistant dialogues with QA pairs requiring retrieval, combination, and reasoning across sessions. While designed for Russian, we also provide an aligned English subset under the same methodology. We evaluate contemporary memory systems and long-context models, and show how RUMBA serves as a diagnostic tool to analyze model behavior across benchmark slices and identify strengths and failure modes of different memory mechanisms.

### 中文翻译
LLM 处理长程记忆的能力越来越关键，但现有基准以英语为中心，依赖聚合检索指标，未能捕捉长程上下文、时间信息和推理之间的交互。本文提出 RUMBA，一个面向长程对话记忆的新基准，提供细粒度的记忆问题类型分类和统一方法论，涵盖语义类型、会话范围、时间推理和时间表达明确性。RUMBA 包含带时间戳的用户-助手对话，以及需要跨会话检索、组合和推理的 QA 对。虽然设计为俄语基准，但也在同一方法下提供了对齐的英语子集。

## 1. 解决什么问题？

### 背景
LLM 智能体需要记住和用户之前的对话，才能提供连贯的体验。但"记忆"这件事比看起来复杂得多：有时需要精确检索某个事实（"上周我提到的那本书叫什么？"），有时需要跨会话推理（"我上次推荐的方案你试了吗？"），有时涉及时间推理（"最近一周的变化是什么？"）。

### 问题是什么
现有的记忆基准有两个问题：一是几乎全是英语，缺乏多语言覆盖；二是只用聚合检索指标（如 recall@k）来评估，无法区分不同类型的记忆能力——比如"精确检索"和"时间推理"是两种完全不同的能力，但被混在一起打分。RUMBA 想要解决的是：提供一个能精细诊断 LLM 记忆能力的基准，涵盖不同记忆类型、时间推理和跨会话能力。

## 2. 用了什么方法？

### 核心思想
RUMBA 构建了一个细粒度的记忆问题分类法，按语义类型、会话范围、时间推理和时间表达明确性四个维度给问题打标签，然后用带时间戳的对话数据生成 QA 对，系统性地评估 LLM 在各种记忆能力上的表现。

### 方法架构

![[2607.21447_pipeline.png|800]]

> 图1：RUMBA 基准的整体构建流程。

![[2607.21447_taxonomy_general.png|600]]

> 图2：RUMBA 的记忆问题分类法——按语义类型、会话范围、时间推理等维度分类。

![[2607.21447_taxonomy_temporal.png|600]]

> 图3：时间推理维度的细分类别。

![[2607.21447_tax_temp.png|600]]

> 图4：时间表达类型分类。

### 关键创新
1. **细粒度记忆分类法** — 按语义类型、会话范围、时间推理和时间表达明确性四个维度对记忆问题系统分类，不再是单一的"检索"标签。
2. **跨会话推理能力评估** — 不仅评估单会话内的记忆，还评估跨会话的组合和推理能力。
3. **俄语 + 英语对齐子集** — 提供了俄语主基准和对齐的英语子集，支持多语言比较。
4. **诊断工具能力** — 不是简单给出一个总分，而是能按不同维度切片诊断模型的强弱项。

### 数学公式（Markdown LaTeX）
- 无特定数学公式。基准设计以分类法和数据构建为主。

## 3. 实验怎么设计的？

### 数据集
- **RUMBA 主基准**：俄语，带时间戳的用户-助手对话
- **英语对齐子集**：同一方法论的英语版本
- 对话数据包含跨会话的 QA 对，需要检索、组合和推理

### 基线方法
- 当代记忆系统（各类 RAG 和记忆增强框架）
- 长上下文模型（直接使用长上下文窗口）

### 评估指标
- 按语义类型、会话范围、时间推理等维度分组的准确率
- 聚合准确率（整体表现）

### 主要结果
RUMBA 作为诊断工具，揭示了不同记忆机制在不同维度上的优势和劣势。具体结果包括：
- 长上下文模型在精确检索上表现好，但在时间推理上弱
- 记忆增强系统在跨会话推理上有优势，但在精确检索上可能不如长上下文
- 不同记忆类型（事实记忆 vs 时间推理 vs 跨会话组合）的难度差异显著

## 4. 消融实验与结论

### 消融设计
- 按维度切片分析：改变问题类型、会话范围、时间推理需求
- 对比不同记忆系统在不同切片上的表现差异

### 关键结论
1. 聚合指标掩盖了模型在不同记忆维度上的显著差异——一个模型总分高，但可能在时间推理上很差
2. 时间推理是最难的记忆能力——大多数模型在此维度上表现不佳
3. 跨会话组合比单会话检索难得多——模型在处理跨会话信息时性能大幅下降
4. 时间表达明确性（显式 vs 隐式时间表达）对模型性能有显著影响

## 5. 借鉴价值

### 对该领域的贡献
提供了一个非英语（俄语）的长程记忆基准，以及一个系统化的记忆能力诊断框架。其细粒度分类法可以用于评估和比较不同记忆系统的能力分布。

### 横向对比
与 MemHarness、Setoka 等记忆基准相比，RUMBA 的独特之处在于：1）多语言覆盖（俄语+英语）；2）细粒度记忆分类法；3）侧重诊断而非简单排名。

### 局限性
- 基准规模有限，可能不覆盖所有实际场景
- 俄语语言特性可能影响结果的通用性
- 对话数据为合成构建，与真实用户对话存在差距

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MemHarness_Memory_Is_Reconstructed,_Not_Replayed|MemHarness]]：记忆基准，提出"记忆是重建的不是回放的"
- [[Setoka_A_Benchmark_for_Hierarchical_User_Understanding_in_Personalized_Agents|Setoka]]：层次化用户理解基准
- [[EvoArena_Tracking_Memory_Evolution_for_Robust_LLM_Agents_in_Dynamic_Environments|EvoArena]]：记忆进化基准

### 对比分析

| 对比维度 | RUMBA（本文） | MemHarness | Setoka |
|----------|--------------|------------|--------|
| 核心问题 | 对话记忆的细粒度诊断 | 记忆是重建还是回放 | 层次化用户画像理解 |
| 评测维度 | 语义类型/会话范围/时间推理 | 记忆重建 vs 回放区分 | 用户属性/行为/偏好层次 |
| 语言覆盖 | 俄语 + 英语子集 | 英语 | 英语 |
| 数据类型 | 合成对话 | 合成对话 | 异构用户数据 |
| 输出形式 | 维度切片准确率 | 重建 vs 回放区分度 | 层次化理解评分 |

### 位置定位
- **本文在领域中的位置**：记忆基准的**多语言扩展**和**细粒度诊断工具**。与 MemHarness 的"理解记忆的本质"相比，RUMBA 更侧重"诊断记忆能力的强弱项"。
- **与已有论文的演进关系**：MemHarness（记忆本质）→ RUMBA（多语言诊断）→ Setoka（层次化理解），是记忆评估从"是什么"到"怎么测"再到"测多深"的演进。
- **后续研究方向**：将 RUMBA 的分类法扩展到更多语言，或与 MemSIF 等记忆系统搭配使用作为评估工具。

## 我的评价

**7.5/10** — 提供了一个有价值的记忆诊断工具，细粒度分类法设计合理。但主要是基准贡献，方法创新较少。对记忆系统评估有参考价值，适合作为诊断工具使用。

## 相关论文
- [[MemSIF_From_Structured_Interactions_to_Dual-Track_Fact_Memory_for_LLM_Agents|MemSIF]] — 记忆系统与 RUMBA 可搭配使用（RUMBA 评估，MemSIF 是方法）
- [[A-SR_Self-Evolving_Agentic_LLMs_for_Symbolic_Regression_via_Hierarchical_Coordination|A-SR]] — 过程记忆概念，与 RUMBA 的对话记忆评估互补

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.21447v1)
- [PDF](https://arxiv.org/pdf/2607.21447v1)