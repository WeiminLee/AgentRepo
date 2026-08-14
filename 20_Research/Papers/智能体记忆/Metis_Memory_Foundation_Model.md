---
date: "2026-07-31"
paper_id: "2607.26760"
title: "Metis: Memory Foundation Model"
authors: "Zeyu Zhang, Ziliang Guo, Yihang Sun, Xichong Zhang, Xixuan Hao, Zehao Lin, Yang Zhang, Xiaoyan Zhao, Tong Shen, Bo Tang, Zhi-Qin John Xu, Junchi Yan, Haofen Wang, Xu Chen, Feiyu Xiong, Zhiyu Li, Tat-Seng Chua"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Native-Memory
  - Foundation-Model
  - Memory-State
  - Mid-Training
  - Gradient-Free
quality_score: "8.2/10"
related_papers: []
created: "2026-07-31"
updated: "2026-07-31"
status: analyzed
---

# Metis: Memory Foundation Model

## 基础信息
- **论文ID**：2607.26760
- **作者**：Zeyu Zhang, Ziliang Guo, Yihang Sun 等 17 位作者（含 Junchi Yan, Tat-Seng Chua）
- **机构**：--（含 SJTU、NUS 等学者）
- **发布时间**：2026-07-29
- **会议/期刊**：--
- **链接**：[arXiv](https://arxiv.org/abs/2607.26760) | [PDF](https://arxiv.org/pdf/2607.26760)

## 摘要

### 英文摘要
Agent memory is still primarily implemented through external modules, leaving the native memory capability largely unexplored. We introduce memory foundation models, which empower foundation models with native memory capabilities: a persistent and dynamically evolving memory state within the backbone, and native memory procedures that autonomously store and utilize information through model computation. We propose Metis, equipping a foundation model with a native memory state where historical information is compressed into the model and accessed through memory attention. We construct large-scale memory-specific training data and introduce multiple optimization objectives to acquire native memory procedures through mid-training. Online memory maintenance is gradient-free, requiring only a forward pass. At inference, all learned model weights remain frozen, while native memory states are autonomously transformed through standard forward computation.

### 中文翻译
当前 agent 记忆主要是外部模块实现的，**原生记忆能力几乎未被探索**。本文提出"记忆基础模型"——让基础模型拥有原生记忆：一个在模型内部持久化、动态演化的记忆状态，以及通过模型计算自主存取信息的原生记忆过程。Metis 是首个原型：在基础模型中加入原生记忆状态，历史信息被压缩进模型内部，通过记忆注意力机制访问。通过大规模记忆专用训练数据和 mid-training 获得原生记忆过程。在线记忆维护无需梯度，只需一次前向传播。推理时所有模型权重冻结，原生记忆状态通过标准前向计算自主演化。

## 1. 解决什么问题？

### 背景
现在所有 agent 记忆都是"外挂"的——向量数据库、图数据库、文件系统……这些都在模型外面。模型本身没有任何内置的记忆能力。

### 问题是什么
外挂记忆有三个问题：
1. **架构分离**：存储和推理是两套系统，数据传输有开销
2. **无法端到端优化**：记忆的存取策略无法和模型推理联合优化
3. **效率低**：每次检索都要走网络或磁盘 I/O

**核心问题**：能不能让记忆成为模型的一部分，像人脑一样"原生"地记忆？

## 2. 用了什么方法？

### 核心思想
**把记忆"内化"到基础模型内部**。不是外挂一个数据库，而是在模型里加一个"记忆状态"，让模型自己学会什么时候存、怎么存、怎么取。30 秒版本：给 LLM 装一个"内置记忆器官"，让它像人一样自然地记住东西。

### 方法架构
Metis 的核心设计：

1. **原生记忆状态（Native Memory State）**：在模型的 transformer 架构中增加一个持久化的记忆状态，历史信息被压缩进这个状态中，通过 **memory attention** 机制访问

2. **原生记忆过程（Native Memory Procedures）**：模型通过 mid-training 学会自主的存取行为——什么时候写入、写入什么、什么时候检索——不需要外部规则

3. **在线记忆维护（Online Maintenance）**：梯度无关，只需一次前向传播即可更新记忆状态。推理时所有模型权重冻结，只有记忆状态通过标准前向计算自主演化

4. **大规模记忆训练数据**：构建了专门的记忆训练数据，通过多目标优化获得记忆能力

### 关键创新
1. **"记忆基础模型"这个新范式** — 从"外挂记忆"到"原生记忆"的范式转变
2. **梯度无关的在线记忆更新** — 不需要反向传播，只需前向传播，非常适合在线场景
3. **权重冻结 + 记忆状态演化** — 推理时模型不动，只有记忆状态在变，避免了灾难性遗忘

## 3. 实验怎么设计的？

### 验证方法
- 大量实验验证了原生记忆能力的存在
- 详细分析了优势、局限性和行为特征

### 主要结果
- Metis 展示了原生记忆能力
- 在线记忆更新只需前向传播，效率高
- 发布了项目和模型权重

## 4. 借鉴价值

### 对该领域的贡献
- **范式级别的创新**：如果"原生记忆"这条路走通，整个 agent 记忆的技术栈都会改变
- 梯度无关的在线更新是一个实用的工程特性
- 权重冻结策略避免了在线学习中的灾难性遗忘问题

### 横向对比
- 相比 **MemTxn / ConsistencyGate / MemCon**：这些都是在"外挂记忆"范式内做优化，Metis 是换范式
- 相比 **Living-Harness**：Living-Harness 进化的是外部的 harness 状态，Metis 进化的是模型内部的记忆状态

### 局限性
- 需要 mid-training，不是即插即用
- 当前是原型阶段，实际效果需要更多验证
- 原生记忆状态的大小和扩展性未充分验证

## 我的评价

**8.2/10** — 方向上最有野心的论文。"原生记忆"如果走得通，确实是范式级变革。但当前是原型阶段，离实用还有距离。和今天其他精读的论文（MemTxn、MemCon、ConsistencyGate）形成很好的互补——它们优化"外挂记忆"的当前问题，Metis 探索"外挂记忆"之外的可能。

## 相关论文
- [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] — 互补：外挂记忆的治理方案
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|MemCon]] — 互补：外挂记忆的自适应管理

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.26760)
- [PDF](https://arxiv.org/pdf/2607.26760)