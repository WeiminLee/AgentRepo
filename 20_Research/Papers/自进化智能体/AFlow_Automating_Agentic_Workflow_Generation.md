---
date: "2026-07-29"
paper_id: "2410.10762"
title: "AFlow: Automating Agentic Workflow Generation"
authors: "Jiayi Zhang, Jinyu Xiang, Zhaoyang Yu, Fengwei Teng, Xiong-Hui Chen, Jiaqi Chen, Mingchen Zhuge, Xin Cheng, Sirui Hong, Jinlin Wang, Bingnan Zheng, Bang Liu, Yuyu Luo, Chenglin Wu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - L3-工作流搜索
  - Agent-设计进化
  - MCTS
  - 代码化工作流
  - AFlow
quality_score: "7.5/10"
related_papers:
  - "2408.08435"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# AFlow: Automating Agentic Workflow Generation

## 核心信息
- **论文ID**：arXiv:2410.10762
- **作者**：Jiayi Zhang, Jinyu Xiang, Zhaoyang Yu, Fengwei Teng, Xiong-Hui Chen, Jiaqi Chen, Mingchen Zhuge, Xin Cheng, Sirui Hong, Jinlin Wang, Bingnan Zheng, Bang Liu, Yuyu Luo, Chenglin Wu
- **机构**：DeepWisdom / HKUST(GZ) / Renmin University of China / Nanjing University / Fudan University / KAUST / Université de Montréal & Mila / HKUST
- **发布时间**：2024-10-14（v4: 2025-04-15）
- **会议/期刊**：ICLR 2025
- **链接**：[arXiv](https://arxiv.org/abs/2410.10762) | [PDF](https://arxiv.org/pdf/2410.10762) | [代码](https://github.com/FoundationAgents/AFlow)
- **引用**：--
- **领域**：自进化智能体 / 自动化工作流生成

## 摘要翻译

### 英文摘要
Large language models (LLMs) have demonstrated remarkable potential in solving complex tasks across diverse domains, typically by employing agentic workflows that follow detailed instructions and operational sequences. However, constructing these workflows requires significant human effort, limiting scalability and generalizability. Recent research has sought to automate the generation and optimization of these workflows, but existing methods still rely on initial manual setup and fall short of achieving fully automated and effective workflow generation. To address this challenge, we reformulate workflow optimization as a search problem over code-represented workflows, where LLM-invoking nodes are connected by edges. We introduce AFLOW, an automated framework that efficiently explores this space using Monte Carlo Tree Search, iteratively refining workflows through code modification, tree-structured experience, and execution feedback. Empirical evaluations across six benchmark datasets demonstrate AFLOW's efficacy, yielding a 5.7% average improvement over state-of-the-art baselines. Furthermore, AFLOW enables smaller models to outperform GPT-4o on specific tasks at 4.55% of its inference cost in dollars.

### 中文翻译
LLM 在各领域复杂任务上表现出色，通常依赖"智能体工作流（agentic workflow）"——一系列带详细指令的 LLM 调用序列。然而构建这些工作流需要大量人工，限制了可扩展性与可迁移性。已有自动化方法仍依赖初始的人工设定，未能实现完全自动且有效的工作流生成。为此，本文将工作流优化**重新形式化为一个在"代码表示的工作流"上的搜索问题**：其中 LLM 调用节点由"边"连接。作者提出 **AFLOW**，一个基于 **蒙特卡洛树搜索（MCTS）** 的自动化框架，通过修改代码、利用树状结构化经验与执行反馈，迭代精化工作流。在 6 个基准数据集上的实验表明，AFlow 相对 SOTA 基线平均提升 5.7%，并能让小模型在特定任务上以仅 4.55% 的推理成本超越 GPT-4o。

### 核心要点提炼
- **研究背景**：手工工作流成本高、迁移难；已有自动化方法（含 ADAS）仍受限于搜索效率。
- **研究动机**：ADAS 已证明"代码化工作流可搜索"，但其线性启发式搜索在有限迭代内难以生成高效工作流——需要更结构化的搜索算法。
- **核心方法**：将工作流建模为"LLM 调用节点 + 代码边"的图，用 MCTS 变体在代码空间迭代搜索最优工作流。
- **主要结果**：6 个基准上平均 80.3%，较手工方法 +5.7%，较 ADAS +19.5%；小模型可超越 GPT-4o。
- **研究意义**：在 L3 代码化工作流搜索路线中，将搜索算法从线性启发式升级为 MCTS，显著提升收敛速度与复杂任务表现。

## 研究背景与动机

### 领域现状
LLM 的能力释放高度依赖"智能体工作流"——预定义的多步 LLM 调用序列。这些工作流可分为：
- **通用工作流**：CoT、Self-Refine、MultiPersona Debate 等通用解题套路。
- **领域专用工作流**：代码生成、数据分析、数学求解等针对特定任务的流程。

无论是通用还是专用，工作流的设计与精化都高度依赖人工，迁移到新任务代价巨大。

### 现有方法的局限性
1. **Prompt 优化**（PromptBreeder、OPRO、DSPy）：只优化提示，工作流结构固定。
2. **超参优化**（如 DSPy 的 teleprompter）：仅在预定义参数上搜索。
3. **ADAS**：已在代码空间搜索，但使用**线性启发式搜索算法**，在有限迭代内难以在复杂任务上收敛到高效工作流。
4. **图/网络结构搜索**：表示能力强但对 LLM 不够友好，搜索效率低。

### 研究动机
ADAS 验证了"代码化工作流可被搜索"这一 L3 范式的可行性，但暴露出搜索算法的瓶颈。AFlow 的核心动机是：**用一个结构化的搜索算法（MCTS）替换 ADAS 的线性启发式搜索，以在有限迭代内更高效地发现高质量工作流。** 同时通过引入"算子（Operator）"抽象，在保持搜索空间表达力的同时提升搜索效率。

## 研究问题

### 核心研究问题
**如何在一个图灵完备的代码化工作流搜索空间中，以有限的迭代次数高效地自动发现优化的智能体工作流，并在多任务上超越手工设计与已有自动化方法？**

子问题：
1. 如何表示工作流使其既灵活可搜索又便于 LLM 操作？
2. 如何在巨大搜索空间中平衡探索与利用？
3. 如何利用执行反馈与历史经验加速搜索？

## 方法概述

### 核心思想
**将工作流形式化为"LLM 调用节点 + 代码边"的图结构，在代码空间中用 MCTS 变体迭代搜索最优工作流。** 每个树节点表示一个完整工作流；通过"软混合概率选择 + LLM 扩展 + 执行评估 + 经验回传"的循环，在树状经验结构中积累改进方向，逐步逼近最优工作流。

这是 L3 工作流搜索的进阶范式：**工作流必须以代码表示才能被搜索**（继承自 ADAS），但搜索算法从"线性启发式"升级为"MCTS"，在树状经验中显式编码"哪些修改有效"，从而显著提升样本效率。AFlow 同样隐含"核心瓶颈是评估器不是搜索算法"——它假设有可靠的数值评估函数，在此前提下用更聪明的搜索算法榨取评估信号。

### 方法框架

#### 整体架构

![[FORMULATION_page1.png|800]]

> 图：AFlow 的问题形式化。工作流被定义为一系列 LLM 调用节点 N 与连接它们的边 E；节点参数包括模型 M、提示 P、温度 τ、输出格式 F；边可用图、网络或代码表示，AFlow 选择**代码**作为主要边结构以最大化表达力。

![[MCTS_page1.png|800]]

> 图：AFlow 总体框架。搜索空间由"仅 prompt 灵活的节点 + 算子集 + 代码边"构成；AFlow 在此空间执行 MCTS 变体，循环执行：软混合概率选择 → LLM 扩展 → 执行评估 → 经验回传，直至达到最大迭代或收敛。

#### 节点（Node）
- **模型 M**：节点调用的 LLM。
- **提示 P**：输入/任务描述。
- **温度 τ**：控制输出随机性。
- **输出格式 F**：xml/json/markdown/raw。

#### 边（Edge）
- **代码表示**（AFlow 选择）：天然支持顺序、条件、循环、并行，表达力最强。
- 与图、网络表示对比：图需要 Petri net/BPMN 等扩展，网络缺乏精确控制；代码则用标准编程结构即可覆盖。

#### 算子（Operator）
为提升搜索效率，AFlow 从已有文献中提炼常见智能体操作作为预定义算子：
1. **Generate** — 生成回答
2. **Format** — 格式化输出
3. **Review & Revise** — 评审与精炼
4. **Ensemble** — 自洽性集成
5. **Test** — 代码测试
6. **Programmer** — 代码执行
7. **Custom** — 默认基础算子

> 算子是可选的：即使无预定义算子，AFlow 也能用 Custom 自主构造工作流（消融显示无算子仍达 93.1% on GSM8K）。

#### MCTS 流程

![[2410.10762_case_study_page1.png|800]]]]

