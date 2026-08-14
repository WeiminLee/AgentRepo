---
date: "2026-08-03"
paper_id: "2607.29181"
title: "SERUM: State Extraction and Refinement for User Modeling"
authors: "Andy J. Phu, James Mooney, Karin de Langis, Khanh Chi Le, Andrew Qu, Dong Y. Huang, Stephen Z. Yang, Juhyun Lee, Hyung J. Lee, Young J. Lee, Sungmin Kim, David J. Kim"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 用户建模
  - VLM标注
  - 行为模型
  - 马尔可夫模型
quality_score: "8.2/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# SERUM: State Extraction and Refinement for User Modeling

## 基础信息
- **论文ID**：2607.29181
- **作者**：Andy J. Phu, James Mooney, Karin de Langis, Khanh Chi Le, Andrew Qu, Dong Y. Huang, Stephen Z. Yang, Juhyun Lee, Hyung J. Lee, Young J. Lee, Sungmin Kim, David J. Kim
- **机构**：University of Minnesota (Minnesota NLP Group)
- **发布时间**：2026-07-31
- **会议/期刊**：COLM 2026 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29181) | [PDF](https://arxiv.org/pdf/2607.29181)
- **代码**：https://github.com/minnesotanlp/SERUM

## 摘要

### 英文摘要
Agentic assistants capable of proactive, personalized interactions require structured models of user intent and workflow. However, building these models from raw, unstructured screen activity remains an open challenge. We present SERUM, a multi-pass framework that extracts finite-state behavioral models directly from unstructured egocentric video using hierarchical VLM annotation. Processing screen recordings through a sliding window, SERUM alternates between activity-recognition and intent-inference passes, with each pass refining labels using accumulated prior context to reduce hallucination and temporal conflation seen in single-pass annotation. Synonymous states are then merged via sentence embeddings and human-calibrated thresholds into a compact, coherent taxonomy. We evaluate behavioral structure by fitting first-order Markov models over the resulting label sequences (both actions and intents) and measuring predictive accuracy against frequency baselines. Across 61 egocentric videos in four domains (coding, cooking, physical activities, and daily life), we find: (1) iterative label refinement converges to a stable state vocabulary, which we term *schematic equilibrium*, after several passes; (2) normalized Markov models achieve substantially lower perplexity and higher action predictions than frequency baselines, with the largest gains on structured tasks like coding; and (3) human annotators rate final-pass labels as accurate and meaningfully improved over first-pass labels.

### 中文翻译
能够进行主动、个性化交互的智能助手需要结构化的用户意图和工作流模型。然而，从原始非结构化屏幕活动中构建这些模型仍然是一个开放挑战。我们提出 SERUM，一个多遍（multi-pass）框架，使用层次化 VLM 标注直接从非结构化第一人称视频中提取有限状态行为模型。SERUM 通过滑动窗口处理屏幕录制，在活动识别和意图推断之间交替进行，每遍都利用累积的先前上下文来细化标签，减少单遍标注中常见的幻觉和时间混淆问题。同义状态通过句嵌入和人工校准的阈值合并成一个紧凑一致的分类型体系。我们在 61 个第一人称视频（四个领域：编程、烹饪、体育活动、日常生活）上进行评估，发现：(1) 迭代标签精炼收敛到稳定状态词汇，我们称之为**图式平衡**（schematic equilibrium）；(2) 归一化后的马尔可夫模型在预测准确率和困惑度上显著优于频率基线，在结构化任务（如编程）上收益最大；(3) 人工标注员对最终遍标签的准确率评价为 88.3%，82.8% 的情况下更偏好最终遍标签而非第一遍标签。

## 1. 解决什么问题？

### 背景
一个能主动帮助用户的智能助手，需要理解用户的行为模式——用户通常在做什么？下一步最可能做什么？比如，一个编程助手如果知道"用户刚写好测试用例，下一步大概率要跑测试"，就可以提前准备测试环境。

但问题是：我们如何从**原始屏幕录制视频**中自动提取出用户的行为模型？不需要预设分类型、不需要人工标注、不需要系统日志。

### 问题是什么
从非结构化第一人称视频中提取结构化用户行为模型有三个难点：
1. **没有预设分类体系**：不能像传统活动识别那样用固定的标签列表（如"做饭、编程、跑步"），因为用户的真实行为是开放式的
2. **VLM 幻觉和时间混淆**：让 VLM 逐帧标注时，缺乏上下文会导致标签不一致——同一活动在不同帧被标成不同名字，且相邻帧的标签可能互相混淆
3. **行为和意图的双层耦合**：用户的行为（action）和意图（intent）是相互依赖的——意图需要行为来推断，行为需要意图上下文来消歧。单独标哪一层都不够

## 2. 用了什么方法？

### 核心思想
SERUM 的核心思想非常直观：**一遍不够，那就多遍，而且交替标注"行为"和"意图"**。每一遍都利用前面所有遍积累的上下文来细化和纠正标签，直到标签词汇稳定收敛（约 8 遍后达到"图式平衡"）。然后通过语义合并把同义标签压缩，最后用一阶马尔可夫链构建用户行为模型。

![[2607.29181_fig2_final_page1.png|800]]

> **图1：SERUM 管道**。对 HVAC 维修视频的处理过程。SERUM 在活动（橙色）和意图（蓝色）标注之间交替进行。早期遍产生通用标签（如"holding drill"），后期遍产生细粒度、上下文感知的标签（如"testing HVAC repair"）。标签经过归一化后构建最终的用户模型。

### 方法架构

**多遍交替标注管道**：
1. **第 1 遍**：无条件标注行为标签（action），每帧独立
2. **第 2 遍**：基于第 1 遍的行为标签推断意图标签（intent）
3. **第 3 遍**：基于第 2 遍的意图标签精炼行为标签
4. 以此类推，交替进行，直到收敛

每遍（从第 2 遍起）接收两个上下文信号：
- **时间上下文窗口**：相邻 20 帧的 RLE（游程编码）压缩表示，提供密集局部上下文
- **遍间摘要**：从完整遍的 RLE 和先前摘要生成的压缩叙事摘要，作为"压缩情景记忆"传播全局上下文

**标签归一化（Label Normalization）**：
- 用 Sentence-BERT 计算所有标签对的余弦相似度
- 阈值 t*=0.43（通过人工校准的 F1 最大化确定）
- 平均压缩词汇量 46.0%

**输出：用户模型（User Models）**：
- 行为级和意图级各一个一阶马尔可夫链
- 每个状态是规范化的标签，边权重是观测到的转移频率
- 支持下一个状态预测

### 关键创新
1. **图式平衡（Schematic Equilibrium）** — 发现迭代 VLM 标注约 8 遍后词汇量稳定收敛，证明多遍标注不是无界发散。这为实际部署提供了明确的收敛判断标准（8 遍就够了）。

2. **交替行为-意图标注** — 不是简单地对同一帧重复标注，而是在行为识别和意图推断之间交替，利用两者相互约束的关系逐步消除歧义。这是关键设计洞察。

3. **从非结构化视频到结构化行为模型的端到端管道** — 不需要系统日志、不需要预设分类、不需要人工标注，仅依赖原始视频 + VLM 即可构建可用的用户行为模型。

## 3. 实验怎么设计的？

### 数据集
- 61 个 YouTube 第一人称视频，4 个领域：编程（19）、烹饪（15）、体育活动（12）、日常生活（15）
- 11,125 帧，15.5 小时视频
- 每帧间隔 5 秒采样
- 每遍使用 Qwen3-VL-8B-Instruct

### 评估方法
- **RQ1 收敛性**：13 个视频跑 30 遍，追踪每遍词汇量变化
- **RQ2 预测能力**：前 60% 帧训练马尔可夫模型，预测后 40%
- **RQ3 人工评估**：标注员评估最终遍标签质量
- **RQ4 消融**：标签归一化和意图遍各自贡献

### 主要结果

**词汇收敛**：原始行为词汇从 ~28 降至 ~18（第 8 遍），归一化后进一步压缩至 ~10

**下一个状态预测（归一化后）**：
| 模型 | 行为 Top-1 | 意图 Top-1 | 行为 PPL | 意图 PPL |
|------|-----------|-----------|---------|---------|
| Markov | **48.5%** | **58.2%** | **10.9** | **8.2** |
| Majority | 46.5% | 53.4% | 14.4 | 11.0 |

**按领域的归一化马尔可夫准确率**：
- 编程：行为 76.4%，意图 76.1%（结构化的任务收益最大）
- 烹饪：行为 31.8%，意图 53.8%
- 体育活动：行为 44.2%，意图 71.6%
- 日常生活：行为 33.5%，意图 30.3%

**人工评估**：最终遍标签准确率 88.3%，82.8% 更偏好最终遍 > 第一遍

## 4. 消融实验与结论
- 标签归一化带来的收益：词汇 -46%，马尔可夫预测准确率 +11%（行为）/+24.9%（意图）
- 多遍标注 vs 单遍：人工标注员显著偏好最终遍标签
- 行为-意图交替 vs 独立标注：交替标注效果更好，因为两者相互约束

## 5. 借鉴价值

### 对该领域的贡献
1. **图式平衡（Schematic Equilibrium）** 的概念发现——对任何使用 VLM 做迭代标注的工作都有参考价值
2. **从原始视频到结构化行为模型的端到端管道**，无需日志、无需标注、无需预设分类
3. **行为-意图交替标注**的设计模式，为多遍 VLM 标注提供了可复用的架构

### 横向对比
- vs **传统活动识别**（EPIC-Kitchens, Ego4D）：需要预设分类和帧级标注，SERUM 不需要
- vs **过程挖掘**（Process Mining）：需要事件日志，SERUM 从原始视频直接提取
- vs **单遍 VLM 标注**：SERUM 的多遍交替显著减少了幻觉和时间混淆

### 局限性
1. 计算开销大：12 遍 × 61 个视频 = 133,500 次 VLM 调用，实时性不足
2. 马尔可夫模型假设过于简单：一阶马尔可夫假设"下一个状态只取决于当前状态"，对复杂行为模式可能不够
3. 长短视频评估不均匀：后 40% 帧的预测任务对线性进程的视频不公平（训练和测试词汇几乎不重叠）
4. 仅在 YouTube 视频上验证，未在真实环境（如 IDE 屏幕录制、浏览器历史）中测试

## 我的评价

**8.2/10** — 这是一个有趣且实用的工作。多遍交替标注的设计优雅地解决了 VLM 标注中的幻觉和时间混淆问题，图式平衡的发现为实际部署提供了清晰的标准。对智能体的用户记忆和个性化有直接参考价值。局限在于马尔可夫模型过于简单，以及计算开销较大。

## 相关论文
- [[TransMem_Transforming_Hidden_States_into_Memory_for_Large_Language_Models|TransMem]] — 智能体记忆的另一种形式：从隐藏状态中提取长期记忆
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 自进化智能体，通过实验技能记忆指导优化方向

## 外部资源
- [arXiv: 2607.29181](https://arxiv.org/abs/2607.29181)
- [GitHub](https://github.com/minnesotanlp/SERUM)
- [Demo](https://minnesotanlp.github.io/SERUM-web/)