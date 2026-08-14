---
date: "2026-05-22"
paper_id: "arXiv:2605.23899"
title: "From Raw Experience to Skill Consumption"
authors: "Zisu Huang, Jingwen Xu, Yifan Yang, Ziyang Gong, Qihao Yang, Muzhao Tian, Xiaohua Wang, Changze Lv, Xuemei Gao, Qi Dai, Bei Liu, Kai Qiu, Xue Yang, Dongdong Chen, Xiaoqing Zheng, Chong Luo"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - skill-lifecycle
  - meta-skill
  - negative-transfer
quality_score: "9.0/10"
pdf_path: "2605.23899.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# From Raw Experience to Skill Consumption

## 基础信息
- **论文ID**：arXiv:2605.23899
- **作者**：Zisu Huang (Fudan Univ./MSRA), Jingwen Xu (Fudan), Yifan Yang (MSRA), Ziyang Gong (SJTU), Qihao Yang (SJTU), Muzhao Tian (Fudan), Xiaohua Wang (Fudan), Changze Lv (Fudan), Xuemei Gao (MSRA), Qi Dai (MSRA), Bei Liu (MSRA), Kai Qiu (MSRA), Xue Yang (SJTU), Dongdong Chen (MSRA), Xiaoqing Zheng (Fudan, corresponding), Chong Luo (MSRA)
- **机构**：复旦大学, Microsoft Research, 上海交通大学
- **发布时间**：2026-05-22
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2605.23899) | [PDF](https://arxiv.org/pdf/2605.23899) | [Code](https://aka.ms/SkillLens)

## 摘要

### 英文摘要
Language agents increasingly improve by reusing *skills* -- structured procedural artifacts distilled from past experience. In particular, *domain-level* and *model-generated* skills are especially promising. They offer fast adaptation within a domain by encoding domain-specific recurring procedures, and they scale beyond labor-intensive hand-crafting. However, while extraction methods continue to proliferate, understanding remains limited, with no comprehensive study spanning the full skill lifecycle -- **experience generation**, **skill extraction**, and **skill consumption** -- to ask whether such skills actually work, when they work, and what makes them succeed or fail. To close this gap, we build a utility-grounded evaluation framework that provides systematic experimental results across extractors and target agents, covering five diverse agentic task domains. We find that model-generated skills are beneficial on average but exhibit non-trivial negative transfer, and that neither extractors nor targets behave uniformly. A model can be a strong extractor yet a weak consumer, or vice versa, with skill utility independent of model scale or baseline task strength. To explain these patterns, we then dissect each lifecycle stage in depth, analyzing how experience composition shapes skill quality, what properties characterize useful skills, and how the same skill transfers across different consumers. Finally, we translate these findings into a concrete *meta-skill* that guides skill extraction toward the features tied to actual utility, which consistently improves skill quality across domains and substantially reduces negative transfer.

### 中文翻译
语言智能体越来越多地通过复用*技能*（从过往经验中提炼的结构化程序制品）来提升性能。其中，*领域级*和*模型生成*的技能尤其有前景：它们通过编码领域特定的重复性过程来实现快速适配，并且可以规模化生成，超越了劳动密集型的手工编写。然而，尽管提取方法不断涌现，理解仍然滞后——目前还没有一项全面研究覆盖技能全生命周期——**经验生成**、**技能提取**和**技能消费**——来回答这些技能是否真正有效、何时有效、以及什么因素导致其成功或失败。为填补这一空白，我们构建了一个以效用为基准的评估框架，在多个提取器和目标智能体上提供了系统的实验结果，覆盖五个不同的智能体任务领域。我们发现，模型生成的技能平均而言是有益的，但存在不可忽视的负迁移现象，且提取器和目标智能体都不表现出统一的行为模式。一个模型可以是强大的提取器但同时是弱小的消费者，反之亦然，技能效用与模型规模或基线任务强度无关。为解释这些模式，我们深入剖析了每个生命周期阶段，分析了经验组成如何塑造技能质量、什么属性表征了有用的技能、以及同一技能在不同消费者之间如何迁移。最后，我们将这些发现转化为一个具体的*元技能*，指导技能提取朝向与实际效用相关的特征，这在不同领域一致地提升了技能质量，并大幅减少了负迁移。

## 1. 解决什么问题？

### 背景
随着语言智能体能力的扩展，各类平台（如Claude、Copilot、Gemini等）越来越多地依赖"技能"（skills）——结构化、可加载的程序性知识制品——来让智能体在不重新训练的情况下复用过往经验。手工编写技能虽然有效，但人力成本高且无法跟上智能体能力扩展的速度。因此，**模型自动生成技能**成为研究热点：Trace2Skill、CoEvoSkills、AutoRefine、PRAXIS、MemP 等方法纷纷涌现，其核心都是将智能体的执行轨迹提炼为可复用的技能。

### 问题是什么
尽管技能提取方法层出不穷，但**没有一个全面研究系统地考察技能全生命周期的三个阶段**，即经验生成、技能提取和技能消费。现有基准（SkillsBench、SWE-Skills-Bench、Skills-in-the-Wild、SkillCraft）各自只照亮了生命周期的一个切片，却没有回答根本性问题：**模型生成的领域级技能到底有没有用？什么时候有用？什么因素决定了它有用还是有害？** 整个领域停留在"直觉驱动"的阶段，缺乏基于效用的系统性理解。

## 2. 用了什么方法？

### 核心思想
以"技能的实际下游效用"为唯一评判标准，系统性地遍历技能生命周期的三个阶段，通过大规模交叉实验（5个领域 x 6个目标模型 x 5个提取器）揭示影响技能效用的关键因素，并将发现转化为可操作的"元技能"提示词，直接改善提取质量。

### 方法架构
![[2605.23899_main_page1.png|800]]

整体评估框架分为三个阶段：

**阶段1：经验生成（Experience Generation）**
- 目标模型 M 在领域 D 的训练集上执行任务，生成经验池 T = {(task, trajectory, outcome)}，包含成功和失败轨迹。

**阶段2：技能提取（Skill Extraction）**
- 提取器模型 E 将经验池提炼为技能集 S。提取框架采用极简设计，仅保留两阶段结构：
  - **逐轨迹分析**：每个轨迹独立处理，提取成功模式和失败模式（每轨迹最多 K 个模式）
  - **层次化合并**：树状结构逐步合并模式集，通过去重、泛化、协调冲突，最终合并为单一技能
- 技能遵循固定 schema（基于 Agent Skills 开放标准），包含 name、description、body（Markdown 程序指令）、references 和 scripts 字段。

**阶段3：技能消费（Skill Consumption）**
- 同一目标模型 M 加载提取的技能 S，在保留测试集上评估，计算与无技能基线的性能差 Δ = Perf(M|S) - Perf(M)

### 关键创新
1. **全生命周期评估框架** —— 首次将经验生成、技能提取、技能消费三个环节纳入统一评估体系，通过系统性地变换提取器和目标模型交叉评估，而非仅关注单一环节。
2. **双维度解耦指标** —— 提出 Extraction Efficacy (EE) 和 Target Evolvability (TE)，分别衡量提取器侧的稳定性和目标侧的受益程度，揭示提取能力与执行能力是两种独立的能力。
3. **从诊断到干预的闭环** —— 通过大规模实证分析发现文本可读性不能预测实际效用，进而通过自动化维度发现管道提炼出三个真正有效的评测维度（Failure Mechanism Encoding、Actionable Specificity、High-Risk Action Blacklist），并编码为"元技能"提示词，直接提升提取质量。

### 数学公式

**性能差计算公式：**
$$\Delta(E, M, \mathcal{D}) = \text{Perf}(M \mid \mathcal{S}_{E,M,\mathcal{D}}, Q^{\text{test}}_{\mathcal{D}}) - \text{Perf}(M \mid Q^{\text{test}}_{\mathcal{D}})$$

**提取效能（Extraction Efficacy）：**
$$\text{EE}(E, \mathcal{D}) = \frac{1}{|\mathcal{M}|} \sum_{M \in \mathcal{M}} \Delta(E, M, \mathcal{D})$$

**目标可进化性（Target Evolvability）：**
$$\text{TE}(M, \mathcal{D}) = \frac{1}{|\mathcal{E}|} \sum_{E \in \mathcal{E}} \Delta(E, M, \mathcal{D})$$

**层次化合并：**
$$U^{(0)} = U, \quad U^{(\ell+1)} = \bigl\{ \text{Merge}_E \bigl(u^{(\ell)}_{G(j-1)+1}, \dots, u^{(\ell)}_{Gj}\bigr) \bigr\}_j, \quad \text{直到 } |U^{(L)}| = 1$$

## 3. 实验怎么设计的？

### 数据集
五个跨领域任务：
- **ALFWorld**：具身家居任务，需要物理常识、探索和多步规划
- **SpreadsheetBench**：电子表格操作，涉及表格检查、公式推理、过滤和值编辑
- **SWE-bench-Verified**：真实软件工程任务，需要代码库理解、故障定位和补丁生成
- **SEAL-0**：网络搜索问答，需要检索、证据综合和多跳推理
- **BFCL-v4 (multi-turn subset)**：工具调用任务，需要函数选择、参数提取、类型匹配和多轮工具使用

### 基线方法
每个目标模型在无技能条件下的表现作为基线（Base）。评估数据按 1:1 划分为经验生成集和保留测试集。

### 评估指标
- **Δ**：技能注入后的性能变化（百分点）
- **EE**：提取效能（固定提取器，跨目标平均 Δ）
- **TE**：目标可进化性（固定目标，跨提取器平均 Δ）
- 每个评估重复 3 次，报告平均值

### 主要结果

![[2605.23899_consumption_transfer_page1.png|600]]

主实验矩阵（Table 1）的核心发现：

| 关键统计数据 | 数值 |
|:---|---:|
| 总体正迁移率 | 75% |
| 总体负迁移率 | 25% |
| 最低负迁移率领域 | SpreadsheetBench & SWE-bench (13%) |
| 最高负迁移率领域 | ALFWorld (47%) |
| GPT-5.4 在 SpreadsheetBench 的 TE | +9.66 |
| Gemini-3.1-FL 在 ALFWorld 的 TE | -1.59 |
| 最佳提取器 EE (SpreadsheetBench) | Gemini-3.1-FL: +5.86 |
| 最差提取器 EE (SpreadsheetBench) | GPT-5.4: +1.67（与基线执行能力最强形成对比） |

**五个领域的 TE 和 EE 完整数据：**

**ALFWorld:**
| Target | Base | GPT-5.4 | GPT-5.4-mini | Gemini-3.1-Pro | Gemini-3.1-FL | Qwen-3.5-35B | TE |
|---|---|---|---|---|---|---|---|
| GPT-5.4 | 68.66 | +1.49 | +6.47 | +7.46 | +4.98 | +4.23 | +4.93 |
| GPT-5.4-mini | 52.24 | +1.00 | +4.23 | +2.74 | +2.24 | +3.98 | +2.84 |
| Gemini-3.1-Pro | 87.56 | +0.50 | +0.75 | +0.00 | -0.75 | -1.24 | -0.15 |
| Gemini-3.1-FL | 51.99 | -2.49 | -1.24 | +1.49 | -2.49 | -3.23 | -1.59 |
| Qwen-3.5-35B | 57.21 | -1.99 | -3.48 | -0.75 | +0.50 | -1.00 | -1.34 |
| Qwen-3.5-9B | 36.07 | -2.49 | -2.99 | -1.24 | -1.99 | +0.25 | -1.69 |
| **EE** | | -0.66 | +0.62 | +1.62 | +0.42 | +0.50 | |

**SpreadsheetBench:**
| Target | Base | GPT-5.4 | GPT-5.4-mini | Gemini-3.1-Pro | Gemini-3.1-FL | Qwen-3.5-35B | TE |
|---|---|---|---|---|---|---|---|
| GPT-5.4 | 37.17 | +4.33 | +9.00 | +14.00 | +14.66 | +6.33 | +9.66 |
| **EE** | | +1.67 | +3.22 | +4.11 | +5.86 | +3.33 | |

**SWE-bench-Verified:**
| Target | Base | GPT-5.4 | GPT-5.4-mini | Gemini-3.1-Pro | Gemini-3.1-FL | Qwen-3.5-35B | TE |
|---|---|---|---|---|---|---|---|
| GPT-5.4 | 68.40 | +4.67 | +1.33 | +2.00 | +4.00 | +2.27 | +2.85 |
| Qwen-3.5-9B | 33.33 | -1.07 | +2.40 | -1.60 | +1.20 | +0.93 | +0.37 |
| **EE** | | +2.45 | +2.51 | +1.62 | +3.11 | +0.91 | |

**SEAL-0 (Web Search):**
| Target | Base | GPT-5.4 | GPT-5.4-mini | Gemini-3.1-Pro | Gemini-3.1-FL | Qwen-3.5-35B | TE |
|---|---|---|---|---|---|---|---|
| GPT-5.4 | 51.24 | +6.47 | +4.23 | +7.71 | +1.74 | +1.74 | +4.38 |
| Gemini-3.1-FL | 14.93 | +9.45 | +8.21 | +2.99 | -1.24 | +7.21 | +5.32 |
| **EE** | | +3.77 | +4.85 | -0.12 | +2.95 | +0.08 | |

**BFCL-v4 (Tool Calling):**
| Target | Base | GPT-5.4 | GPT-5.4-mini | Gemini-3.1-Pro | Gemini-3.1-FL | Qwen-3.5-35B | TE |
|---|---|---|---|---|---|---|---|
| GPT-5.4-mini | 53.50 | +3.92 | +6.16 | +7.56 | +5.18 | +2.94 | +5.15 |
| **EE** | | +3.10 | +4.25 | +1.87 | +3.38 | +1.84 | |

## 4. 消融实验与结论

### 消融设计

**1. 经验组成分析（Section 5.1）**
- 固定提取器 GPT-5.4-mini，操控经验池中成功/失败轨迹的比例（100%/75%/50%/25%/0%）
- 在三个领域（SpreadsheetBench、SWE-bench-Verified、ALFWorld）的三个目标上评估

![[2605.23899_experience_ratio_page1.png|600]]

**2. 技能格式分析（Section 5.2）**
- 将同一技能改写为四种格式：有序列表、无序列表、检查清单、散文体
- Friedman 检验：所有目标上格式效应均不显著（p > 0.34），而更换提取器在 5/6 目标上显著（p < 0.01）

**3. 文本可读性判断（Section 5.2）**
- 用 GPT-5.4 作为模拟人类裁判，仅看技能文本判断哪个更好
- 在 151 对高差异技能对（δ > 0.5%）上，判断准确率仅 46.4%（随机水平）

**4. 元技能干预（Section 6）**
- 对比原始提取器 vs. 纹理合理性提示词 vs. 验证过的实用性提示词

![[2605.23899_meta_skill_slope_page1.png|600]]

### 关键结论

**经验阶段：**
- 纯失败池始终表现最差，成功轨迹是技能提取的基础
- 最优成功/失败比例因领域而异：SpreadsheetBench 偏好更多成功，SWE-bench 在大部分成功时峰值，ALFWorld 在失败为主的池中表现最好
- 原因：ALFWorld 中失败尝试揭示无效动作和死胡同状态，失败轨迹意外地富含信息量

**提取阶段：**
- 技能格式不影响效用（排版好看与否与效果无关）
- 文本可读性与实际效用背道而驰：在 δ >= 5% 的高差异对上，裁判选对更高 Δ 技能的比例仅 15.8%
- 定性地看，好技能提供"具体失败机制+可执行补救措施"，差技能只是"通用程序性建议"

**消费阶段：**
- 技能跨消费者迁移高度不对称：同一技能对 GPT-5.4 可能有效，对 Gemini-3.1-FL 可能有损
- 提取能力和消费能力是两种独立的本领，与模型规模无关

**元技能干预：**
- 纹理合理性提示词：平均 -0.59 pp，在 9 个格中 6 个降低了性能
- 验证过的实用性提示词（三个维度）：平均 +1.55 pp，全部 9 个格都提升
- 最大收益在 SpreadsheetBench：+2.3 到 +3.7 pp

## 5. 借鉴价值

### 对该领域的贡献
1. **首次全生命周期系统研究**：首次将技能三阶段（经验生成、提取、消费）纳入统一评估框架，揭示了许多之前被忽视的现象。
2. **诊断性发现**：75% 正迁移/25% 负迁移的定量证据；发现提取能力与消费能力正交；证明文本可读性不能预测效用。
3. **可操作的工具**：验证过的三维度实用性评测标准 + 元技能提示词，可以直接插入任何提取器的系统提示词中。

### 横向对比

| 维度 | 本文 | [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills\|SkillEvolBench]] | [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills\|SKILL-DISCO]] | [[MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation\|MUSE-Autoskill]] |
|---|---|---|---|---|---|---|
| 研究范围 | 全生命周期（经验→提取→消费） | 技能进化评估（演化阶段） | 轨迹到技能的提取方法 | 技能创建+记忆管理+评估 |
| 评估方法 | 以效用为唯一标准（Δ） | 演化阶段基准 | 下游任务性能 | 自我进化循环 |
| 提取器研究 | 系统对比 5 个提取器 x 6 个目标 | 侧重评估而非提取 | 单一提取方法 | 单一自我进化管线 |
| 负迁移分析 | 重点分析，25% 比例 | 未深入 | 未深入 | 未深入 |
| 可操作改进 | 元技能提示词（即插即用） | 基准设计 | 提取方法 | 进化框架 |
| 领域覆盖 | 5 个领域（具身/电子表格/代码/搜索/工具） | 针对特定场景 | 针对性任务 | 多领域 |

