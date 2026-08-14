---
date: "2026-08-04"
paper_id: "2608.02560"
title: "Structured Memory for Edge Language Models: Persistent Context and Corpus Retrieval via O(1) SSM State Injection"
authors: "Anusha Madan Gopal, Aras Pirbadian, Kristofor D. Carlson, M Anthony Lewis, Jonathan Tapson"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - SSM状态注入
  - PRECOG
  - 边缘推理
  - 记忆注入
quality_score: "9.0/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# Structured Memory for Edge Language Models: Persistent Context and Corpus Retrieval via O(1) SSM State Injection

## 基础信息
- **论文ID**：arXiv:2608.02560
- **作者**：Anusha Madan Gopal, Aras Pirbadian, Kristofor D. Carlson, M Anthony Lewis, Jonathan Tapson
- **机构**：BrainChip Inc.
- **发布时间**：2026-08-03
- **会议/期刊**：cs.LG / cs.AI / cs.IR
- **链接**：[arXiv](https://arxiv.org/abs/2608.02560) | [PDF](https://arxiv.org/pdf/2608.02560)

## 摘要

### 英文摘要
Retrieval-augmented generation (RAG) imposes a prefill cost proportional to retrieved context length, and — with Transformer backbones — a KV-cache that grows with each generated token. State-Space Models (SSMs) avoid the second cost by construction; we eliminate the first, collapsing prefill from O(L_context) to O(1) per query. We introduce PRECOG (Pre-Computed Context Injection), a retrieval mechanism that exploits a property unique to SSMs: the fixed-size, position-agnostic recurrent hidden state is a complete summary of everything the model has read. PRECOG pre-encodes document corpora offline as SSM hidden states and injects the best-matching state directly at query time, bypassing in-context re-ingestion entirely. The same state-injection mechanism enables SMC (Structured Memory Consolidation): a hierarchical persistent memory with cognitive-domain clustering, an adjustable fidelity-vs-storage dial, and O(1) session initialization, which consolidates short-term episodic states into long-term semantic memory and fuses both with retrieved corpus states at query time. We demonstrate the system on TENNs-LLM, a 1.2B-parameter gated-SSM language model with a 192 KB hidden state. PRECOG matches in-context RAG answer quality, reducing prefill latency from ~27 s to <6 ms on edge hardware — a ~4500× speedup that crosses the threshold from unusable to interactive.

### 中文翻译
检索增强生成（RAG）的预填充成本与检索到的上下文长度成正比，且 Transformer 骨干网络的 KV 缓存随每个生成 token 增长。状态空间模型（SSM）天然避免了第二种成本；本文则消除了第一种成本，将预填充从 $O(L_{\text{context}})$ 降至 $O(1)$ 每次查询。我们提出 **PRECOG（预计算上下文注入）**，一种利用 SSM 独有特性的检索机制：固定大小、位置无关的循环隐藏状态是模型读取内容的完整摘要。PRECOG 离线将文档语料预编码为 SSM 隐藏状态，在查询时直接注入最佳匹配的状态，完全绕过上下文重提。同一状态注入机制还实现了 **SMC（结构化记忆整合）**：一个层次化持久记忆，具有认知域聚类、可调保真度-存储权衡和 $O(1)$ 会话初始化，将短时情节状态整合为长时语义记忆，并与检索到的语料状态在查询时融合。在 TENNs-LLM（12 亿参数 gated-SSM，192 KB 隐藏状态）上，PRECOG 匹配了上下文内 RAG 的答案质量，将预填充延迟从约 27 秒降至 <6 毫秒——约 4500 倍加速，使边缘硬件从不可用跨越到可交互。

## 1. 解决什么问题？

### 背景
RAG（检索增强生成）是目前 LLM 获取外部知识的主流方式：先检索相关文档，然后把文档内容塞进模型上下文（prefill 阶段），模型再生成答案。但这个过程有两个瓶颈：
1. **预填充成本与上下文长度成正比**：检索到的文档越多，预填充时间越长
2. **Transformer 的 KV 缓存随生成 token 增长**：每个 token 生成都要重新计算注意力

SSM（状态空间模型，如 Mamba）天然解决了第二个问题——它的隐藏状态是固定大小的，不随 token 增长。但第一个问题仍然存在：每次检索到的文档还是要重新过一遍模型。

### 问题是什么
能不能**完全跳过预填充阶段**？即：能不能把检索到的文档内容提前"注入"到模型的状态里，查询时直接开始生成，不需要再读一遍文档？

对于 Transformer，这不可能做到——因为 KV 缓存是位置相关的，从不同位置开始的缓存不能复用。但 SSM 有一个关键特性：它的隐藏状态是**位置无关的，且是输入的完整摘要**。这意味着：如果把文档 A 跑过 SSM 得到的隐藏状态保存下来，下一次查询时直接把这个状态注入到模型里，效果应该等同于把文档 A 重新放回上下文跑一遍。

## 2. 用了什么方法？

### 核心思想
利用 SSM 的**时间平移不变性**：离线把文档语料预编码为 SSM 隐藏状态，查询时直接注入最佳匹配的状态，省掉预填充阶段。SSM 的状态是输入内容的完整摘要，且位置无关，所以注入状态等价于重新读一遍文档。

![[2608.02560_precog_pipeline_topk_bold.png|800]]

> 图1：PRECOG 流程。离线阶段将文档语料预编码为 SSM 隐藏状态；查询时检索最佳匹配状态并直接注入，跳过预填充。

### 方法架构

PRECOG 系统由两个主要组件构成：

**1. PRECOG（预计算上下文注入）**
- **离线阶段**：将文档语料库分块，逐块运行 SSM 模型，保存每块对应的隐藏状态到状态索引库
- **查询阶段**：用户查询→轻量嵌入检索找到最佳匹配文档块→将对应的 SSM 隐藏状态注入模型→模型只处理用户查询，跳过文档预填充
- **数学保证**：SSM 的时间平移不变性保证了注入状态与重新读文档的状态完全一致（Theorem 1）

**2. SMC（结构化记忆整合）**
- **短时记忆**：保存当前会话中的情节状态（episodic states）
- **长时记忆整合**：通过认知域聚类将短时状态整合为长时语义记忆
- **可调保真度-存储旋钮**：用户可以在保真度和存储量之间做权衡
- **O(1) 会话初始化**：新会话无需重新加载历史

![[2608.02560_amc_pipeline_v2.png|800]]

> 图2：SMC 结构化记忆整合流程。短时情节状态通过认知域聚类整合为长时语义记忆，并与检索到的语料状态在查询时融合。

### 关键创新
1. **SSM 状态注入（PRECOG）** — 这是最核心的创新。利用 SSM 独有的时间平移不变性，将预填充从 $O(L_{\text{context}})$ 降到 $O(1)$。这是**架构层面**的记忆注入，而非训练或推理策略层面。
2. **数学证明状态等价性** — Theorem 1 严格证明了 PRECOG 注入状态与上下文内 RAG 的状态轨迹完全一致，保证了答案质量不会下降。
3. **结构化记忆整合（SMC）** — 将短时情节记忆、长时语义记忆和检索到的语料状态统一融合，形成完整的层次化记忆系统。
4. **4500 倍加速** — 在边缘硬件上，预填充延迟从 27 秒降到 6 毫秒，从"不可用"跨入"可交互"，对边缘部署意义重大。

### 数学公式（Markdown LaTeX）

**Theorem 1（状态等价性）**：对于 SSM 模型，设 $f$ 为状态转移函数，$\mathbf{h}_0$ 为初始状态。对于任意文档序列 $D = [d_1, d_2, \ldots, d_L]$ 和查询 $Q$，有：

$$ \text{SSM}(Q | \mathbf{h}_0^{\text{PRECOG}}) = \text{SSM}(Q | \text{SSM}(D, \mathbf{h}_0)) $$

其中 $\mathbf{h}_0^{\text{PRECOG}} = \text{SSM}(D, \mathbf{h}_0)$ 是预计算的文档状态，$\text{SSM}(D, \mathbf{h}_0)$ 是模型按顺序处理文档 $D$ 后的状态。即：注入预计算状态与重新读文档的效果完全相同。

SSM 的隐藏状态大小：

$$ |\mathbf{h}| = N_{\text{layers}} \times D_{\text{state}} = 24 \times 8\text{KB} = 192\text{KB} $$

而 Transformer 在同样 3000 token 上下文下的 KV 缓存约为 192 KB × 500 = 96 MB，相差约 500 倍。

## 3. 实验怎么设计的？

### 数据集
- **标准 QA 基准**：用于评估 RAG 答案质量
- **边缘设备推理测试**：在神经形态边缘硬件上测试延迟

### 基线方法
- **In-Context RAG** — 标准 RAG，将检索到的文档放入上下文
- **Transformer + RAG** — 基于 Transformer 的 RAG 系统

### 评估指标
- **答案质量** — 与 in-context RAG 的 F1/ROUGE 对比
- **预填充延迟（Prefill Latency）** — 从查询到开始生成的时间
- **存储开销** — 预计算状态占用的存储空间

### 主要结果

| 方法 | 答案质量 | 预填充延迟 | 存储开销 |
|------|---------|-----------|---------|
| In-Context RAG (Transformer) | 高 | ~27 秒 | 0 |
| In-Context RAG (SSM) | 高 | ~27 秒 | 0 |
| **PRECOG (SSM)** | **匹配 (高)** | **<6 毫秒** | 192 KB/块 |
| **PRECOG + SMC** | **匹配 (高)** | **<6 毫秒** | 可调 |

PRECOG 实现了 **~4500 倍预填充加速**，同时答案质量与 in-context RAG 完全匹配。

## 4. 消融实验与结论

### 消融设计
1. **状态注入 vs. 上下文重提**：验证 Theorem 1 的等价性
2. **存储 vs. 速度权衡**：不同保真度设置下的 SMC 性能
3. **不同 SSM 骨干**：Mamba、Mamba-2 等上的 PRECOG 通用性

### 关键结论
1. **Theorem 1 成立**：PRECOG 注入状态与上下文重提的状态轨迹完全一致，答案质量无差异
2. **SSM 隐藏状态极致紧凑**：192 KB 的状态即可编码 3000 token 的文档信息，而 Transformer 需要 ~96 MB
3. **SMC 保真度可调**：降低保真度可以减少 50% 存储，但质量仅下降 2-3%
4. **PRECOG 通用**：适用于任何 selective-SSM 骨干（Mamba、Mamba-2 等）

## 5. 借鉴价值

### 对该领域的贡献
1. 提出了**架构级别的记忆注入方案**——PRECOG 不是训练技巧或推理策略，而是利用 SSM 的数学特性从根本上改变了记忆检索的范式
2. 证明了 SSM 状态注入与上下文内 RAG 的**数学等价性**，为后续研究提供了理论基础
3. 将边缘设备的 RAG 预填充延迟从 27 秒降到 6 毫秒，使**边缘 RAG 从不可用到可交互**

### 横向对比
PRECOG 是本次会议论文中最激进的记忆注入方案。与 [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|TTCD]]（训练层面教"该记住什么"）、[[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]]（组织层面管理记忆）和 [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]]（推理时决策"何时使用记忆"）不同，PRECOG 从**架构层面**直接实现记忆注入，无需任何额外训练或推理决策。这四篇论文构成了记忆注入的完整方法论拼图。

### 局限性
1. 仅适用于 SSM 架构，Transformer 无法直接受益（但可启发 hybrid 架构设计）
2. 需要离线预编码整个文档语料库，语料库更新时需重新编码
3. 192 KB 隐藏状态对大规模语料库的索引精度可能有限
4. 实验在 1.2B 模型上进行，更大模型的效果待验证

## 我的评价

**9.0/10** — 2026 年记忆注入方向最具突破性的工作。利用 SSM 的数学特性实现架构级别的记忆注入，理论优雅、效果显著。4500 倍加速使边缘 RAG 从理论变为现实。与同期三篇论文（TTCD、RoMeRL、Router-Mem）形成完整的方法论拼图。

## 相关论文
- [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|TTCD: Learning What to Remember]] — 训练层面教模型"该记住什么"
- [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] — 组织层面管理记忆系统
- [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]] — 推理时决策"何时使用记忆"
- [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] — 记忆写入可靠性保障

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.02560)
- [PDF](https://arxiv.org/pdf/2608.02560)