> 图：AFlow 在 MATH 上的案例研究。从仅含单节点的空白模板出发，AFlow 沿最优路径逐步添加 ScEnsemble、Programmer 评审、修改 prompt 等操作，分数从 0.8591 → 0.9352，清晰展示 MCTS 在树状经验中积累改进的过程。

1. **选择（Soft Mixed Probability Selection）**：用混合概率分布从 top-k 工作流与初始工作流中选择：
   $$P_{\text{mixed}}(i) = \lambda \cdot \frac{1}{n} + (1-\lambda) \cdot \frac{\exp(\alpha \cdot (s_i - s_{\max}))}{\sum_j \exp(\alpha \cdot (s_j - s_{\max}))}$$
   其中 $\alpha=0.4$ 控制分数影响，$\lambda=0.2$ 平衡探索-利用，初始工作流被纳入选择以避免陷入局部最优。
2. **扩展（LLM-Based Expansion）**：LLM 作为优化器，基于所选工作流的经验（所有修改及其改进/失败记录）生成新 prompt 或修改代码连接，产生新工作流。
3. **评估（Execution Evaluation）**：在验证集上运行 5 次，取均值作为分数；利用推理任务的显式评估函数直接获得反馈。
4. **回传（Experience Backpropagation）**：将分数与经验更新到树中所有祖先节点，形成树状经验库。
5. **终止**：达到最大迭代（默认 20）或收敛准则。

