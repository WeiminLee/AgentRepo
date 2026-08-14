---
date: "2026-08-01"
paper_id: "arXiv:2607.28576"
title: "Sample More, Reflect Less: Self-Refine and Reflexion Lose to Repeated Sampling at Equal Token Cost, from 1.5B to 7B"
authors: "Iliya Mirzaei"
domain: "LLM"
tags:
  - 论文笔记
  - LLM
  - test-time-scaling
  - self-correction
  - self-consistency
  - budget-matched-evaluation
quality_score: "8.0/10"
created: "2026-08-01"
updated: "2026-08-01"
status: analyzed
---

# Sample More, Reflect Less: Self-Refine and Reflexion Lose to Repeated Sampling at Equal Token Cost, from 1.5B to 7B

## 基础信息
- **论文ID**：arXiv:2607.28576
- **作者**：Iliya Mirzaei
- **机构**：--
- **发布时间**：2026-07-30
- **会议/期刊**：arXiv preprint (cs.CL, cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2607.28576) | [PDF](https://arxiv.org/pdf/2607.28576)

## 摘要

### 英文摘要
Many methods promise to make a language model reason better without retraining it. The model is told to plan before it solves, to criticise and rewrite its own answer, to reflect on its mistakes, to pick the best of several attempts, or to argue with copies of itself. Nearly all of these methods also make the model write far more text than a single chain of thought, and writing more text raises accuracy by itself. So a gain over one chain of thought does not show that the method's idea is what helped.

Wang et al. (2024) made this point and reported that a simple baseline often wins once the budgets are made comparable. That baseline is to ask the same question several times and keep the answer that comes up most often. Their evidence is a set of point estimates, with no confidence intervals, no significance tests, and 100 questions per dataset.

We run the comparison again as a designed experiment: seven methods, open models of 1.5B, 3B and 7B parameters, two mathematics benchmarks, 150 questions each. We count every token a method generates, including the tokens spent on critiques, reflections, debate turns and checking, and compare each method against repeated sampling at that method's own measured cost. All 36 comparisons are paired question by question and reported with confidence intervals and a correction for testing many methods at once.

No method is reliably better than repeated sampling at equal cost in any setting. Ten are reliably worse, all of them methods in which the model inspects its own output, and every one of the 18 comparisons involving self-inspection comes out negative. The two kinds of self-inspection part company as models grow. Choosing stops hurting: Best-of-N's eight samples just counting the most common answer beats letting the model pick by 8.0 and 11.3 points at 1.5B, but only 2.0 and 1.3 at 7B, no longer distinguishable from zero. Rewriting does not recover: Self-Refine and a forced Reflexion stay 3.6 to 10.1 points below baseline at 7B.

### 中文翻译
许多方法声称能让语言模型在不重新训练的情况下更好地推理：让模型先规划再求解、批评并重写自己的答案、反思错误、从多个尝试中选出最佳答案，或与自己的副本辩论。这些方法几乎都让模型生成比单条思维链更多的文本，而生成更多文本本身就能提高准确率。因此，相对于单条思维链的增益并不能说明该方法的思想起了作用。

Wang 等人（2024）提出了这一观点并报告说，一旦预算可比，简单的基线方法往往胜出——即多次提问同一个问题并取最常见的答案。但他们的证据是一组点估计，没有置信区间、没有显著性检验，每个数据集只有 100 个问题。

我们以设计实验的方式重新做了这个比较：7 种方法、1.5B/3B/7B 的开源模型、两个数学基准、各 150 道题。我们统计了每种方法生成的每一个 token，包括花在批评、反思、辩论轮次和检查上的 token，然后将每种方法与其自身实测成本下的重复采样进行比较。全部 36 个比较都是按问题配对的，并报告了置信区间和多重比较校正。

没有任何方法在等成本下可靠地优于重复采样。有 10 个比较显著更差，全部是模型检查自己输出的方法。随着模型规模增长，两种自我检查分道扬镳：选择（Best-of-N）在 1.5B 时让模型挑选比简单计票差 8.0 和 11.3 个百分点，但到 7B 时差异缩小到 2.0 和 1.3 个百分点，不再显著。重写（Self-Refine 和强制 Reflexion）在 7B 时仍比基线低 3.6 到 10.1 个百分点。

## 1. 解决什么问题？

### 背景
近年来涌现了大量"提示技巧"（prompting techniques），号称能让 LLM 不经过微调就推理得更好。这些方法包括：让模型先写计划再解题（Plan-and-Solve）、批评并重写自己的答案（Self-Refine）、反思错误后重试（Reflexion）、抽多个样本后让模型自己选最好的（Best-of-N + self-verify）、以及多个模型副本互相辩论（Multi-Agent Debate）。

这些方法有一个共同点：它们都让模型生成**更多的文本**。单条思维链可能 300 个 token，三轮自我批评可能 1600 个 token，三个模型辩论两轮可能 2500 个 token。方法不是唯一改变的东西——**计算预算也变了**，往往是 5 到 10 倍的差异。

### 问题是什么
当一种方法使用了更多 token 时，我们无法判断效果提升是来自**方法本身的思想**（如批评、反思、辩论），还是仅仅因为**生成了更多文本**。有一个更简单的花更多 token 的方式：重复采样同一个问题多次，取最常见的答案（Self-Consistency / 多数投票）。

Wang et al. (2024) 之前提出过这个论点，但他们的证据只有**点估计**——没有置信区间、没有显著性检验、每个数据集只有 100 个问题。对于 5-10 个百分点的差异，这种样本量不足以区分信号和噪声。此外，他们的最小模型是 7B，小模型的情况未经验证。

**核心问题**：在等 token 成本下，这些复杂的提示技巧是否真的比简单的重复采样更好？此前这个问题从未被严格统计检验过。

## 2. 用了什么方法？

### 核心思想
**公平比较**：每种方法消耗了多少 token，就在同样多的 token 预算下运行 Self-Consistency（重复采样 + 多数投票），看方法是否比简单重复采样更好。而不是把方法和单条思维链（1 次调用）比较。

### 方法架构

**关键设计：成本匹配曲线**

![[figure1_forest_plot_full.png|800]]

> 图1：森林图——每种方法在等 token 成本下与 Self-Consistency 的准确率差异。虚线左侧表示方法比简单重复采样更差。彩色区间表示 Holm 校正后仍然显著，全部在左侧。

![[figure2_scale_frontier_full.png|800]]

> 图2：准确率 vs 平均每问题生成 token 数——每个方法标记在自己实测成本位置。蓝色带状区域是 Self-Consistency 的 95% 置信区间。方法只有在曲线**上方**才说明值得花这个预算。

![[figure3_model_judges_full.png|800]]

> 图3：模型做判断的代价随规模变化——在相同样本上，计票（counting）vs 模型评判（judging）。虚线以下表示计票更好。

### 关键创新

1. **精确的成本匹配** — 不是给所有方法一个共同的 token 上限，而是测量每种方法**实际消耗的 token**，然后在 Self-Consistency 曲线插值到该成本点进行比较。这比 Wang et al. (2024) 的共享上限方法更精确。

2. **高效构建完整基线曲线** — 每个问题生成 K=16 条独立思维链的池子，然后通过不放回随机子采样来评估任意 N 下的 Self-Consistency。这避免了为每个 N 单独生成新样本，200 次子采样平均得到稳定估计。

3. **Best-of-N 的干净隔离实验** — 把 Best-of-N 的 8 个样本**固定下来**，然后比较两种最终选择方式：①让模型自己选最佳的；②简单计票取多数。样本、token、模型完全一样，唯一区别是最终选择方式。这是论文最干净的因果证据。

4. **严格的统计设计** — 配对 bootstrap（按问题重采样，10000 次）、Holm-Bonferroni 多重比较校正、明确报告效应量和可检测的最小差异（约 5-6 个百分点）。

### 数学公式

**配对差异的置信区间（bootstrap）**：
$$\Delta = \text{Accuracy}_{\text{method}} - \text{Accuracy}_{\text{SC@cost(c)}}$$

**Holm-Bonferroni 校正**：对每个 setting 内的 7 个方法，将 p 值排序 $p_{(1)} \le p_{(2)} \le \dots \le p_{(7)}$，然后按顺序比较 $p_{(k)} \le \frac{\alpha}{7-k+1}$。

**Self-Consistency 基线插值**：对于实测成本 $c$，找到 $N$ 值使得均值成本 $\text{cost}(N) \le c < \text{cost}(N+1)$，然后线性插值：
$$\text{Acc}_{\text{SC}}(c) = \text{Acc}(N) + \frac{c - \text{cost}(N)}{\text{cost}(N+1) - \text{cost}(N)} \cdot (\text{Acc}(N+1) - \text{Acc}(N))$$

## 3. 实验怎么设计的？

### 数据集
- **GSM8K**：小学应用题，单整数答案。从 1319 个测试题中抽取 150 个。
- **MATH-500**：竞赛数学子集，答案如 $\left(3,\frac{\pi}{2}\right)$ 等公式。从 500 题中抽取 150 个。
- 比 Wang et al. (2024) 的 100 题多 50%，两种样本用固定种子一次抽取，所有方法共用。

### 基线方法

| 方法 | 配置 | 每问题调用次数 |
|------|------|---------------|
| Chain-of-Thought | greedy, 1 sample | 1 |
| Plan-and-Solve | greedy, 1 sample | 1 |
| Self-Refine | R=3 轮批评/修改 | 7 |
| Reflexion (原始) | R=3, 早停 | 1-10 |
| Reflexion (强制) | R=3, 无早停 | 7 |
| Best-of-N + self-verify | N=8, 模型选 | 9 |
| Multi-Agent Debate | A=3 agent, R=2 轮 | 9 |
| **Self-Consistency (基线)** | K=16 池, 子采样 | 1-16 |

**重要**：所有方法都不被告知正确答案（避免答案泄露，遵循 Huang et al. 2024 的建议）。

### 评估指标
- **准确率（Accuracy）**：每问题正确/错误
- **生成 token 数（Generated Tokens）**：方法所有调用的 completion token 总和
- **配对差异（Paired Difference）**：同一问题上的方法 vs 基线差异（bootstrap 95% CI + Holm 校正 p 值）

### 主要结果

**核心结论**：36 个比较中，**0 个显著优于** Self-Consistency，**10 个显著更差**，全部是涉及自我检查的方法。

**10 个显著更差的比较**：
| 方法 | Setting | 差异 (pp) | 95% CI |
|------|---------|----------|--------|
| Best-of-N | 1.5B/GSM8K | -7.7 | [-13.3, -2.2] |
| Best-of-N | 1.5B/MATH-500 | -8.1 | [-14.2, -2.1] |
| Reflexion (强制) | 1.5B/MATH-500 | -9.0 | [-15.3, -2.7] |
| Reflexion (强制) | 3B/GSM8K | -5.3 | [-9.6, -1.3] |
| Self-Refine | 3B/GSM8K | -4.7 | [-8.5, -1.3] |
| Best-of-N | 3B/MATH-500 | -14.1 | [-20.0, -8.4] |
| Reflexion (强制) | 7B/GSM8K | -5.5 | [-10.2, -1.2] |
| Self-Refine | 7B/GSM8K | -3.6 | [-6.9, -0.9] |
| Reflexion (强制) | 7B/MATH-500 | -10.1 | [-15.0, -5.7] |
| Self-Refine | 7B/MATH-500 | -6.3 | [-11.1, -2.0] |

**所有 18 个涉及自我检查的比较全部为负值**，而无需自我检查的方法则落在基线上（14/20 为负，不显著）。

**Best-of-N 的隔离实验（最干净的结果）**：在相同 8 个样本上，计票 vs 模型选择：

| Setting | 模型选 | 计票 | 差异 | 95% CI | p |
|---------|-------|------|-----|--------|---|
| 1.5B/GSM8K | 71.3% | 79.3% | -8.0 pp | [-13.3, -3.3] | 0.001 |
| 1.5B/MATH-500 | 46.7% | 58.0% | -11.3 pp | [-17.3, -6.0] | <0.001 |
| 3B/GSM8K | 84.0% | 89.3% | -5.3 pp | [-10.7, -0.7] | 0.038 |
| 3B/MATH-500 | 52.0% | 69.3% | -17.3 pp | [-24.0, -11.3] | <0.001 |
| 7B/GSM8K | 90.7% | 92.7% | -2.0 pp | [-5.3, +0.7] | 0.241 |
| 7B/MATH-500 | 71.3% | 72.7% | -1.3 pp | [-4.7, +2.0] | 0.538 |

**计票在所有 setting 都赢**，但差距随模型增大而缩小。7B 时不再显著，即模型选择与计票持平。

## 4. 消融实验与结论

### 消融设计

论文没有传统的消融实验（拿掉组件），但有几个关键的诊断性分析：

**1. 温度效应检验**：greedy CoT (温度 0) vs SC@1 (温度 0.7)。6 个比较中 5 个不显著，温度不是主要混淆因素。

**2. Reflexion 实际触发率**：

| Setting | 立即停止 | 平均使用轮次 (最多 3) |
|---------|---------|-------------------|
| 1.5B/GSM8K | 100% | 0.00 |
| 1.5B/MATH-500 | 100% | 0.00 |
| 3B/GSM8K | 77% | 0.60 |
| 3B/MATH-500 | 31% | 1.82 |

在 1.5B 上 Reflexion 的自我评估**从未触发过**——模型每次都说自己是对的，方法静默退化为单条思维链。这是论文的一个重要发现：自适应方法可以"无声地停止运行"。

**3. 难度分层分析**：MATH-500 按难度分 5 级，发现自我检查方法在难题上损失更大。

**4. 输入 token 敏感性**：重新计算包含输入 token 的总成本，Best-of-N 的劣势进一步扩大（因为验证步骤需要重新读取 8 个完整解决方案）。

### 关键结论

1. **花更多 token 本身就能提高准确率**，这与方法的思想无关。简单重复采样+多数投票是一个极其强大的基线。

2. **自我检查是问题所在，不是额外计算**。Best-of-N 的隔离实验是最干净的证据：相同的样本、相同的 token，只是最终选择方式不同，计票总是优于模型自己选。

3. **两种自我检查随规模分道扬镳**：
   - **选择（Choosing）**：Best-of-N 让模型选最佳——在小模型上很差，随模型增大差距缩小，7B 时与计票持平。
   - **重写（Rewriting）**：Self-Refine 和强制 Reflexion——即使在 7B 上仍然显著更差。

4. **差距缩小的原因**：模型越来越大时，模型的选择越来越与多数票一致，而不是模型成为更好的评判者。不一致的题目中，模型仍然通常是错的。

5. **自适应方法可以无声退化**：Reflexion 在 1.5B 上从未触发重试，却因为"便宜"而表现良好。评估自适应方法时**必须报告自适应部分实际触发的频率**。

## 5. 借鉴价值

### 对该领域的贡献

- 对 Wang et al. (2024) "Token Economies" 论点的**严格统计验证**——证明了该结论在置信区间和显著性检验下仍然成立
- 将预算匹配比较**扩展到小模型（1.5B、3B）** 和 7B
- 通过 Best-of-N 的隔离实验**干净地分离了"额外计算"和"自我检查"的影响**
- 发现了 Reflexion 在小模型上**无声退化为单条思维链**的问题
- 提供了完整的开源代码、prompt 和全部 19,200 个生成结果，**使结果可审计**

### 横向对比

| 维度 | 本文 | Wang et al. (2024) | Huang et al. (2024) |
|------|------|-------------------|-------------------|
| 统计检验 | ✅ 配对 bootstrap + Holm 校正 | ❌ 仅点估计 | ❌ 控制信息而非预算 |
| 成本匹配 | 精确到每种方法的实测成本 | 共享上限 | N/A |
| 模型范围 | 1.5B→7B | 7B→70B | 各种大小 |
| 开源 | ✅ 完整代码+数据 | ❌ | ❌ |
| 纯净隔离 | ✅ Best-of-N 样本固定 | ❌ | ❌ |

与 Zhang et al. (2025) 的训练验证器对比：本文发现未经训练的模型自验证不如计票，而 Zhang 发现**训练过**的验证器在 7B 时优于计票。两者结合说明：**有价值的是训练过程，而不是验证本身**。

### 局限性

1. **模型规模限制**：成本匹配比较只覆盖 1.5B 和 3B，Best-of-N 扩展到了 7B。更大模型（如 70B+）的情况未测试，在 7B 时差距已经缩小到与零无区别。

2. **任务领域限制**：仅限于数学推理（可自动检查答案的封闭式问题）。Self-Refine 本是为开放式生成设计的，在开放任务上可能不同。

3. **量化精度**：8-bit 量化，虽然接近全精度但不能完全排除交互影响。

4. **单次实现**：每种方法只有一种实现/prompt 措辞，不同措辞可能改变结果。

5. **固定超参数**：轮数、agent 数量等固定而非调优，调优可能会提高每种方法的准确率，但会引入答案泄露。

6. **仅统计问题方差**：bootstrap 重采样的是问题而不是随机种子，因此对涉及随机性的方法（采样基线、Best-of-N、辩论）的置信区间是下界。

## 我的评价

**8.0/10** — 这是一篇高质量的反向验证论文，以严谨的统计方法澄清了一个重要但此前未被严格检验的问题。虽然核心论点来自 Wang et al. (2024)，但本文通过精心的实验设计、统计分析和干净的隔离实验，将该论点推进到了"不能只靠断言"的阶段。Best-of-N 的固定样本比较尤其优雅。最大的价值在于提醒社区：**花更多 token 的方法需要证明其思想比简单重复采样更有价值**。局限在于规模范围（1.5B-7B）和单一任务领域（数学），但论文对这些局限非常坦诚。

## 相关论文
- [[Wang et al. 2024 Token Economies|Token Economies]] — 本文复现和扩展的原始工作
- [[Huang et al. 2024 Self-Correct|Large Language Models Cannot Self-Correct Reasoning]] — 控制信息可用性，与本文互补
- [[Zhang et al. 2025 Self-Verify|Self-Verify: Can a Model Verify Its Own Reasoning?]] — 训练过的验证器在 7B 时优于计票，与本文结果一致
- [[Kamoi et al. 2024 Self-Correction Survey|Self-Correction is More Than a Surface-Level Fix]] — 自我纠正相关文献综述
- [[Miller et al. 2024 Error Bars|Error Bars: What They Are and Why They Matter in LLM Evaluation]] — 统计评估方法建议

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.28576)
- [PDF](https://arxiv.org/pdf/2607.28576)