### 局限性
1. 仅研究单次提取-消费循环，未探索多轮迭代进化（self-evolving）场景
2. 技能为单一领域级技能，未研究多技能组合和技能库管理
3. 提取框架采用极简设计，实际生产环境可能使用更复杂的 pipeline，通用性可能受限
4. 元技能仅从三个维度构建，可能存在更多未发现的效用维度
5. 未涉及技能检索和编排（retrieval and orchestration）问题

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]：关注技能演化阶段的基准评估
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]]：提出轨迹到技能的具体提取方法
- [[MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation|MUSE-Autoskill]]：自我进化智能体的技能创建与评估

### 对比分析

本文与三篇已有笔记的关系：

- **SkillEvolBench** 关注技能从情境记忆到程序性技能的演化过程，建立了演化阶段的评估基准。本文则更进一步，将演化过程拆解为经验生成、技能提取、技能消费三个可独立分析的生命周期阶段，并通过大规模交叉实验揭示各阶段的关键影响因素。两者的关系是：SkillEvolBench 定义了"演化是否发生"，本文解释了"演化为什么有效/无效"。

- **SKILL-DISCO** 提出了一种具体的轨迹蒸馏方法，但只关注提取这一环节。本文则以蒸馏方法为起点，但将其置于更广阔的生命周期视角中，发现即使使用相同的提取方法，不同提取器产生的技能效用差异巨大，且这种差异不能由模型规模或基线能力解释。本文实际上为 SKILL-DISCO 类方法提供了"如何选择提取器"和"如何改善提取"的系统性指导。