### 数学公式（Markdown LaTeX）
工作流优化目标：

$$W^* = \arg\max_{W \in \mathcal{S}} G(W, T)$$

AFlow 的简化搜索空间：

$$\mathcal{S}_{\text{AFlow}} = \{(P_1, \ldots, P_n, E, O_1, \ldots, O_n) \mid P_i \in \mathcal{P}, E \in \mathcal{E}, O_i \in \mathcal{O}\}$$

选择策略：

$$P_{\text{mixed}}(i) = \lambda \cdot \frac{1}{n} + (1-\lambda) \cdot \frac{\exp(\alpha (s_i - s_{\max}))}{\sum_{j=1}^{n} \exp(\alpha (s_j - s_{\max}))}$$

### 关键创新

1. **MCTS 变体用于工作流搜索**：每个树节点是一个完整工作流，树状经验显式积累"哪些修改有效"，显著提升样本效率。
2. **代码化边 + 算子抽象**：代码保证表达力，算子降低搜索复杂度，二者结合兼顾灵活性与效率。
3. **成本感知的帕累托优化**：通过 token 使用追踪构建成本-性能帕累托前沿，使小模型工作流可超越大模型。

## 实验结果

### 实验目标
验证 AFlow 在多领域能否自动发现优于手工设计与已有自动化方法的工作流，并具备成本优势与迁移性。

### 数据集

| 数据集 | 任务类型 | 评估指标 |
|--------|----------|----------|
| HumanEval | 代码生成 | pass@1 |
| MBPP | 代码生成 | pass@1 |
| MATH (lv5*) | 数学 | Solve Rate |
| GSM8K | 数学 | Solve Rate |
| HotpotQA | 多跳问答 | F1 |
| DROP | 阅读理解 | F1 |

### 实验设置
- **优化器（搜索时）**：Claude-3.5-Sonnet
- **执行器（评估/测试时）**：DeepSeek-V2.5、GPT-4o-mini、Claude-3.5-Sonnet、GPT-4o
- **迭代数**：AFlow 20；ADAS 30
- **基线方法**：IO、CoT、CoT SC、MedPrompt、MultiPersona Debate、Self-Refine、ADAS
- **温度**：DeepSeek-V2.5 为 1，其余为 0

