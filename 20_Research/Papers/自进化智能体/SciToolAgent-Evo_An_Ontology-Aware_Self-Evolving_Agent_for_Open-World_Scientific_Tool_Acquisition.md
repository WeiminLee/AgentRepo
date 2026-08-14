---
date: "2026-08-02"
paper_id: "arXiv:2607.28692v1"
title: "SciToolAgent-Evo: An Ontology-Aware Self-Evolving Agent for Open-World Scientific Tool Acquisition"
authors: "Yuqi Tang, Chenyi Zhou, Libin Wang, Keyan Ding, Qiang Zhang, Huajun Chen"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 工具获取
  - 本体驱动
  - 探索-利用平衡
quality_score: "8.3/10"
created: "2026-08-02"
updated: "2026-08-02"
status: analyzed
---

# SciToolAgent-Evo: An Ontology-Aware Self-Evolving Agent for Open-World Scientific Tool Acquisition

## 基础信息
- **论文ID**：arXiv:2607.28692v1
- **作者**：Yuqi Tang, Chenyi Zhou, Libin Wang, Keyan Ding, Qiang Zhang, Huajun Chen
- **机构**：浙江大学（Zhejiang University）
- **发布时间**：2026-07-30
- **会议/期刊**：arXiv preprint (cs.AI, cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2607.28692) | [PDF](https://arxiv.org/pdf/2607.28692)

## 摘要

### 英文摘要
Large language model (LLM) agents have been increasingly adopted in scientific research for organizing and invoking specialized computational tools. However, their reliance on predefined tool spaces with static semantics limits their applicability to open-world scientific workflows, where tool requirements, capabilities, and boundaries evolve dynamically. To this end, we propose SciToolAgent-Evo, an ontology-aware self-evolving agent for open-world scientific tool acquisition. Driven by an evolving memory of skills, experiences, and an ontologized tool graph, it distills generalizable knowledge from contrastive trajectories during accumulation, whereas during inference, it formulates active requests and utilizes a LinUCB-based bandit gate to dynamically balance exploration and exploitation. Once a novel tool is acquired, its scientific ontology is completed online for seamless integration into the known graph. Moreover, we introduce OpenSciToolBench, a benchmark containing 900 realistic tasks across four difficulty levels. Extensive evaluations show that SciToolAgent-Evo achieves state-of-the-art performance, validating its robustness and generalization.

### 中文翻译
大语言模型（LLM）智能体在科学研究的计算工具组织与调用中日益普及。然而，它们依赖预定义且语义静态的工具空间，限制了其在开放世界科学工作流中的适用性，因为这些场景中的工具需求、能力和边界是动态演化的。为此，我们提出 SciToolAgent-Evo，一种面向开放世界科学工具获取的本体感知自进化智能体。它由技能库、经验池和本体化工具图谱构成的进化记忆驱动，在累积阶段从对比轨迹中蒸馏可泛化的知识，在推理阶段主动提出请求并利用基于 LinUCB 的 bandit 门控动态平衡探索与利用。一旦获取新工具，其科学本体被在线补全，无缝集成到已知图谱中。此外，我们提出了 OpenSciToolBench，一个包含 900 个跨四个难度等级的真实任务基准。大量实验表明 SciToolAgent-Evo 达到了最先进水平，验证了其鲁棒性和泛化能力。

## 1. 解决什么问题？

### 背景
科学研究中，LLM 智能体越来越多地被用来组织和调用各种计算工具——比如分子描述符计算器、材料性质预测工具、化学结构生成器。这些工具成千上万，每个都有不同的输入输出格式和适用场景。传统做法是给智能体一个固定的"工具清单"，告诉它每个工具叫什么、怎么用，然后让它从中挑选。

### 问题是什么
问题是：**真实科研工作流中，你永远不知道下个任务需要什么工具**。比如一个智能体被要求"找一个满足多个约束条件的分子"——它可能刚刚跑完一个熟悉的任务，但新任务需要的工具（比如一个很少用的描述符转换器）根本不在它已知的工具清单里。现有方法遇到这种情况就直接跪了，因为它们只会从已知工具里选，不会主动去"发现"新工具。

更麻烦的是，即使偶然用到了新工具，它也缺乏一种机制来**可靠地把这个新工具记住、组织好、下次能用上**。这就好比一个科学家用过一次某个仪器，但从来不记录，下一次又得从头开始找。

核心矛盾是：**封闭世界假设 vs 开放世界需求**。现有框架（ChemCrow、SciToolAgent 等）本质上是"被动选择器"，它们识别不了"能力缺口"，也没有自我进化机制。

## 2. 用了什么方法？

### 核心思想
SciToolAgent-Evo 提出两阶段框架：**阶段一（知识积累）**——在训练任务上跑对比轨迹，从成功/失败中蒸馏出可复用的工具使用知识（技能 + 经验）；**阶段二（本体感知推理）**——推理时主动识别"缺什么工具"，用 bandit 算法决定是"用已知工具"还是"探索新工具"，获取新工具后自动补全其本体并入图谱。

### 方法架构

![[SciToolAgent-Evo_page1.png|800]]

> 图1：整体框架图。Phase I（左）通过对训练任务的对比 rollout 生成、轨迹批评和知识蒸馏进行知识积累。Phase II（右）通过技能/任务路由、主动请求生成、本体引导检索、LinUCB 门控、工具链执行和知识更新执行本体感知推理。两阶段持续丰富共享的进化记忆（技能库、经验池、工具图谱）。

![[OpenSciToolBench_page1.png|600]]

> 图2：OpenSciToolBench 基准概览。包含 900 个科学工具使用问题，覆盖三个科学领域、四种问题格式和四个难度等级。

### 关键创新

1. **进化记忆（Evolving Memory）** — 将记忆分解为三个层次：**技能库**（任务级可复用工具链模板）、**经验池**（细粒度的工具选择指导）、**本体化工具图谱**（Onotologized Tool Graph，工具的语义关系网络）。三者的组合超越了单纯"存轨迹"的水平，实现了结构化的知识组织。

2. **对比轨迹蒸馏（Contrastive Trajectory Distillation）** — 不更新 LLM 参数，而是通过对比成功/失败轨迹来提取知识。具体做法：先跑一条确定性轨迹，如果失败，再跑多条不同温度下的探索性轨迹；找到成功轨迹后，对比两条轨迹的差异点，蒸馏出领域特有经验和通用经验。**避免了全参数微调的高成本，也避免了单一轨迹的噪声问题。**

3. **LinUCB 门控探索-利用（Bandit Gate）** — 推理时，对每个工具请求构建一个四维上下文向量（已知工具可行性、候选置信度差、本体对齐分数、历史探索成功率），用 LinUCB 算法动态决定"用已知工具"还是"探索未知工具"。**将探索-利用决策建模为上下文 bandit 问题，每一轮都在学习。**

4. **在线本体补全（Online Ontology Completion）** — 获取新工具后，自动补全其科学本体（输入输出类型、适用场景、科学对象等），无缝集成到已知工具图谱中，使新工具立即可用于后续任务。

### 数学公式

**工具空间划分**：
$$\mathcal{T} = \mathcal{T}_K \cup \mathcal{T}_U, \quad \mathcal{T}_K \cap \mathcal{T}_U = \emptyset$$

其中 $\mathcal{T}_K$ 为已知工具集，$\mathcal{T}_U$ 为未知工具集。

**Bandit 门控上下文向量**：
$$\mathbf{x}_j = [f_j, m_j, s_j, p_j]^\top$$

- $f_j$：top-1 已知工具可行性
- $m_j$：top-2 候选工具置信度差
- $s_j$：本体对齐分数
- $p_j$：未知工具探索的历史成功先验

**优化目标**：最大化正确回答概率
$$\max_{\mathcal{M}} P(\hat{y} = y^* \mid q, \mathcal{M})$$

其中 $\mathcal{M} = (G_K, \mathcal{K}, \mathcal{E})$ 为进化记忆，包含已知工具图谱 $G_K$、技能库 $\mathcal{K}$、经验池 $\mathcal{E}$。

## 3. 实验怎么设计的？

### 数据集
- **OpenSciToolBench**：新构建的基准，包含 **900 个**真实科研任务
- 覆盖三个科学领域：生物学、化学、材料科学
- 基于 SciToolKG（约 500 个科学工具）
- 四个难度等级：
  - Level-1（1-2 个工具）：直接调用指定工具
  - Level-2（2-4 个工具）：属性分析（检索、计算、比较）
  - Level-3（3-6 个工具）：多约束推理
  - Level-4（5-10 个工具）：开放研究策略制定
- 四种问题格式：问答、多选、补全、判断

### 基线方法
- **ReAct**：推理+行动交替
- **Chain-of-Thought (CoT)**：思维链推理
- **Reflexion**：基于反馈的自我反思
- **SciToolAgent**：上一代知识图谱驱动的科学工具智能体
- **RAG**：检索增强生成
- 使用两种 backbone：**GPT-5.4-mini** 和 **Gemini-3-flash**

### 评估指标
- **Tool Accuracy**：工具使用（选择+调用）的正确率
- **Answer Accuracy**：最终答案的正确率

### 主要结果

| 方法 | Level-1 (Tool) | Level-1 (Ans) | Level-2 (Tool) | Level-2 (Ans) | Level-3 (Tool) | Level-3 (Ans) | Level-4 (Tool) | Level-4 (Ans) |
|------|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| CoT (GPT) | 16.7 | 16.7 | 10.0 | 10.0 | 8.3 | 8.3 | 5.0 | 5.0 |
| ReAct (GPT) | 72.2 | 72.2 | 53.3 | 53.3 | 33.3 | 33.3 | 20.0 | 20.0 |
| Reflexion (GPT) | 77.8 | 77.8 | 60.0 | 56.7 | 38.3 | 36.7 | 25.0 | 23.3 |
| SciToolAgent (GPT) | 94.4 | 94.4 | 76.7 | 73.3 | 61.7 | 58.3 | 36.7 | 35.0 |
| **SciToolAgent-Evo (GPT)** | **100.0** | **100.0** | **90.0** | **86.7** | **78.3** | **75.0** | **55.0** | **53.3** |
| CoT (Gemini) | 11.1 | 11.1 | 10.0 | 10.0 | 6.7 | 6.7 | 3.3 | 3.3 |
| ReAct (Gemini) | 66.7 | 66.7 | 46.7 | 46.7 | 28.3 | 28.3 | 16.7 | 16.7 |
| Reflexion (Gemini) | 72.2 | 72.2 | 53.3 | 53.3 | 35.0 | 35.0 | 21.7 | 20.0 |
| SciToolAgent (Gemini) | 88.9 | 88.9 | 70.0 | 66.7 | 55.0 | 51.7 | 33.3 | 30.0 |
| **SciToolAgent-Evo (Gemini)** | **94.4** | **94.4** | **83.3** | **80.0** | **70.0** | **66.7** | **46.7** | **43.3** |

（结果基于 3 次独立运行的平均值，不同 backbone 的结果自然不同）

**关键发现**：SciToolAgent-Evo 在所有难度等级上均超越基线，尤其在 Level-4（最难的开放研究任务）上，GPT backbone 达到 55.0% 工具准确率，比 SciToolAgent 的 36.7% 高出 **18.3 个百分点**。

![[gpt54_self_evolve_page1.png|600]]

> 图3：GPT-5.4-mini backbone 下各方法在 OpenSciToolBench 四个难度等级上的对比。SciToolAgent-Evo 在所有等级上表现最优。

![[gemini3_self_evolve_page1.png|600]]

> 图4：Gemini-3-flash backbone 下的对比结果，趋势一致。

![[ratio_page1.png|600]]

> 图5：探索-利用比例分析——反映出不同难度等级下 bandit 门控的动态决策行为。

## 4. 消融实验与结论

### 消融设计
对三个核心组件进行消融：
1. **去掉进化记忆（w/o Evolving Memory）**：去掉技能库、经验池和记忆基础上的主动推理
2. **去掉 bandit 门控（w/o Bandit Gate）**：用固定策略代替 LinUCB 动态决策
3. **去掉主动请求（w/o Active Request）**：不主动识别未知工具需求

### 关键结论
| 消融变体 | Level-1 | Level-2 | Level-3 | Level-4 | 平均 |
|---------|:-:|:-:|:-:|:-:|:-:|
| 完整模型 | **100.0** | **90.0** | **78.3** | **55.0** | **80.8** |
| w/o Evolving Memory | 94.4 | 73.3 | 65.0 | 40.0 | 68.2 |
| w/o Bandit Gate | 100.0 | 83.3 | 66.7 | 43.3 | 73.3 |
| w/o Active Request | 94.4 | 76.7 | 61.7 | 38.3 | 67.8 |

- **进化记忆最重要**：去掉后平均掉 12.6 个百分点，说明知识积累和复用是核心
- **Bandit 门控贡献显著**：去掉后在高难度任务（Level-3/4）下降明显，说明探索-利用平衡在复杂任务中至关重要
- **主动请求很关键**：去掉后 agent 无法主动识别能力缺口，只能被动等待已知工具
- 三个组件在低难度任务（Level-1）上差异不大，但难度越高，差异越明显——**说明框架设计对复杂开放世界场景最有价值**

## 5. 借鉴价值

### 对该领域的贡献
1. 首次将**本体驱动**引入 agent 自进化框架，使工具的语义组织不再是扁平列表，而是结构化图谱
2. 用 **bandit 门控** 解决开放世界中的探索-利用平衡问题，比固定阈值更智能
3. 构建了 **OpenSciToolBench**，900 个任务的开放世界科学工具使用基准，为后续研究提供标准化评测
4. 对比轨迹蒸馏方法避免了全参数微调，实用性强

### 横向对比
- **vs EvoSOP**（已有笔记）：EvoSOP 从原子动作提炼 SOP（技能的结构化），而 SciToolAgent-Evo 侧重**工具的语义发现与本体组织**——一个解决"怎么提炼"，一个解决"怎么发现和归类"，形成互补
- **vs Knowledge-Centric Self-Improvement**（已有笔记）：KCSI 关注知识共享库，而 SciToolAgent-Evo 关注工具层面的技能积累和语义组织
- **vs Living-Harness**（已有笔记）：Living-Harness 的"经验→状态图"更新是一种更底层的进化机制，而 SciToolAgent-Evo 的进化记忆结构更显式（技能库+经验池+工具箱）
- **vs MetaEvolve**（已有笔记）：MetaEvolve 用 RL 训练模型学会"自演化"，是元技能层面的训练；SciToolAgent-Evo 不更新模型参数，在推理时做工具层面的进化

### 局限性
1. **依赖 SciToolKG**：工具图谱的起点需要人工构建，冷启动成本高
2. **仅限科学工具领域**：方法框架理论上可迁移，但当前实验限定在科学计算工具
3. **Bandit 上下文向量的设计**：4 维特征手动设计，可能不是最优的探索-利用表征
4. **未开源**：论文未提及代码或模型开源计划，可复现性存疑

## 我的评价

**8.3/10** — 本体驱动的自进化智能体，在工具发现与语义组织上做出了扎实贡献。与 EvoSOP 形成互补（EvoSOP 提炼技能，本工作发现工具），共同构建了 agent skill 自进化的完整拼图。消融实验设计严谨，验证了三个组件各有贡献。限定在科学工具领域略显局限，但方法框架有推广潜力。

## 相关论文
- [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP: From Atomic Actions to Standard Operating Procedures]] — 互补：EvoSOP 提炼 SOP，SciToolAgent-Evo 发现工具
- [[20_Research/Papers/自进化智能体/Knowledge-Centric_Self-Improvement|Knowledge-Centric Self-Improvement]] — 知识共享范式 vs 工具获取范式
- [[20_Research/Papers/自进化智能体/Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness: Interactive-Agent Evolver]] — 不同层面的自进化机制
- [[Teaching_LLMs_to_Self-Evolve_Cultivating_Core_Meta-Skills_with_Reinforcement_Learning|MetaEvolve: Teaching LLMs to Self-Evolve]] — 元技能训练 vs 工具层次进化

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2607.28692)
- [PDF 下载](https://arxiv.org/pdf/2607.28692)
- [HTML 阅读](https://arxiv.org/html/2607.28692v1)