- **MUSE-Autoskill** 关注闭环自我进化，但依赖单一进化管线。本文揭示了单次进化中大量存在的负迁移现象（25%），这意味着 MUSE-Autoskill 类方法在多轮迭代中可能累积不稳定性。本文的元技能机制可以作为 MUSE-Autoskill 的插件，在每次进化迭代中过滤低质量技能，降低负迁移风险。

### 位置定位
本文是 **memory-to-skill 领域的基础设施性工作**：它不提出新的提取方法，而是建立了一个"以效用为基准"的评估和分析框架，将整个领域从直觉驱动推向数据驱动。如果将其比作物理实验，SkillEvolBench 是"温度计"，SKILL-DISCO 是"一种加热方法"，而本文是"热力学定律"——揭示什么因素真正决定技能的有效性。

## 我的评价

**9.0/10** —— 本文是 memory-to-skill 领域迄今为止最全面、最系统的实证研究，其"效用即真理"的评估哲学和"诊断→干预"的闭环方法论值得所有后续工作借鉴。

## 相关论文
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]]
- [[MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation|MUSE-Autoskill]]
- Trace2Skill
- CoEvoSkills
- MemP

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.23899)
- [PDF](https://arxiv.org/pdf/2605.23899)
- [Code](https://aka.ms/SkillLens)