### 主要结果

#### 主实验结果（Table 1，Figure 1）

![[group_bar_page1.png|800]]

> 图：6 个基准上的性能对比。AFlow（黄色）在所有任务上均超过全部手工方法与 ADAS。

| 方法 | HumanEval | MBPP | MATH | GSM8K | HotpotQA | DROP |
|------|------------|------|------|-------|----------|------|
| IO | 87.0 | 78.5 | 35.4 | 53.4 | 64.5 | 68.1 |
| CoT | 88.6 | 78.8 | 48.8 | 60.8 | 67.9 | 67.9 |
| CoT SC | 91.6 | 78.0 | 50.4 | 64.5 | 68.9 | 68.3 |
| MedPrompt | 91.6 | 74.4 | 50.0 | 70.2 | 68.3 | 68.3 |
| MultiPersona | 89.3 | 70.2 | 46.1 | 69.8 | 68.3 | 68.3 |
| Self-Refine | 87.8 | 76.6 | 50.8 | 73.5 | 68.3 | 68.3 |
| ADAS | -- | -- | 56.2 | 83.4 | 76.6 | 80.6 |
| **AFlow (Ours)** | **94.7** | **92.7** | **90.8** | **93.5** | **82.4** | **78.5** |

> 关键发现：
> - 较手工方法平均 **+5.7%**，较 ADAS 平均 **+19.5%**。
> - 在 MATH lv5* 与 MBPP 上较 ADAS 提升约 **57%**，展现复杂任务上的强鲁棒性。
> - 6 数据集平均性能 **80.3%**。

#### 成本-性能帕累托前沿

![[pareto_front_page1.png|800]]

> 图：HumanEval 上的成本-性能帕累托前沿。AFlow 让小模型（如 GPT-4o-mini）工作流在帕累托前沿上超越 GPT-4o，且成本仅为其约 4.55%。

#### 迁移性（Table 2）
AFlow 发现的工作流在不同执行模型（GPT-4o-mini、DeepSeek-V2.5、GPT-4o、Claude-3.5-Sonnet）上均保持优势，展现强迁移性。

### 消融实验

![[ablation_study_page1.png|800]]

> 图：在 GSM8K 上对算子的消融。有算子时收敛更快、最终性能更高；无算子时 AFlow 仍达 93.1%，超过所有手工设计，并能自主发展出集成式结构，标志向全自动化迈进。

### 案例研究：GSM8K 最优工作流（Figure 5B）
AFlow 在 GSM8K 上发现的最优工作流：5 次 Custom 生成 → ScEnsemble 集成 → Programmer 验证 → 若验证通过返回代码结果，否则返回集成答案。这是典型的"生成-集成-验证"模式，但由 AFlow 自动合成。

### 结果分析
- **搜索算法升级带来巨大收益**：相比 ADAS 的线性搜索，MCTS 在复杂任务（MATH、MBPP）上提升尤为显著。
- **算子提升效率但不必需**：算子加速收敛，但 AFlow 无算子也能自主构造有效工作流。
- **成本优势显著**：小模型 + AFlow 工作流可在低成本下超越大模型。

## 深度分析

### 研究价值评估

#### 理论贡献
- **贡献 1**：将工作流优化形式化为"节点 + 代码边"图上的搜索问题，并给出 MCTS 变体的完整设计。
  - 创新点：每个树节点是一个完整工作流（而非单步），树状经验显式积累修改历史。
- **贡献 2**：提出"算子"抽象，在保持搜索空间表达力的同时显著提升搜索效率。
  - 创新点：算子可扩展，且即使无算子也能自主搜索。

#### 实际应用价值
- **应用场景 1**：为任意新任务自动生成高质量工作流，显著降低人工成本。
- **应用场景 2**：让小模型在特定任务上以极低成本超越大模型，具有显著商业价值。

#### 领域影响
- **短期**：成为 L3 工作流搜索的主流方法之一，被广泛对比。
- **中期**：与 Agent 框架结合，实现"自动设计 + 自动部署 + 成本优化"。
- **长期**：推动"工作流即代码"范式，使工作流成为可搜索、可版本化、可迁移的一等公民。

### 方法优势详解

