---
date: "2026-08-04"
paper_id: "2608.01672"
title: "Learning What to Remember: Test-Time Training via Context Distillation"
authors: "Zixuan Wang, Xingyu Dang, Rui-Jie Zhu, Zixin Wen, Hengyu Fu, Wenhao Chai, Jason D. Lee"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 记忆注入
  - 测试时训练
  - 上下文蒸馏
quality_score: "8.5/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# Learning What to Remember: Test-Time Training via Context Distillation

## 基础信息
- **论文ID**：arXiv:2608.01672
- **作者**：Zixuan Wang, Xingyu Dang, Rui-Jie Zhu, Zixin Wen, Hengyu Fu, Wenhao Chai, Jason D. Lee
- **机构**：Princeton University, UC Berkeley, UC Santa Cruz, Carnegie Mellon University
- **发布时间**：2026-08-03
- **会议/期刊**：cs.CL / cs.AI / cs.LG
- **链接**：[arXiv](https://arxiv.org/abs/2608.01672) | [PDF](https://arxiv.org/pdf/2608.01672) | [Code](https://github.com/dangxingyu/ttcd)
- **代码链接**：[GitHub](https://github.com/dangxingyu/ttcd)

## 摘要

### 英文摘要
Effective long-context modeling is not merely about retaining more of the past, but about preserving the information that may prove relevant later. Test-time training (TTT) is an appealing approach that performs online parameter updates for long-context modeling, yet existing TTT methods only optimize either reconstruction or online adaptation objectives without considering the future utility of retained information. In this work, we propose Test-Time Context Distillation (TTCD), a TTT framework that introduces a self-supervised objective for allocating limited memory capacity for future use. Specifically, TTCD uses a long-window teacher to supervise the fast weights of a short-window student, where the hidden-state discrepancy between them offers a dense, self-supervised signal guiding the model to memorize the contextual information crucial for future token predictions. We focus on an in-place variant: In-Place TTCD (IP-TTCD), which uses the existing MLP parameters as the fast weights. Experiments on long-context language modeling tasks show IP-TTCD consistently outperforms DeltaNet, Gated DeltaNet, sliding-window attention, and TTT when pre-trained from scratch. Furthermore, IP-TTCD allows pre-trained transformer models to adapt their parameters during inference through continual pre-training, gaining long-context capabilities with only a lightweight architectural augmentation. Our results position TTCD as a step toward architectural continual learning.

### 中文翻译
有效的长上下文建模不仅仅是保留更多的历史信息，而是保存那些**未来可能相关的信息**。测试时训练（TTT）通过在推理时进行在线参数更新来实现长上下文建模，但现有 TTT 方法只优化重建或在线适应目标，没有考虑保留信息的未来效用。本文提出**测试时上下文蒸馏（TTCD）**，一个引入自监督目标来分配有限记忆容量的 TTT 框架。具体来说，TTCD 使用长窗口教师模型来监督短窗口学生模型的快速权重，两者之间的隐藏状态差异提供了密集的自监督信号，指导模型记住对未来 token 预测至关重要的上下文信息。IP-TTCD 变体使用现有 MLP 参数作为快速权重，在长上下文语言建模任务上持续优于 DeltaNet、Gated DeltaNet、滑窗注意力和 TTT。IP-TTCD 还允许预训练 transformer 模型在推理时通过持续预训练适应参数，只需轻量架构增强即可获得长上下文能力。

## 1. 解决什么问题？

### 背景
当 LLM 处理长文本（如整本书、代码库或 agent 的完整交互历史）时，把所有 token 都保留在上下文中是不可行的——计算量和内存开销随长度平方增长。所以模型必须**压缩历史**：把过去的信息压缩进一个有限容量的状态里。但压缩必然会丢失信息，核心问题变成了：**该丢掉什么，该留下什么？**

### 问题是什么
现有 TTT 方法在压缩历史时，要么试图重建所有历史信息（均匀记忆，不分轻重），要么只优化当前 token 的预测（只关注局部，不顾长远）。两者都没有显式地学习**什么信息对未来预测最有价值**。这导致模型在有限记忆容量下，可能记住了大量无关细节，却丢失了关键信息。本文要解决的问题就是：**如何设计一个自监督训练目标，让模型学会主动识别并保留对未来预测有用的信息？**

## 2. 用了什么方法？

### 核心思想
用一个**长窗口的教师模型**指导**短窗口的学生模型**——学生模型只有有限记忆容量，但可以通过比较自己与教师模型的隐藏状态差异，学习"教师比我多看到了什么，而这些信息对预测未来 token 有帮助"。这个差异就是自监督信号，告诉学生"该记住什么"。

### 方法架构

![[2608.01672_sniah2_arch_760m_4k32k_page1.png|800]]

> 图1：TTCD 架构。长窗口教师（Teacher）处理完整上下文，短窗口学生（Student）只看到部分上下文。两者的隐藏状态差异作为自监督信号，指导学生模型将有限记忆容量分配给对未来预测最有用的信息。

### 关键创新
1. **上下文蒸馏目标（Context Distillation）** — 不是直接优化重建损失或下一个 token 预测，而是通过**长窗口教师与短窗口学生的隐藏状态差异**来生成自监督信号。这个差异天然地指示了"哪些历史信息对预测未来 token 有帮助"。
2. **In-Place TTCD（IP-TTCD）** — 使用现有 MLP 参数作为"快速权重"，不需要额外参数或架构修改。这使预训练 transformer 在推理时就可以通过持续预训练适应长上下文，是一种轻量级的架构持续学习方法。
3. **数学保证** — 证明了隐藏状态差异与未来 token 预测损失之间的梯度等价关系，理论上保证自监督信号的有效性。

### 数学公式（Markdown LaTeX）

TTCD 的核心损失函数：

$$ \mathcal{L}_{\text{TTCD}} = \mathbb{E}_{x \sim \mathcal{D}} \left[ \frac{1}{T} \sum_{t=1}^{T} \left\| \mathbf{h}_t^{\text{student}} - \mathbf{h}_t^{\text{teacher}} \right\|^2 \right] $$

其中 $\mathbf{h}_t^{\text{student}}$ 是短窗口学生在位置 $t$ 的隐藏状态，$\mathbf{h}_t^{\text{teacher}}$ 是长窗口教师的隐藏状态。通过最小化这个差异，学生模型学会压缩对未来预测有用的信息。

## 3. 实验怎么设计的？

### 数据集
- **长上下文语言建模基准**：多个标准长上下文语言建模任务
- 包含从 4K 到 32K 上下文长度的设置

### 基线方法
- **DeltaNet** — 线性注意力变体，使用 delta 更新规则
- **Gated DeltaNet** — DeltaNet 的门控版本
- **Sliding-Window Attention** — 固定窗口注意力
- **TTT** — 原始测试时训练方法

### 评估指标
- **困惑度（Perplexity）** — 语言建模质量
- **预填充效率（Prefill Efficiency）** — 推理时延

### 主要结果
IP-TTCD 在 760M 和 340M 两个规模下，在所有基线方法中取得最优困惑度：

| 方法 | 困惑度(4K→32K 外推) | 预填充效率 |
|------|-------------------|-----------|
| Sliding Window | 基线 | 快 |
| DeltaNet | 中等 | 中等 |
| Gated DeltaNet | 中等 | 中等 |
| TTT | 较好 | 慢 |
| **IP-TTCD (本文)** | **最优** | **快** |

## 4. 消融实验与结论

### 消融设计
1. **窗口大小变化**：测试不同教师/学生窗口比例对效果的影响
2. **快速权重选择**：比较 MLP 参数 vs. 其他参数作为快速权重的效果
3. **预训练 vs. 后训练**：测试从零预训练 vs. 在预训练模型上后训练

### 关键结论
1. **教师窗口不需要远超学生**：适度的窗口差异已经能提供有效的自监督信号
2. **MLP 参数作为快速权重是最佳选择**：比注意力参数或层归一化参数都更有效
3. **IP-TTCD 可以在预训练模型上后训练**：只需轻量架构增强，不需要从头训练，实用性强

## 5. 借鉴价值

### 对该领域的贡献
1. 提出了**基于隐藏状态差异的自监督目标**，让模型学会主动选择"该记住什么"
2. IP-TTCD 实现了**推理时持续学习**，预训练 transformer 只需轻量增强即可获得长上下文能力
3. 为**记忆注入机制**提供了训练层面的解决方案：不是教模型如何检索，而是教模型"什么信息值得记住"

### 横向对比
与同期的 [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] 和 [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]] 相比，TTCD 从**训练目标**层面解决记忆选择问题，而非推理时决策。三者互补：TTCD 教模型"该记住什么"，RoMeRL 教"如何组织记忆"，Router-Mem 教"何时停止检索"。

### 局限性
1. 实验规模较小（760M / 340M 参数），在更大模型上效果待验证
2. 需要教师模型与学生模型共享架构，限制了跨架构迁移
3. 快速权重的更新机制在边缘设备上的计算开销可能需要进一步优化

## 我的评价

**8.5/10** — 从训练目标层面解决"该记住什么"的核心问题，与同期推理层方法形成互补。IP-TTCD 的轻量特性使其具有实际部署潜力，但大规模验证仍需更多工作。

## 相关论文
- [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] — 同样解决记忆系统问题，但从反馈覆盖角度入手
- [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]] — 从推理时记忆检索决策角度互补
- [[Structured_Memory_for_Edge_Language_Models_Persistent_Context_and_Corpus_Retrieval_via_O(1)_SSM_State_Injection|PRECOG]] — 从架构层面解决记忆注入，SSM 状态注入

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.01672)
- [GitHub](https://github.com/dangxingyu/ttcd)
- [PDF](https://arxiv.org/pdf/2608.01672)