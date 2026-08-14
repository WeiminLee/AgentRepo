---
date: "2026-07-31"
paper_id: "2607.22962"
title: "ConsistencyGate: Preventing Memory Contamination in LLM Agents via Self-Consistency Admission Control"
authors: "Yan Zhang, Shibo Li"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Memory-Contamination
  - Self-Consistency
  - Admission-Control
  - Write-Time-Verification
  - Hallucination
quality_score: "7.8/10"
related_papers: []
created: "2026-07-31"
updated: "2026-07-31"
status: analyzed
---

# ConsistencyGate: Preventing Memory Contamination in LLM Agents via Self-Consistency Admission Control

## 基础信息
- **论文ID**：2607.22962
- **作者**：Yan Zhang, Shibo Li
- **机构**：--
- **发布时间**：2026-07-25
- **会议/期刊**：--
- **链接**：[arXiv](https://arxiv.org/abs/2607.22962) | [PDF](https://arxiv.org/pdf/2607.22962)

## 摘要

### 英文摘要
LLM agents that operate over many turns accumulate facts in an external memory store and reuse them as premises for downstream reasoning. A hallucinated fact written at one step therefore persists as a false premise for every subsequent step, a failure mode we call memory contamination. Existing memory management addresses retrieval and capacity but not write-time correctness. We propose ConsistencyGate, a write-time admission gate that, before committing a candidate fact extracted from context, queries the LLM K times for a soft support score and admits only when the average exceeds a threshold. The mechanism is model-agnostic, requires no fine-tuning, and reduces to a single forward pass in a log-probability variant. Across four LLM backbones, ConsistencyGate reduces contamination on every benchmark relative to a write-everything baseline. We release all three benchmarks together with the gate implementation.

### 中文翻译
LLM agent 在多轮交互中把事实写入外部记忆，作为后续推理的前提。一旦某一步写入了幻觉事实，它就会**永久污染**后续所有步骤——这个失败模式叫"记忆污染"。现有记忆管理只管检索和容量，不管写入正确性。ConsistencyGate 是一个写入时准入门控：在提交候选事实前，对 LLM 查询 K 次获得软支持分数，只在平均分超过阈值时才放行。该方法模型无关、无需微调、在 log-probability 变体下可缩减为单次前向传播。在 4 个 LLM 骨架上，ConsistencyGate 在所有基准上均降低了记忆污染。论文同步发布了三个评测基准和门控实现。

## 1. 解决什么问题？

### 背景
Agent 记忆系统面临一个核心风险：**一次幻觉写入，永远污染后续推理**。因为 agent 会把记忆中的事实当作"前提"来用——如果前提是假的，后面的推理全错。

### 问题是什么
现有记忆系统**在写入时不做任何验证**。agent 从对话中提取了一条"事实"（比如"用户说他的生日是 3 月 15 日"），就直接写入记忆。但这条"事实"可能是 agent 从上下文错误推断的，甚至完全是幻觉编造的。一旦写入，后续所有任务都会把这条错误当真相。

这个问题的难点在于：**写入时你无法单纯靠"有没有用"或"是不是最近的"来判断对不对**。一条错误记忆可能看起来非常合理、非常有用，但它是假的。这就是"memory contamination"（记忆污染）。

## 2. 用了什么方法？

### 核心思想
**写入前，让 LLM 自己"多投几次票"来判断这条事实是否可靠**。如果 LLM 在多次独立采样中都给这条事实高支持分，说明它很可能是对的；如果支持分波动大或偏低，说明 LLM 自己也不确定，这条事实就可能是幻觉，拒绝写入。30 秒版本：用 self-consistency 做写入门禁。

### 方法架构
ConsistencyGate 的核心流程：

1. **候选事实提取**：从 agent 的当前上下文中提取待写入的候选事实 m
2. **K 次自一致性评分**：对 LLM 查询 K 次"这条事实 m 是否被上下文 c 支持？"，每次获得一个软支持分数
3. **门控决策**：计算 K 次评分的均值，如果超过阈值 θ，放行；否则拒绝写入
4. **Log-probability 变体**：对延迟敏感场景，可用单次前向传播的 log-probability 替代多次采样，效果接近但更快

### 关键创新
1. **写入时门控** — 现有记忆系统几乎都是"写入后管理"，ConsistencyGate 是"写入前拦截"
2. **自一致性作为事实校验信号** — 不依赖外部知识库或微调，用 LLM 自身的一致性作为可靠性指标
3. **三个评测基准** — LoCoMo-Contam、MSC-Contam（真实对话注入可控污染）、MemContam（合成语料一次控制一个变量）

## 3. 实验怎么设计的？

### 数据集
- **LoCoMo-Contam**：在 LoCoMo 长期对话数据中注入单条细节污染
- **MSC-Contam**：在 MSC 多轮对话中注入污染
- **MemContam**：结构化合成语料，隔离近 oracle 上界

### 基线方法
- Write-everything（无门控，来者不拒）
- 4 个 LLM 骨架

### 评估指标
- 污染率（错误事实进入记忆的比例）
- 召回率（正确事实被保留的比例）

### 主要结果
- 在所有 benchmark 和所有 LLM 骨架上，ConsistencyGate 均降低了污染
- 成本主要集中在"隐式陈述"的事实上——这种事实在原文中没有明确写出，需要推理，LLM 容易不确定
- Log-probability 变体在大多数场景下与多次采样变体效果接近

## 4. 消融实验与结论

### 消融设计
- K 值的影响（1 次 vs 3 次 vs 5 次采样）
- 阈值 θ 的影响
- 多次采样 vs 单次 log-probability 的对比

### 关键结论
- K=3 已足够，增加到 5 收益递减
- 阈值需要根据 backbone 模型校准，没有通用最优值
- Log-probability 变体在延迟敏感场景是可行的替代方案

## 5. 借鉴价值

### 对该领域的贡献
- **定义了"记忆污染"这个失败模式**并给出了第一个系统性的解决方案
- 自一致性门控的想法简单但有效，实现成本低
- 发布了三个评测基准，填补了"记忆污染评测"的空白

### 横向对比
- 相比 **MemTxn**：MemTxn 用来源追踪（有没有原始文本支持），ConsistencyGate 用自一致性（LLM 自己觉得对不对）——两种互补的校验哲学
- 相比 **Reflexion**：Reflexion 是事后反思，ConsistencyGate 是事前拦截
- 相比 **MemCon**：MemCon 管"什么时候该忘"，ConsistencyGate 管"写入前该不该放行"

### 局限性
- 自一致性门控对"隐式事实"不够敏感——原文没明确说但可以推理出来的事实容易被误拒
- 阈值需要为每个 backbone 单独校准
- 多次采样增加延迟和成本（虽然 log-probability 变体缓解了这个问题）

## 我的评价

**7.8/10** — 简洁优雅的写入时防污染方案。自一致性作为校验信号的想法是亮点，实现成本低、无需微调。三个评测基准的发布对社区有价值。扣分点在于阈值校准问题和对隐式事实的误拒风险——这在实际使用中可能需要额外处理。

## 相关论文
- [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] — 互补：MemTxn 用来源追踪，ConsistencyGate 用自一致性
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|MemCon]] — 互补：MemCon 管自适应遗忘/整合

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.22962)
- [PDF](https://arxiv.org/pdf/2607.22962)