#### 优势 1：MCTS 结构化搜索
- **描述**：树状经验显式编码"哪些修改有效"，样本效率远高于线性搜索。
- **实验验证**：在 MATH、MBPP 上较 ADAS 提升约 57%。

#### 优势 2：成本感知
- **描述**：通过 token 追踪构建帕累托前沿，实现成本-性能联合优化。
- **实验验证**：小模型工作流以 4.55% 成本超越 GPT-4o。

#### 优势 3：算子抽象可扩展
- **描述**：算子集可按任务扩展，无算子也能搜索。
- **实验验证**：无算子消融仍达 93.1%（GSM8K）。

### 局限性分析

#### 局限 1：依赖数值评估函数
- **描述**：MCTS 的评估与回传依赖显式数值指标。
- **影响**：在评估函数难定义的开放任务上难以应用。
- **可能解决方案**：引入 LLM 评审作为评估器（但引入偏差）。

#### 局限 2：算子集需人工提炼
- **描述**：算子来自已有文献，仍含人工设计成分。
- **影响**：新领域需要领域专家扩展算子。
- **可能解决方案**：让 LLM 自主发现并定义新算子。

#### 局限 3：搜索成本仍较高
- **描述**：每轮需多次执行候选工作流。
- **影响**：20 轮迭代在大模型上成本不低。
- **可能解决方案**：用小模型做搜索期评估、大模型做最终执行。

### 适用性与场景分析

#### 适用场景
- 有明确数值评估指标的推理任务（数学、代码、QA）。
- 希望用小模型低成本逼近大模型性能的部署场景。

#### 不适用场景
- 评估函数难以定义的开放生成任务。
- 对搜索延迟极度敏感的实时场景。

## 与相关论文对比

### [[Automated_Design_of_Agentic_Systems_(ADAS)|ADAS: Automated Design of Agentic Systems]] - 改进基础
- **差异**：AFlow 用 MCTS 替换 ADAS 的线性启发式搜索；引入算子抽象。
- **改进**：6 基准上较 ADAS 平均 +19.5%，复杂任务 +57%。
- **关系**：improves / 同属 L3 代码化工作流搜索。

| 对比维度 | ADAS | AFlow |
|----------|------|-------|
| 搜索空间 | 完整代码 | 代码边 + 算子 |
| 搜索算法 | 线性启发式（档案式） | MCTS 变体 |
| 经验结构 | 线性档案 | 树状经验 |
| 复杂任务表现 | 一般 | 显著更强 |
| 成本感知 | 无 | 帕累托前沿 |

### [[PromptBreeder]] / OPRO / DSPy - 对比
- **差异**：仅优化 prompt，不改工作流结构。
- **本文优势**：搜索空间覆盖完整工作流，性能上限更高。

### [[AgentOptimizer]] / [[Agent Symbolic Learning]] - 对比
- **差异**：分别搜索工具或 prompt/工具/工作流，搜索空间对 LLM 不够友好。
- **本文优势**：统一在代码 + 算子空间，兼顾表达力与搜索效率。

## 技术路线定位

### 所属技术路线
本文属于 **L3 工作流/Agent 设计进化** 技术路线，是其中"代码化工作流搜索"子方向的结构化搜索升级。核心特点：
- **工作流必须以代码表示才能被搜索**：继承 ADAS 的代码化路线，用代码作为边的主要表示。
- **搜索算法从线性升级为 MCTS**：树状经验显式积累，样本效率大幅提升。
- **核心瓶颈仍是评估器**：AFlow 假设有可靠数值评估函数，搜索算法的进步在此前提下榨取更多评估信号。
- **静态工作流收益 < 自适应工作流**：AFlow 发现的工作流在多任务、多模型上迁移性强，远超固定手工工作流。

### 技术路线发展历程
```
手工工作流 → Prompt 优化（OPRO/PromptBreeder） → ADAS（代码空间元搜索） → AFlow（MCTS 结构化搜索，本文） → 自演化 Agent 生态
       ↑                  ↑                              ↑                          ↑
   早期阶段          L1/L2 局部搜索               L3 代码化搜索              L3 搜索算法升级
```

