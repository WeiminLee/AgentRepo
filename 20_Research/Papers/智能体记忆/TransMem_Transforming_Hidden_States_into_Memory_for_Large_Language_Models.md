---
date: "2026-08-03"
paper_id: "2607.29032"
title: "TransMem: Transforming Hidden States into Memory for Large Language Models"
authors: "Haodong Lei, Junming Liu, Yirong Chen, Pinlong Cai, Botian Shi, Ding Wang, Hongsong Wang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 参数化记忆
  - 自蒸馏
  - 长上下文
quality_score: "8.8/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# TransMem: Transforming Hidden States into Memory for Large Language Models

## 基础信息
- **论文ID**：2607.29032
- **作者**：Haodong Lei (东南大学), Junming Liu, Yirong Chen, Pinlong Cai, Botian Shi, Ding Wang (通讯), Hongsong Wang (通讯)
- **机构**：东南大学 / 上海人工智能实验室
- **发布时间**：2026-07-31
- **会议/期刊**：AAAI 2027 / COLM 2026 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29032) | [PDF](https://arxiv.org/pdf/2607.29032)
- **代码**：[GitHub](https://github.com/Haodong-Lei-Ray/TransMem)

## 摘要

### 英文摘要
Large language model (LLM) agents increasingly operate over long interaction histories, where effective reasoning requires identifying and exploiting task-relevant evidence distributed across past observations and actions. However, useful information encoded in previously computed representations is often underutilized during subsequent generation. We propose **TransMem**, a lightweight inference-time parametric memory module that transforms sparse historical hidden states from a frozen LLM backbone into reusable memory representations. TransMem uses a lightweight gating network to dynamically apply the latent intervention to the current hidden states, without repeatedly encoding the preceding context. To learn transferable memory utilization rather than task-specific knowledge, we introduce evidence-conditioned self-distillation. A memory-augmented student processes the full context and matches the predictive distribution of an evidence-only teacher that shares the same frozen backbone. Experiments on LoCoMo, HotpotQA, and MemoryAgentBench demonstrate consistent improvements across different model architectures and scales. TransMem yields gains of 11.58--29.25 $F_1$ on LoCoMo and 10.20--13.03 $F_1$ on HotpotQA, while improving the average MemoryAgentBench accuracy from 29.54% to 40.00%.

### 中文翻译
大语言模型（LLM）智能体越来越多地在长交互历史中运行，有效的推理需要识别和利用分布在过去观察和行动中的任务相关证据。然而，在先前计算中编码的有用信息在后续生成中往往未被充分利用。我们提出 **TransMem**，一个轻量级推理时参数化记忆模块，将冻结 LLM 骨干网络产生的稀疏历史隐藏状态转换为可复用的记忆表示。TransMem 使用一个轻量级门控网络动态地将潜在干预应用于当前隐藏状态，无需重复编码前文内容。为了学习可迁移的记忆利用能力而非任务特定知识，我们引入了**证据条件自蒸馏**：记忆增强的学生模型处理完整长上下文，并匹配一个共享相同冻结骨干网络的"仅证据"教师模型的预测分布。在 LoCoMo、HotpotQA 和 MemoryAgentBench 上的实验表明，该方法在不同模型架构和规模上均取得了一致改进。

## 1. 解决什么问题？

### 背景
LLM 在处理长文本时，常规做法是扩大上下文窗口。但窗口再大，模型在"信息在上下文里但离生成位置很远"时，仍然会丢失关键信息——因为 Transformer 的注意力天然偏向近处 token（位置偏差）。现有的外部记忆方法（如 RAG、MemGPT、Mem0）通过检索将历史信息显式放回上下文，但检索过程本身有信息丢失和噪声，且每次检索都增加计算开销。

### 问题是什么
**核心问题**：LLM 在生成长文本答案时，已经计算过的隐藏状态（hidden states）中其实包含了大量有用的上下文信息，但这些信息没有被充分利用。

具体来说，有两个观察：
1. **隐藏状态天然聚合信息**：因果 Transformer 的每个隐藏状态都编码了它之前所有 token 的压缩信息——所以靠近文本末尾的隐藏状态可以看作整个前文的"紧凑表示"。
2. **这些表示是位置敏感的**：不同位置的隐藏状态保留不同部分的信息——近处的信息保留更多，远处的信息被压缩或丢失。

所以问题就是：**如何从已有的、稀疏的、位置敏感的隐藏状态中，提取出对当前查询真正有用的信息，注入到生成过程中？** 而不需要重新编码整个上下文，也不需要引入外部检索。

## 2. 用了什么方法？

### 核心思想
TransMem 的核心思想很简单：**LLM 在预填充阶段已经计算了长文本的每个 token 的隐藏状态，我们不需要重新处理这些信息——只需要从中挑出几个关键位置的状态，用一个小型网络把它们转化为"记忆偏移量"，加到当前生成的隐藏状态上**。

这样，计算开销与上下文长度无关，只与挑选的记忆位置数量有关。

### 方法架构

![[2607.29032_main.png|800]]

> **图1：TransMem 整体架构**。(a) 推理时，TransMem 将选定的历史 hidden states 转换为记忆偏移量，通过门控网络动态注入到当前推理中。(b) 证据条件自蒸馏训练框架：学生模型（带 TransMem）接收完整长上下文，教师模型（共享相同冻结骨干）只接收关键证据和问题，学生通过 KL 散度匹配教师分布。

**架构详解**：

1. **记忆状态提取**：将长上下文 $C$ 划分为 $B$ 个片段（segment），取每个片段的最后一个 hidden state 作为记忆特征 $H_M = \{h^K_n, h^K_{2n}, ..., h^K_L\}$，其中 $n = L/B$。默认 $B=4$，所以只用 4 个 hidden state 作为记忆。

2. **记忆转换**：将 $H_M$ 和当前生成的答案部分 $H_A$ 一起输入一个小型 Transformer 块 $f^K_m$ 生成记忆特征 $h_m$，再通过线性投影 $W^K_\Delta$ 得到记忆偏移量 $\Delta h_m$。

3. **门控机制**：用可学习的门控网络 $f^K_g$ 计算缩放因子 $g_m = 2 \cdot \sigma(W_g h_m/\tau)$，控制记忆偏移量对当前隐藏状态的影响强度：
   $$\hat{h}^K_t = h^K_t + g_m \odot \Delta h_m$$

4. **稀疏注入**：TransMem **只在答案生成阶段工作**（不是预填充阶段），且只注入到骨干网络的**最后 4 层**——这进一步降低了计算开销，且计算开销与上下文长度无关。

### 关键创新
1. **从稀疏 hidden states 中提取记忆** — 不依赖外部检索或显式记忆存储，直接复用已计算的隐藏状态。每个上下文只需 4-5 个状态即可作为有效记忆表示，计算开销恒定的关键设计。

2. **证据条件自蒸馏（ECSD）训练** — 核心创新。教师模型只接收"证据+问题"，学生模型接收完整上下文。训练目标是让学生分布匹配教师分布（forward KL）。这样 TransMem 学会的不是记忆特定知识，而是**从噪声中提取有用证据的能力**——这是可迁移的。

3. **门控注入 + 层间分工** — 不同层的门控值表现出一致的"放大→抑制"模式（浅层放大记忆更新，深层抑制），且这种模式跨数据集稳定。说明门控网络学会了层特定的校正策略，而不是简单地开关记忆。

### 数学公式（Markdown LaTeX）

**记忆偏移生成**：
$$h_m = f^K_m(H_M, h^A_{1:t})$$
$$\Delta h = W^K_\Delta \cdot h_m$$

**门控缩放**：
$$g_m = 2 \cdot \sigma\left(\frac{W_g h_m}{\tau}\right)$$

**最终注入**：
$$\hat{h}^K_t = h^K_t + g_m \odot \Delta h_m$$
$$h^{K+1}_t = f^{K+1}_\theta(\hat{h}^K_t)$$

**训练目标（forward KL 散度）**：
$$\mathcal{L}_{SD} = \frac{1}{|A|} \sum_{i=1}^{|A|} \text{KL}\left(p_T(\cdot|A_{<i}, E, Q) \parallel p_S(\cdot|A_{<i}, C)\right)$$

## 3. 实验怎么设计的？

### 数据集
| 数据集 | 规模 | 特点 |
|--------|------|------|
| **HotpotQA** | 训练集用于训练 TransMem | 多跳问答，评估一般推理能力 |
| **LoCoMo** | 平均 16K tokens/样本 | 评估长上下文记忆效果，含 841 单跳 + 282 多跳 + 96 开放域 + 321 时间推理 |
| **MemoryAgentBench** | 超长上下文（>256K tokens） | 评估极端长上下文下的记忆利用 |

### 基线方法
**外部记忆方法**：BM25 RAG、LLMLingua-2（上下文压缩）、MemoryBank、Memory-R1-GRPO、TriMem
**参数化记忆方法**：Context2LoRA、MemGen、MLP Memory、$\delta$-Mem

### 评估指标
- **EM/F1**：HotpotQA 上的精确匹配和 F1
- **LoCoMo F1**：按问题类型分（多跳、时间、开放域、单跳）
- **MemoryAgentBench 准确率**：5 个子任务平均

### 主要结果

**LoCoMo 结果（F1）**：

| 方法 | 平均 | 多跳(MH) | 时间(TP) | 开放域(OD) | 单跳(SH) |
|------|------|----------|----------|-----------|----------|
| Qwen3-4B (基线) | 42.76 | 37.44 | 33.56 | 14.96 | 51.24 |
| **+TransMem** | **54.11** | **52.04** | **45.62** | 20.64 | **61.87** |
| Llama3.1-8B (基线) | 38.64 | 32.38 | 31.35 | 12.46 | 47.52 |
| **+TransMem** | **51.64** | **49.62** | **42.89** | **19.23** | **59.60** |

**HotpotQA 结果**：
- Qwen3-4B + TransMem：EM 48.55 / F1 66.20（相对提升约 14%）
- Qwen2.5-14B + TransMem：EM 44.63 / F1 63.83

**MemoryAgentBench 结果**：
- TransMem 将平均准确率从 29.54% 提升到 40.00%，在所有子任务上一致提升

## 4. 消融实验与结论

### 消融设计
1. **模块消融**：去掉门控网络 / 去掉 Transformer 块，看各组件贡献
2. **注入深度**：在最后 2/4/8 层 vs 中间层注入
3. **训练目标**：SFT vs GRPO vs OPD vs ECSD（本文）
4. **门控参数化**：固定门控 vs 不同门控函数
5. **记忆分段数**：$B \in \{4,8,16,32\}$ 的推理时敏感性

### 关键结论
1. **Transformer 块是主要贡献者**，去掉后 F1 从 54.11 降到 40.79；门控网络提供额外 1 分提升，尤其对多跳推理帮助大
2. **最后 4 层注入最优**（54.11 F1），增加到 8 层反而略降（53.27），说明不是越深越好
3. **ECSD（证据条件自蒸馏）显著优于其他训练目标**：SFT 仅 48.82，GRPO 53.18，OPD 52.80，ECSD 54.11
4. 门控网络学到的**层间分工模式跨数据集稳定**——说明学到的不是数据集特定的开关，而是通用的记忆校正策略
5. **记忆分段数 $B$ 在 4-32 范围内几乎不敏感**——说明 TransMem 对分段粒度的选择不脆弱

## 5. 借鉴价值

### 对该领域的贡献
1. **提出"从隐藏状态中提取记忆"的新范式**：不同于外部检索（RAG）和参数化记忆（MLP Memory），TransMem 直接复用已计算的 hidden states，在计算效率和记忆容量之间取得了更好的平衡。
2. **证据条件自蒸馏**：一种优雅的训练框架，让模型学会"从噪声中提取有用信息"，而不是记住特定知识——这使得能力可跨数据集迁移。
3. **计算开销与上下文长度无关**：这是对长上下文推理最实际的价值——无论上下文多长，TransMem 的额外开销恒定。

### 横向对比
- vs **$\delta$-Mem**：$\delta$-Mem 的计算开销随上下文长度线性增长，TransMem 恒定。后者在 10K 上下文时已经比 $\delta$-Mem 更高效，差距随长度增大更明显。
- vs **MLP Memory**：MLP Memory 只在最后一层注入，TransMem 在最后 4 层逐层注入，更精细。实验表明 TransMem 在 LoCoMo 上显著优于 MLP Memory。
- vs **MemGen / Context2LoRA**：这些方法需要额外的编码器或适配器，TransMem 更轻量且不改变骨干网络权重。

### 局限性
1. **训练依赖 HotpotQA 数据集**：虽然跨数据集迁移效果好，但训练数据仍然需要"问题-证据-答案"三元组，这限制了在没有此类数据的长上下文场景下的应用。
2. **记忆容量受限于分段数**：$B=4$ 时只有 4 个记忆状态，虽然高效但可能丢失细粒度信息。对于需要精确记住细节的任务可能不够。
3. **仅在 LLM 的最后几层注入**：虽然实验表明最后 4 层最优，但这也意味着 TransMem 无法影响底层特征提取，可能限制了其表达能力的上限。

## 我的评价

**8.8/10** — 一篇思路清晰、方法优雅的长上下文记忆工作。核心洞察（hidden states 已包含信息，只需提取而非重新计算）简单有力，证据条件自蒸馏训练框架设计巧妙，实验充分且跨模型架构验证了泛化性。对 LLM 智能体的长期记忆和推理效率优化有直接参考价值。

## 相关论文
- [[delta-Mem|$\delta$-Mem]] — 使用异质 delta 网络将长上下文能力注入逐层表示，计算开销与上下文长度线性增长
- [[MLP Memory]] — 将最后一层特征映射为潜在分布注入长上下文推理能力
- [[MemGen]] — 参数化记忆的另一种方法，使用额外编码器
- [[Mem0]] — 动态记忆状态合并，基于外部检索的记忆系统

## 外部资源
- [arXiv: 2607.29032](https://arxiv.org/abs/2607.29032)
- [GitHub (代码)](https://github.com/Haodong-Lei-Ray/TransMem)
- [LoCoMo 基准](https://arxiv.org/abs/2501.04318)
- [MemoryAgentBench](https://arxiv.org/abs/2603.02692)