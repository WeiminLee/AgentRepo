---
date: "2026-07-29"
paper_id: "2408.08435"
title: "Automated Design of Agentic Systems (ADAS)"
authors: "Shengran Hu, Cong Lu, Jeff Clune"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - L3-工作流搜索
  - Agent-设计进化
  - Meta-Agent-Search
  - 代码化工作流
quality_score: "8.0/10"
related_papers:
  - "2410.10762"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Automated Design of Agentic Systems (ADAS)

## 核心信息
- **论文ID**：arXiv:2408.08435
- **作者**：Shengran Hu, Cong Lu, Jeff Clune
- **机构**：University of British Columbia / Vector Institute / Canada CIFAR AI Chair
- **发布时间**：2024-08-15（v2: 2025-03-02）
- **会议/期刊**：ICLR 2025（Published as a conference paper at ICLR 2025）
- **链接**：[arXiv](https://arxiv.org/abs/2408.08435) | [PDF](https://arxiv.org/pdf/2408.08435) | [代码](https://github.com/ShengranHu/ADAS)
- **引用**：--
- **领域**：自进化智能体 / Automated Design of Agentic Systems

## 摘要翻译

### 英文摘要
Researchers are investing substantial effort in developing powerful general-purpose agents, wherein Foundation Models are used as modules within agentic systems (e.g. Chain-of-Thought, Self-Reflection, Toolformer). However, the history of machine learning teaches us that hand-designed solutions are eventually replaced by learned solutions. We describe a newly forming research area, Automated Design of Agentic Systems (ADAS), which aims to automatically create powerful agentic system designs, including inventing novel building blocks and/or combining them in new ways. We further demonstrate that there is an unexplored yet promising approach within ADAS where agents can be defined in code and new agents can be automatically discovered by a meta agent programming ever better ones in code. Given that programming languages are Turing Complete, this approach theoretically enables the learning of any possible agentic system: including novel prompts, tool use, workflows, and combinations thereof. We present a simple yet effective algorithm named Meta Agent Search to demonstrate this idea, where a meta agent iteratively programs interesting new agents based on an ever-growing archive of previous discoveries. Through extensive experiments across multiple domains including coding, science, and math, we show that our algorithm can progressively invent agents with novel designs that greatly outperform state-of-the-art hand-designed agents. Importantly, we consistently observe the surprising result that agents invented by Meta Agent Search maintain superior performance even when transferred across domains and models, demonstrating their robustness and generality.

### 中文翻译
研究者正投入大量精力开发强大的通用智能体，其中基础模型（Foundation Models）作为模块被嵌入到智能体系统中（如 Chain-of-Thought、Self-Reflection、Toolformer）。然而机器学习的历史告诉我们：手工设计的方案最终会被学习得到的方案所取代。本文提出了一个正在形成的新研究方向——**智能体系统的自动设计（Automated Design of Agentic Systems, ADAS）**，目标是自动创造出强大的智能体系统设计，包括发明新的构建模块和/或以新的方式组合它们。文章进一步证明，在 ADAS 中存在一条尚未被充分探索但极具前景的技术路线：**将智能体以代码形式定义**，由一个"元智能体（meta agent）"在代码空间中不断编程出更强的智能体。由于编程语言是图灵完备的，这一思路在理论上可以表示并学习任何可能的智能体系统——包括新颖的提示、工具使用、工作流及其任意组合。作者提出了 **Meta Agent Search** 算法：元智能体基于一个不断增长的"已发现智能体档案（archive）"迭代地编写出有趣的新智能体。在编码、科学、数学等多个领域的实验中，该算法逐步发明了显著超越 SOTA 手工智能体的全新设计。更重要的是，被发明出的智能体在跨领域、跨模型迁移时仍保持优越性能，展现出强鲁棒性与通用性。

### 核心要点提炼
- **研究背景**：当前智能体构建模块（CoT、Self-Refine、工具使用等）多为手工设计，组合复杂、迁移困难。
- **研究动机**：类比 NAS、AI-GA 等历史经验——"学习到的方案终将取代手工方案"，把智能体系统设计也纳入自动学习范畴。
- **核心方法**：将完整智能体系统定义为代码，用 LLM 元智能体在代码空间中迭代搜索更优智能体。
- **主要结果**：在 ARC、DROP、MGSM、MMLU 等任务上显著超越手工基线（如 DROP F1 +13.6，MGSM 准确率 +14.4），并具备跨域、跨模型迁移能力。
- **研究意义**：开辟 ADAS 研究方向，提出"代码即智能体搜索空间"这一图灵完备的范式，是 L3 工作流/Agent 设计进化的里程碑工作。

## 研究背景与动机

### 领域现状
基础模型（GPT、Claude 等）已被广泛用作通用智能体的推理与规划核心。然而解决复杂真实任务往往不能靠单次模型调用，而需要由多个构建模块（CoT、记忆、工具使用、Self-Reflection）组合而成的复合智能体系统。这些构建模块的设计、调参与组合高度依赖领域专家的人工努力，扩展性与可迁移性受限。

### 现有方法的局限性
1. **手工设计成本高**：每个新任务都需重新设计工作流/提示/工具组合。
2. **搜索空间受限**：如 PromptBreeder 仅变异文本提示，无法改变工作流结构；AgentOptimizer 只学工具；图结构搜索空间则对 LLM 不够友好。
3. **缺乏开放式探索**：多数方法难以在"发明全新构建模块"这一层面进行探索。

### 研究动机
机器学习的历史反复证明学习方案最终胜过手工方案（NAS 超过手工 CNN，学习到的损失函数超过 DPO 等）。作者将这一思想推广到智能体系统：**能否自动化地设计智能体系统？** 关键洞察是——编程语言图灵完备，若将整个智能体系统写成代码，则搜索空间可覆盖任何可能的 prompt、工具使用、工作流及其组合，并且 LLM 本身擅长编码，天然适合在此空间中搜索。

## 研究问题

### 核心研究问题
**能否自动化地设计智能体系统，使其在多任务上超越人工设计的智能体，并具备跨域、跨模型的迁移能力？**

ADAS 将该问题分解为三个子问题：
1. **搜索空间**：如何表示智能体系统，使其能覆盖尽可能多的设计？
2. **搜索算法**：如何在巨大的搜索空间中高效探索？
3. **评估函数**：如何评估候选智能体的性能？

## 方法概述

### 核心思想
**将智能体系统完整地表示为代码，由 LLM 作为"元智能体"在代码空间中迭代编程出越来越强的新智能体。** 元智能体参考一个不断增长的"发现档案"（archive），生成既新颖又有潜力的候选代码，在验证集上评估后加入档案，循环往复直至达到迭代上限。

这是 L3 工作流搜索的典型范式：**工作流必须以代码表示才能被搜索**——只有代码空间才具备图灵完备性，才能覆盖任意的 prompt、工具调用、控制流与多智能体编排。ADAS 的关键论断是：**核心瓶颈不在搜索算法本身，而在评估器**——只要有一个可靠的评估函数，简单的元智能体+档案搜索就能发现超越人工的设计；相比之下，静态工作流的收益远不如自适应（可被搜索改写）的工作流。

### 方法框架

#### ADAS 三要素

![[problem_framework_page1.png|800]]

> 图：ADAS 的三大关键组件——搜索空间（用代码定义的智能体）、搜索算法（LLM 元智能体生成代码）、评估函数（任务上的准确率/F1）。这三者共同构成了 L3 工作流搜索的标准范式。

- **Search Space（搜索空间）**：以代码表示的完整智能体系统。图灵完备，可表达任意 prompt、工具使用、工作流、单/多 Agent 编排。
- **Search Algorithm（搜索算法）**：LLM 元智能体基于档案迭代生成新代码。
- **Evaluation Function（评估函数）**：在验证集上计算准确率/F1，作为适应度。

#### Meta Agent Search 流程

![[algo_page1.png|800]]

> 图：Meta Agent Search 算法示意图。元智能体基于"前代发现档案"生成新智能体代码，测试性能后加入档案，形成开放式探索循环。

1. **档案初始化**：以若干手工基线（CoT、Self-Refine、LLM Debate 等）作为初始种子（也可空初始化）。
2. **生成**：元智能体（GPT-4）读取档案中的"摘要+性能+代码"，生成新智能体的 Name + Description + Code。
3. **调试**：若代码有错，元智能体自动 refine，最多 5 次。
4. **评估**：在验证集上运行新智能体，记录性能。
5. **入档**：将新智能体连同性能加入档案，供后续迭代参考。
6. **终止**：达到最大迭代数（如 25）停止，取最优智能体。

#### 发现的智能体示例

![[bestArcAgent_page1.png|800]]

> 图：Meta Agent Search 在 ARC 上发现的最优智能体"Structured Feedback and Ensemble Agent"——多路 COT 生成答案，再由多位"人类式评审员"反馈精炼，最后集成 Top-3 答案。这是单/多 Agent 编排都能被搜索出来的典型示例。

![[ARC_example_page1.png|800]]

> 图：ARC 任务示例。ARC 是一个高度抽象的逻辑推理任务，被用作 ADAS 的 case study 任务。

### 关键创新

1. **代码即搜索空间**：首次将整个智能体系统以代码表示并纳入自动搜索，理论上可覆盖任何设计模式。
2. **元智能体 + 档案式开放式搜索**：利用 LLM 的编码能力与"有趣性"驱动，形成低成本的开放式探索。
3. **跨域跨模型迁移性**：发现的设计模式具备抽象通用性，可在不同任务、不同 FM 上保持优越性能。

### 数学公式（Markdown LaTeX）
ADAS 的形式化目标可写为：

$$W^* = \arg\max_{W \in \mathcal{S}} \; G(W, T)$$

其中 $\mathcal{S}$ 是代码空间中可表达的智能体集合，$G$ 为评估函数，$T$ 为任务。Meta Agent Search 用 LLM $\mathcal{M}$ 作为搜索算子：

$$W_{t+1} = \mathcal{M}\big(\text{summary}(\mathcal{A}_t),\, \text{history}\big), \quad \mathcal{A}_{t+1} = \mathcal{A}_t \cup \{W_{t+1}\}$$

## 实验结果

### 实验目标
验证 Meta Agent Search 是否能自动发现显著超越手工设计的智能体，并具备跨域、跨模型迁移能力。

### 数据集

| 数据集 | 任务类型 | 评估指标 | 规模（验证/测试） |
|--------|----------|----------|---------------------|
| ARC Challenge | 抽象逻辑推理 | Accuracy | 20 / 60（grid≤5×5） |
| DROP | 阅读理解 | F1 | -- |
| MGSM | 数学（多语言） | Accuracy | -- |
| MMLU | 多任务 | Accuracy | -- |
| GSM8K | 数学 | Accuracy | -- |
| GSM-Hard | 数学（难） | Accuracy | -- |

### 实验设置
- **元智能体**：GPT-4（搜索时使用）
- **被评估智能体**：GPT-3.5（执行时使用，降低成本）
- **迭代数**：25
- **基线方法**：CoT、COT-SC、Self-Refine、LLM Debate、Step-back Abstraction、Quality-Diversity、Role Assignment、OPRO（prompt 优化）
- **评估指标**：F1（DROP）、Accuracy（其他）

### 主要结果

#### 主实验结果（Table 1）

| Agent | DROP (F1) | MGSM (Acc%) | MMLU (Acc%) | Science (Acc%) |
|-------|-----------|-------------|-------------|------------------|
| CoT | 64.2 ± 0.9 | 28.0 ± 3.1 | 65.4 ± 3.3 | 29.2 ± 3.1 |
| COT-SC | 64.4 ± 0.8 | 28.2 ± 3.1 | 65.9 ± 3.2 | 30.5 ± 3.2 |
| Self-Refine | 59.2 ± 0.9 | 27.5 ± 3.1 | 63.5 ± 3.4 | 31.6 ± 3.2 |
| LLM Debate | 60.6 ± 0.9 | 39.0 ± 3.4 | 65.6 ± 3.3 | 31.4 ± 3.2 |
| Role Assignment | 65.8 ± 0.9 | 30.1 ± 3.2 | 64.5 ± 3.3 | 31.1 ± 3.1 |
| OPRO (prompt opt) | 69.1 ± 0.9 | 30.6 ± 3.2 | 67.6 ± 3.2 | 32.9 ± 3.2 |
| **Meta Agent Search (Ours)** | **79.4 ± 0.8** | **53.4 ± 3.5** | **69.6 ± 3.2** | **34.6 ± 3.2** |

> 注：**粗体**为最优；DROP F1 较最强基线提升约 +13.6，MGSM 准确率提升约 +14.4%。

#### ARC 进化曲线

![[arc_test_fitness_evolution_page1.png|800]]

> 图：Meta Agent Search 在 ARC 上随迭代次数的测试准确率曲线。可清晰看到"多 COT + 集成"、"动态记忆"、"多评审员精炼"等关键设计模式被逐步发现并带来性能跃升。

#### 跨域迁移（Table 2，从 MGSM 迁出）

| 转移方向 | GSM8K 提升 | GSM-Hard 提升 | MMLU | DROP |
|----------|--------------|-----------------|------|------|
| vs 最强基线 | +25.9% | +13.2% | 优于基线 | 优于基线 |

#### 跨模型迁移（Table 3，ARC，从 GPT-3.5 迁出）

| Agent | GPT-3.5 | Claude-Haiku | GPT-4 | Claude-Sonnet |
|-------|---------|--------------|-------|----------------|
| Self-Refine（手工） | 6.7 | 6.3 | 23.0 | 39.3 |
| **Dynamic Memory and Refinement Agent** | 12.7 | 9.7 | 37.0 | **48.3** |

> 关键发现：发现的智能体在 Claude-Sonnet 上达到 ~48.3% 准确率，远超所有手工基线。

### 结果分析
- **显著超越手工基线**：在所有领域均取得最优，且在阅读理解和数学上提升尤为巨大。
- **迁移性强**：跨域（数学→阅读）、跨模型（GPT-3.5→Claude-Sonnet）均保持优势。
- **进化曲线合理**：性能随迭代逐步上升，关键设计模式的出现带来跃升。

### 消融实验
- **空初始化 vs 种子初始化**：即使不使用手工基线作种子，Meta Agent Search 仍能发现高性能智能体（附录 I）。
- **OPRO 对比**：仅在 prompt 空间搜索的 OPRO 显著弱于在代码空间搜索的 ADAS，验证"搜索空间要大"的论点。

## 深度分析

### 研究价值评估

#### 理论贡献
- **贡献 1**：提出 ADAS 研究方向，并给出三要素（搜索空间/搜索算法/评估函数）的形式化框架。
  - 创新点：将智能体设计纳入 AI-GA/AutoML 范式，并定位在"meta-learning agentic architectures"与"learning to learn"两大支柱上。
- **贡献 2**：首次提出"代码即智能体搜索空间"的路线。
  - 创新点：图灵完备 + LLM 编码先验，使搜索空间既能覆盖任意设计又能被 LLM 高效探索。

#### 实际应用价值
- **应用场景 1**：为任意新任务自动设计高性能智能体，减少人工试错。
- **应用场景 2**：作为"智能体设计模式生成器"，为社区提供新构建模块的灵感来源。

#### 领域影响
- **短期**：催生一系列基于代码搜索的 ADAS 改进工作（如 AFlow 用 MCTS 替代线性搜索）。
- **中期**：与 Agent 框架（LangChain、AutoGen）深度结合，实现"自动设计 + 自动部署"。
- **长期**：可能成为 AGI 路径上"自动设计更强智能体"的核心环节，呼应 AI-GA 思想。

### 方法优势详解

#### 优势 1：搜索空间图灵完备
- **描述**：代码可表达任意控制流、工具调用、多 Agent 编排。
- **对比**：PromptBreeder 只变异提示，图结构搜索则受限且对 LLM 不友好。

#### 优势 2：充分利用 LLM 编码先验
- **描述**：LLM 训练数据中包含大量代码，使其在代码空间搜索远比在自定义空间高效。

#### 优势 3：迁移性与鲁棒性
- **描述**：发现的设计模式是抽象的"算法思路"，不绑定特定模型或任务。

### 局限性分析

#### 局限 1：搜索算法偏简单
- **描述**：本质是"元智能体 + 档案"的线性启发式搜索，缺乏系统性探索-利用平衡。
- **影响**：在复杂任务上可能需要更多迭代才能找到有效工作流（AFlow 对此有明确批评）。
- **可能解决方案**：引入 MCTS 等更结构化的搜索算法（如 AFlow）。

#### 局限 2：评估函数依赖
- **描述**：方法高度依赖验证集评估的可靠性；核心瓶颈是评估器而非搜索算法。
- **影响**：在评估噪声大或任务无明确指标的场景下难以应用。

#### 局限 3：计算成本
- **描述**：每轮需多次运行候选智能体，成本较高。
- **影响**：限制了大范围搜索的可行性。

### 适用性与场景分析

#### 适用场景
- 有明确评估指标的任务（数学、阅读理解、代码等）。
- 希望自动发现新设计模式的研究场景。

#### 不适用场景
- 评估函数难以定义的开放任务。
- 对推理成本极度敏感的线上场景。

## 与相关论文对比

### [[AFlow_Automating_Agentic_Workflow_Generation|AFlow: Automating Agentic Workflow Generation]] - 改进/对比
- **差异**：AFlow 用 MCTS 在代码化工作流空间搜索，搜索算法更结构化；ADAS 是线性启发式搜索。
- **改进**：AFlow 在 MATH、MBPP 等复杂任务上比 ADAS 提升显著（平均 +19.5%），收敛更快。
- **性能对比**：AFlow 在 6 个基准上平均 80.3%，比 ADAS 高约 19.5%。
- **关系**：improves / 同一技术路线（L3 代码化工作流搜索）。

### [[PromptBreeder]] / OPRO - 对比
- **差异**：仅搜索 prompt，不改工作流结构。
- **本文优势**：搜索空间大得多，性能上限更高。

### [[AgentOptimizer]] / [[Agent Symbolic Learning]] - 对比
- **差异**：分别搜索工具、prompt/工具/工作流，但搜索空间对 LLM 不够友好。
- **本文优势**：统一在代码空间，利用 LLM 编码先验。

## 技术路线定位

### 所属技术路线
本文属于 **L3 工作流/Agent 设计进化** 技术路线。该路线的核心特点是：
- **工作流必须以代码表示才能被搜索**：代码图灵完备，可覆盖任意 prompt、工具使用、控制流、单/多 Agent 编排。
- **用 LLM 作为搜索算子**：利用 LLM 的编码与推理先验在巨大设计空间中高效探索。
- **核心瓶颈是评估器不是搜索算法**：只要有可靠评估函数，简单搜索也能发现超越人工的设计。
- **静态工作流收益 < 自适应工作流**：可被搜索改写的工作流比固定手工工作流有更高上限。

### 技术路线发展历程
```
手工 Agent 设计 → Prompt 优化（OPRO/PromptBreeder） → ADAS（代码空间元搜索） → AFlow（MCTS 结构化搜索） → 自演化 Agent 生态
       ↑                  ↑                              ↑                          ↑
   早期阶段          L1/L2 局部搜索               L3 代码化搜索(本文)          L3 搜索算法升级
```

### 本文在技术路线中的位置
- **承上**：继承 NAS、AI-GA、FunSearch 等自动设计思想，并吸收 CoT、Self-Refine 等手工构建模块作为种子。
- **启下**：为 AFlow 等后续工作奠定"代码即搜索空间"的范式基础，同时暴露出搜索算法的改进空间。
- **关键节点**：首次将"智能体系统自动设计"作为独立研究方向提出并给出可运行算法，是 L3 工作流搜索的奠基之作。

### 具体子方向
本文主要关注 **代码空间中的元智能体搜索**，研究重点是：
- 以代码作为统一表示
- 档案式开放式探索
- 设计模式的跨域跨模型迁移

## 未来工作建议

### 作者建议的未来工作
1. **更安全的自动设计**：容器化执行、人工审查等安全机制。
2. **更丰富的搜索空间**：引入多模态、长期记忆等构建模块。
3. **更强的搜索算法**：超越线性启发式搜索。

### 基于分析的未来方向
1. **结构化搜索算法**：引入 MCTS/进化算法等，提升搜索效率（AFlow 已部分实现）。
2. **自适应评估器**：学习一个可泛化的评估函数，降低对人工指标的依赖。
3. **在线持续进化**：让智能体在部署后持续自我改写。

### 改进建议
1. **引入 MCTS**：替换线性搜索，提升复杂任务上的收敛速度。
2. **成本感知搜索**：在适应度中加入推理成本，实现帕累托前沿搜索。
3. **多任务联合搜索**：同时优化多个任务，发现更通用的设计模式。

## 我的综合评价

### 价值评分

#### 总体评分
**8.0/10** — 开创性方向 + 图灵完备搜索空间 + 强实验验证；搜索算法偏简单是其主要短板。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 9/10 | 首次提出 ADAS 方向与代码化搜索空间，范式级贡献 |
| 技术质量 | 7/10 | 方法简洁有效，但搜索算法偏朴素 |
| 实验充分性 | 8/10 | 多领域+跨域跨模型，基线齐全 |
| 写作质量 | 8/10 | 结构清晰，动机阐述到位 |
| 实用性 | 7/10 | 计算成本较高，但开源代码可复现 |

### 突出亮点
- 提出 ADAS 研究方向，首次将智能体设计自动化作为独立研究问题。
- 代码即搜索空间，图灵完备，理论可覆盖任意智能体设计。
- 跨域跨模型迁移性强，发现的设计模式具备抽象通用性。

### 重点关注
- 档案式开放式探索如何与更结构化的搜索算法（MCTS）结合。
- 评估器质量对搜索结果的决定性影响。

### 可借鉴点
- 用 LLM 作为代码空间搜索算子的设计思路。
- "archive + interestingness"驱动的开放式探索。

### 批判性思考
- 搜索算法偏简单，复杂任务上效率受限（AFlow 已指出）。
- 评估器依赖可能使发现的智能体过拟合验证集。
- 安全性讨论虽到位但落地机制仍需加强。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[AFlow_Automating_Agentic_Workflow_Generation|AFlow]] - 同属 L3 代码化工作流搜索，用 MCTS 改进 ADAS 的搜索算法
- [[2410.10762|AFlow (arXiv:2410.10762)]] - 改进关系

### 背景相关
- PromptBreeder / OPRO - prompt 空间搜索的前作
- FunSearch / EoH - LLM 在代码空间搜索算法的相关工作
- AI-GA (Clune 2019) - 自动设计 AI 系统的思想源头

### 后续工作
- AFlow - 搜索算法升级
- 自动 Agent 框架（AutoGen、LangGraph）结合 ADAS 思路

## 外部资源
- 论文：https://arxiv.org/abs/2408.08435
- 代码：https://github.com/ShengranHu/ADAS
- ICLR 2025 页面：--

> [!tip] 关键启示
> 把智能体系统写成代码，让 LLM 在代码空间里搜索——这是自动设计 Agent 的最通用范式，也是 L3 工作流搜索的奠基性思路。

> [!warning] 注意事项
> - 核心瓶颈是评估器而非搜索算法：评估函数不可靠则搜索结果不可信。
> - 静态工作流收益 < 自适应工作流：固定手工工作流的天花板远低于可被搜索改写的工作流。
> - 搜索算法偏简单，复杂任务上需要更多迭代或更结构化的搜索（如 MCTS）。

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐阅读！L3 工作流/Agent 设计进化的里程碑论文，开辟了 ADAS 研究方向。