### 本文在技术路线中的位置
- **承上**：继承 ADAS"代码即工作流搜索空间"的范式，并指出其搜索算法的不足。
- **启下**：为后续"自演化 Agent 生态"提供更高效的搜索引擎；算子抽象为"工作流 DSL"奠定基础。
- **关键节点**：L3 路线中搜索算法升级的代表作，证明"结构化搜索 >> 线性搜索"。

### 具体子方向
本文主要关注 **MCTS + 代码化工作流搜索**，研究重点是：
- 节点-边-算子三层表示
- 软混合概率选择 + LLM 扩展 + 执行评估 + 经验回传
- 成本-性能帕累托优化

## 未来工作建议

### 作者建议的未来工作
1. 扩展到无显式评估函数的开放任务。
2. 探索算子的自动发现与学习。
3. 与多智能体自主决策范式结合。

### 基于分析的未来方向
1. **LLM 评审作为评估器**：将 AFlow 推广到无数值指标的任务。
2. **自适应算子发现**：让 LLM 在搜索中自主定义新算子，进一步降低人工依赖。
3. **在线持续进化**：部署后根据真实反馈持续改写工作流。

### 改进建议
1. **引入更轻量评估**：用小模型代理评估以降低搜索成本。
2. **多任务联合 MCTS**：共享树状经验以发现更通用工作流。
3. **安全约束**：在搜索中加入安全/合规约束，避免生成危险工作流。

## 我的综合评价

### 价值评分

#### 总体评分
**7.5/10** — 在 ADAS 基础上将搜索算法升级为 MCTS，效率与复杂任务表现显著提升；但依赖数值评估与人工算子是主要短板。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 7/10 | MCTS 用于工作流搜索是合理升级，但范式未跳出 ADAS |
| 技术质量 | 8/10 | MCTS 变体设计完整，算子抽象合理 |
| 实验充分性 | 8/10 | 6 基准 + 迁移 + 帕累托 + 消融，较充分 |
| 写作质量 | 7/10 | 结构清晰但部分章节略冗 |
| 实用性 | 8/10 | 成本优势显著，开源可复现 |

### 突出亮点
- MCTS 树状经验显著提升搜索效率，复杂任务上较 ADAS 大幅领先。
- 小模型 + AFlow 工作流以 4.55% 成本超越 GPT-4o，商业价值高。
- 算子抽象兼顾效率与表达力，且无算子仍可搜索。

### 重点关注
- MCTS 的选择/扩展/回传如何针对工作流修改这一特殊空间设计。
- 算子作为"工作流 DSL 雏形"的可扩展性。

### 可借鉴点
- 树状经验显式编码修改历史的思路。
- 成本-性能帕累托前沿作为搜索目标的设计。

### 批判性思考
- 依赖数值评估函数，限制了应用范围。
- 算子仍含人工设计成分，与"全自动化"目标存在张力。
- 与 ADAS 的对比在 ADAS 强项任务上未必占优，需更细致的任务维度对比。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[Automated_Design_of_Agentic_Systems_(ADAS)|ADAS]] - 同属 L3 代码化工作流搜索，AFlow 是其搜索算法升级版
- [[2408.08435|ADAS (arXiv:2408.08435)]] - 改进基础

### 背景相关
- CoT / Self-Refine / MultiPersona Debate - 手工工作流基线
- PromptBreeder / OPRO / DSPy - prompt 优化前作
- GSwarm / Agent Symbolic Learning - 工作流/Agent 自动优化相关工作

### 后续工作
- 自动算子发现
- 开放任务上的 LLM 评审评估器
- 与多智能体自主决策的结合

## 外部资源
- 论文：https://arxiv.org/abs/2410.10762
- 代码：https://github.com/FoundationAgents/AFlow
- ICLR 2025 页面：--

> [!tip] 关键启示
> 在 L3 代码化工作流搜索路线中，MCTS 的树状经验比线性档案更能榨取评估信号——搜索算法的升级直接决定搜索效率与复杂任务天花板。

> [!warning] 注意事项
> - AFlow 依赖数值评估函数，评估器仍是核心瓶颈。
> - 算子集含人工设计成分，新领域需扩展。
> - 静态工作流收益 < 自适应工作流：固定手工工作流的天花板远低于可被搜索改写的工作流。

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强烈推荐阅读！L3 工作流搜索的搜索算法升级代表作，与 ADAS 配对阅读效果最佳。
