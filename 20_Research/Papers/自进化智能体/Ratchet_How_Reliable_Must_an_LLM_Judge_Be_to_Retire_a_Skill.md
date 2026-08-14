---
date: "2026-08-10"
paper_id: "2605.22148"
title: "Ratchet: How Reliable Must an LLM Judge Be to Retire a Skill?"
authors: "Xing Zhang, Yanwei Cui, Guanghui Wang, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill治理
  - skill退休
  - LLM judge
quality_score: "9.0/10"
related_papers:
  - "The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents"
  - "Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries"
  - "SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# Ratchet: How Reliable Must an LLM Judge Be to Retire a Skill?

## 基础信息
- **论文ID**：2605.22148
- **作者**：Xing Zhang, Yanwei Cui, Guanghui Wang, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He
- **机构**：--
- **发布时间**：2026-05-21（v1）
- **会议/期刊**：cs.AI（Artificial Intelligence）
- **链接**：[arXiv](https://arxiv.org/abs/2605.22148) | [PDF](https://arxiv.org/pdf/2605.22148)

## 摘要

### 英文摘要
A large language model (LLM) agent that writes and edits its own skill library must also decide which skills to keep, from one noisy scalar per skill. The answer is exact: a judge scoring failures as passes at rate (1 − τ) / 2 or above retires nothing, at any sample size, for eviction margin τ. Audits find that machinery is rarely built: LLM-written skills are worth percentage points against a no-skill control, human-written ones more. Unmaintained, a library enters library drift, growing until injecting a skill scores worse than injecting nothing. Ratchet repairs this: it evicts each skill on its measured contribution, caps the library at width, and constrains synthesis, lifting held-out performance. The matching non-divergence bound is finite for exactly two reasons. In reference-free domains the scalar comes from an LLM judge, whose two error directions, modelled as a binary channel, behave nothing alike. Passes scored as failures cost sample efficiency; failures scored as passes displace the eviction statistic, and no correction inside the rule recovers it.

### 中文翻译
一个能自己编写和修改 skill 库的 LLM agent，还必须决定哪些 skill 应该保留——而每个 skill 只有一个带噪声的标量评分。答案是精确的：如果一个 judge 以 (1 − τ) / 2 或更高的概率把失败判为通过，那么在任何样本量下都不会 retire 任何 skill（给定 eviction margin τ）。审计发现，很少有系统真正构建了这种机制：LLM 自己写的 skill 比无 skill 基线只高几个百分点，人工编写的 skill 表现更好。如果不加维护，skill 库会进入"库漂移"（library drift），不断膨胀直到注入新 skill 的效果还不如不注入。Ratchet 修复了这个问题：根据每个 skill 的实际贡献进行驱逐，限制 skill 库的宽度，约束合成过程。在无参考场景中，评分来自 LLM judge，其两种错误方向（通过判为失败、失败判为通过）的行为完全不同，无法用简单规则补偿。

## 1. 解决什么问题？

### 背景
Self-evolving agent 的 skill 库会不断增长——agent 每解决一个新任务，可能就提取出一个新 skill 存入库中。但 skill 库不可能无限扩大，因为：① 库越大，检索越慢，误匹配越多；② 低质量 skill 会污染 agent 的行为；③ 旧 skill 可能在新环境下失效。所以需要**退休机制**（skill retirement）。但谁来评估 skill 的价值？通常用 LLM judge 打分，但 judge 本身不可靠。

### 问题是什么
核心问题：**LLM judge 需要有多可靠，才能安全地决定 retire 一个 skill？**

Judge 的两种错误对退休机制的影响完全不同：
- 把好的 skill 判成坏的（误杀）：只是浪费样本效率，多试几次可以纠正
- 把坏的 skill 判成好的（漏判）：会破坏退休统计量，且无法用规则内的任何方法纠正

## 2. 用了什么方法？

### 核心思想
Ratchet 给出了精确的理论边界：如果 judge 把失败判为通过的概率 ≥ (1 − τ) / 2，那么在任何样本量下退休机制都会失效。基于这个边界，设计了可操作的退休机制：按 skill 的实际贡献驱逐、限制库大小、约束合成过程。

### 关键创新
1. **精确的理论边界** — 首次给出 judge 可靠性阈值与退休机制有效性的数学关系
2. **两种错误方向的非对称性** — 严格证明 judge 的两种错误方向影响完全不同
3. **Library drift 的发现与修复** — 发现 skill 库无人维护时膨胀退化的现象，提出 Ratchet 修复方案
4. **与 The Blind Curator 形成姊妹篇** — Blind Curator 发现问题，Ratchet 给出解决方案

## 3. 实验怎么设计的？

### 数据集
- MBPP+ 编程任务（hard subset）
- 自构建的 skill 库评估场景

### 基线方法
- 无 skill 基线、无退休机制（持续增长）、随机退休、简单阈值退休

### 评估指标
- Skill 贡献度、库漂移率、Judge 可靠性（两种错误率）

### 主要结果
- 无维护的 skill 库会进入 library drift：注入新 skill 效果还不如不注入
- Ratchet 的退休机制显著提升了 held-out 任务性能

## 4. 消融实验与结论

### 关键结论
1. Judge 的两种错误方向不对称——漏判比误判危害更大
2. 退休机制需要精确的 judge 可靠性阈值才能工作
3. 库容量约束和合成约束是退休机制有效的关键

## 5. 借鉴价值

### 对该领域的贡献
为 skill 退休机制提供了理论基石，揭示了 LLM judge 评估 skill 时的非对称错误模式，提出了可操作的 Ratchet 机制。

### 横向对比
与 [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] 构成完整的"问题发现 + 解决方案"姊妹篇。

### 局限性
实验集中在编程任务，理论边界在实践中需要精确估计 judge 可靠性参数。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] — 同一组作者的 sister paper
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — skill 库 drift 问题
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents]] — skill 安全

### 对比分析

| 对比维度 | Ratchet | Blind Curator | 差异分析 |
|----------|---------|--------------|----------|
| 核心问题 | judge 要多可靠才能退休？ | judge bias 如何破坏退休？ | 问题发现 vs 解决方案 |
| 方法 | 理论分析 + 修复机制 | 实证分析 + 问题诊断 | 数学 vs 实证 |
| 产出 | 精确阈值 + Ratchet 算法 | bias 发现 + 警示 | 解决方案 vs 问题发现 |

### 位置定位
- **本文在领域中的位置**：skill 治理的理论基础提供者
- **与已有论文的演进关系**：Blind Curator（发现问题）→ Ratchet（给出理论边界和修复方案）
- **后续研究方向**：将 judge 可靠性阈值扩展到更复杂的评估场景

## 我的评价

**9.0/10** — 理论扎实、实践价值高。精确的数学边界对 skill 治理系统的设计有直接指导意义。与 Blind Curator 形成完美姊妹篇。

## 相关论文
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] — 姊妹篇：问题发现
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 相关：skill 库退化
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents]] — 相关：skill 安全

## 外部资源
- [arXiv 链接](https://arxiv.org/abs/2605.22148)
- [PDF 链接](https://arxiv.org/pdf/2605.22148)