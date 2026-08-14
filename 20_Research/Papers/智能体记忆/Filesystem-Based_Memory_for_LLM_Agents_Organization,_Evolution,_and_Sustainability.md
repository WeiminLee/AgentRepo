---
date: "2026-07-31"
paper_id: "2607.26637"
title: "Filesystem-Based Memory for LLM Agents: Organization, Evolution, and Sustainability"
authors: "Sizhe Zhou, Sheldon Yu, Hui Wei, Junda Wu, Siru Ouyang, Yizhu Jiao, Shijia Pan, Julian McAuley, Yu Zhang, Tong Yu, Jiawei Han"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Filesystem-Memory
  - Memory-Organization
  - Skill-Extraction
  - Empirical-Study
quality_score: "7.8/10"
related_papers: []
created: "2026-07-31"
updated: "2026-07-31"
status: analyzed
---

# Filesystem-Based Memory for LLM Agents: Organization, Evolution, and Sustainability

## 基础信息
- **论文ID**：2607.26637
- **作者**：Sizhe Zhou, Sheldon Yu, Hui Wei, Junda Wu, Siru Ouyang, Yizhu Jiao, Shijia Pan, Julian McAuley, Yu Zhang, Tong Yu, Jiawei Han
- **机构**：--（含 UCSD、UIUC 等学者）
- **发布时间**：2026-07-29
- **会议/期刊**：--
- **链接**：[arXiv](https://arxiv.org/abs/2607.26637) | [PDF](https://arxiv.org/pdf/2607.26637)

## 摘要

### 英文摘要
Deployed LLM agents increasingly keep their long-term memory as a filesystem: a directory tree of markdown files that the agent itself reads, writes, and reorganizes through generic file tools. Yet research has largely passed over this medium. We present the first systematic exploration of filesystem-based memory for LLM agents. We formalize the setting as three roles around one memory filesystem: a management agent organizes incoming content, a search agent answers queries, and an execution agent supplies task trajectories distilled into skills. Across long-conversation benchmarks and embodied tasks, we vary memory shape, stream scale, tool harness, and agent strengths, tracking answer quality, cost, and store health. What organization reliably buys is search economy: organized stores roughly halve retrieval cost where material is large. Today's agents, however, fall short of the default's promise: organization erodes for all but the strongest management agent, and no agent converts organization into better answers. Changing the tool set alone reshapes the store as strongly as swapping the model.

### 中文翻译
越来越多的 LLM agent 把长期记忆存在文件系统里——一个由 markdown 文件组成的目录树，agent 自己通过通用文件工具来读写和重组。但学术界几乎没研究过这种默认做法。本文首次系统性地探索了文件系统记忆。三个角色围绕一个记忆文件系统：管理 agent 整合和整理内容，搜索 agent 回答查询，执行 agent 提供任务轨迹并蒸馏为技能。实验发现：组织带来的可靠收益是**搜索经济性**——材料量大时，有组织的存储大约能把检索成本减半。但今天的 agent 远未兑现这个默认方案的潜力：只有最强的管理 agent 能维持组织质量，而且**没有任何 agent 能把"组织"本身转化为更好的答案**。此外，改变工具集对存储结构的重塑力度和换模型一样大。

## 1. 解决什么问题？

### 背景
很多实际部署的 agent 系统（如 Claude Code、Cline 等）直接把长期记忆存成文件系统——就是一堆 markdown 文件。这是工程上的"默认做法"，但没有人系统研究过这到底好不好。

### 问题是什么
文件系统记忆有两个默认假设从未被验证过：
1. agent 能随着记忆增长、冲突、过时，持续保持记忆的**组织质量**
2. 这种组织本身**能转化为更好的答案**

本文就是要回答：文件系统记忆到底行不行？在什么条件下行？

## 2. 用了什么方法？

### 核心思想
不做新方法，而是做一个**系统性的实证研究**，把文件系统记忆作为一个设计空间来探索，而不是一个默认假设。

### 方法架构
三个角色共享一个记忆文件系统：

- **管理 agent**：负责整合和整理新内容，维持目录结构
- **搜索 agent**：回答查询，带引用来源
- **执行 agent**：执行任务，产出的轨迹被蒸馏为"技能"存入同一文件系统

实验变量：
- 记忆形状（agent 自组织的层级 vs 原始转储 vs 分块检索）
- 流规模（记忆量从小到大的增长）
- 工具 harness（沙盒 shell vs 记忆工具函数 vs 不同搜索工具）
- 管理和搜索 agent 的能力等级

## 3. 实验怎么设计的？

### 数据集
- 长对话 benchmark
- Embodied task（具身任务）

### 评估指标
- 答案质量
- 检索成本（token 消耗）
- 存储健康度（组织质量随时间的退化程度）

### 主要结果
- **组织唯一确定的收益是搜索经济性**：材料量大时，有组织的存储检索成本约减半
- **组织质量会退化**：除最强管理 agent 外，所有 agent 的组织质量随时间下降
- **组织 ≠ 更好答案**：没有任何 agent 能把组织本身转化为更好的答案质量
- **工具集的影响 ≈ 换模型**：改变工具集对存储结构的重塑力度和换模型一样大

## 4. 消融实验与结论

### 关键结论
- 最强的管理 agent（最强的 LLM 骨架）能维持组织质量，但弱的管理 agent 组织会持续恶化
- 工具集的选择（如搜索工具、文件操作 API）对记忆结构的影响不亚于模型选择
- 文件系统记忆的"默认假设"在大规模、长周期场景下不成立

## 5. 借鉴价值

### 对该领域的贡献
- **首次系统实证研究文件系统记忆** — 把"默认做法"变成了"可研究的设计空间"
- 揭示了"组织 ≠ 更好答案"这个反直觉发现，对工程实践有直接指导意义
- 三个角色的形式化框架可以用于后续的文件系统记忆研究

### 横向对比
- 相比 **MemCon**：MemCon 提供自适应管理策略，恰好可以解决本文发现的"组织会退化"问题
- 相比 **Living-Harness**：Living-Harness 用情景记忆+状态图进化，本文用文件系统进化——两种不同的进化载体

### 局限性
- 纯实证研究，没有提出新方法来解决发现的问题
- "组织为什么不能转化为更好答案"的根本原因未深入分析

## 我的评价

**7.8/10** — 一篇诚实的实证研究。发现"组织 ≠ 更好答案"和"组织会退化"这两点对工程实践有价值。但本身不提供解决方案，需要结合 MemCon 或 Living-Harness 等方法来填补。

## 相关论文
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|MemCon]] — 自适应记忆管理策略，恰好解决"组织会退化"的问题
- [[Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]] — 另一种进化记忆的载体

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.26637)
- [PDF](https://arxiv.org/pdf/2607.26637)