---
date: "2026-08-04"
paper_id: "2607.27360"
title: "SkillMentor: LLM Agent Self-Evolution via Learning Blind-Spot Diagnosis"
authors: "Xiaoyi Bao, Yuanzhen Xie, Yunzhi Tan, Jinghang Gu, Zhongqing Wang, Chu-Ren Huang, Bo Hu, Zang Li"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 盲点诊断
  - RL训练
  - SkillMentor
quality_score: "8.0/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# SkillMentor: LLM Agent Self-Evolution via Learning Blind-Spot Diagnosis

## 基础信息
- **论文ID**：2607.27360
- **作者**：Xiaoyi Bao, Yuanzhen Xie, Yunzhi Tan, Jinghang Gu, Zhongqing Wang, Chu-Ren Huang, Bo Hu, Zang Li
- **机构**：The Hong Kong Polytechnic University, Platform and Content Group (Tencent), Soochow University
- **发布时间**：2026-07-29
- **会议/期刊**：arXiv preprint (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2607.27360) | [PDF](https://arxiv.org/pdf/2607.27360)

## 摘要

### 英文摘要
Agent self-evolution has primarily focused on learning how to act, while overlooking an equally important capability: learning to discover what an agent does not know. Existing approaches typically assume that failure discovery is given, focusing on how to repair failures once they are identified. We ask whether blind-spot diagnosis itself can be learned. We thus study diagnosis as an agent capability separate from execution, and exclude two alternative sources of progress: executor adaptation and human supervision. Under these constraints, performance cannot improve through executor updates or annotated examples, forcing all improvements to originate from the learned diagnostic capability. We propose SkillMentor, which trains a Mentor policy via reinforcement learning to generate diagnostic tasks, identify recurrent failure modes, and curate them into reusable corrective skills. Across AppWorld and BFCLv3, SkillMentor improves executor performance by an average of 44.2%. These results suggest that blind-spot diagnosis is a learnable capability, enabling self-evolution without updating executor weights or relying on human-curated data.

### 中文翻译
智能体自我进化主要集中在"学习如何行动"上，而忽略了一个同样重要的能力：学习发现智能体不知道什么。现有方法通常假设"发现失败"是给定的，只关注在失败被识别之后如何修复它们。本文提出一个关键问题：盲点诊断本身是否可以学习？因此，他们将诊断作为独立于执行的能力来研究，并排除了两种替代进步来源：执行器自适应和人类监督。在这些约束下，性能无法通过执行器更新或标注示例来提升，所有的改进都必须来自学习到的诊断能力。他们提出 SkillMentor，通过强化学习训练一个 Mentor 策略来生成诊断任务、识别重复失败模式，并将其整理为可复用的纠正技能。在 AppWorld 和 BFCLv3 上，SkillMentor 平均提升执行器性能 44.2%。这些结果表明，盲点诊断是一种可学习的能力，可以在不更新执行器权重或依赖人工标注数据的情况下实现自我进化。

## 1. 解决什么问题？

### 背景
智能体自我进化是当前 AI 研究的热点——让智能体在部署后自动发现自己的不足并改进自己。目前的主流方法大致分三类：一是直接训练执行器参数（如 SkillRL、SKILL0、AgentEvolver），让智能体学会更好地行动；二是管理外部知识库（如 SkillOS、SkillOPT），通过优化存储在知识库中的技能来提升性能；三是在推理时利用强模型进行反思（如 Reflexion、ReasoningBank）。但这些方法都有一个共同的前提假设：**"发现失败"这件事是自动完成的**——要么认定某个数据集/验证集切分已经暴露了问题，要么依赖人工标注来指明要修复什么。换句话说，它们都专注于"如何修复"，而忽略了"如何发现"。

### 问题是什么
本文要解决的核心问题是：**盲点诊断（blind-spot diagnosis）本身是否可以被学习？** 具体来说，一个智能体能否学会发现另一个智能体（执行器）的盲点——那些反复导致失败、但可以通过外部纠正技能来缓解的模式？这个问题之所以难，是因为：

1. **诊断与执行是两种不同的能力**——学会发现别人不会什么，和学会自己做什么，需要不同的学习目标。现有方法将两者混在一起，无法分离出诊断能力的贡献。
2. **盲点是动态变化的**——每修复一个盲点，执行器的失败分布就会改变，新的盲点随之浮现。诊断不是一次性的，而是需要持续适应的过程。
3. **在零人类监督条件下**——没有标注数据告诉系统"该修什么"，系统必须自己探索、发现、判断。

## 2. 用了什么方法？

### 核心思想
SkillMentor 的核心思想是：**训练一个独立的 Mentor 策略（通过强化学习）来主动发现执行器的盲点，并将诊断结果转化为可复用的纠正技能，形成一个"发现-修复-再发现"的正反馈循环。** 执行器（Executor）被冻结，不更新参数；所有改进都来自 Mentor 诊断出的外部技能库。

### 方法架构

![[f1_page1.png|800]]

> 图1：诊断与执行是两种不同的能力。为了隔离研究诊断能力，SkillMentor 冻结执行器并移除人工监督，使诊断成为唯一的改进来源。

![[f2-new_page1.png|800]]

> 图2：SkillMentor 整体架构。包含三个核心阶段：(A) 盲点发现（Blind-Spot Discovery），(B) 差距评估（Gap Evaluation），(C) 技能整理（Skill Curation），(D) 能力边界迁移（Capability Boundary Migration）。

**方法流程详解**：

**阶段 A：盲点发现（Blind-Spot Discovery）**
- Mentor 在环境（交互沙盒）中自由探索 K 步，生成一条探索轨迹
- 为保持多样性，Mentor 维护一个多样性缓冲区，避免探索收敛到狭窄的行为模式
- 从轨迹中合成 G 个候选诊断任务（每个任务都代表一个从环境交互中提炼出的挑战）

**阶段 B：差距评估（Gap Evaluation）**
- 对每个候选任务，让强参考模型（LLM Judge）和执行器（Executor）分别尝试执行
- 两者的得分差距定义为诊断差距：$r_{\text{disc}} = \delta_i = \max(0, s_i^{\text{M}} - s_i^{\text{E}})$
- 选择差距最大的任务进入下一阶段；如果差距低于阈值则跳过技能整理

**阶段 C：技能整理（Skill Curation）**
- Mentor 基于诊断出的任务、执行器的失败轨迹和已有技能库，生成 G 个候选技能
- 支持三种操作：ADD（新增）、UPDATE（更新）、MERGE（合并）
- 每个候选技能经过格式验证和执行器实用性验证，只有通过且改进超过阈值的技能才进入仓库
- 技能整理奖励：$r_{\text{curate}} = 0.3 \cdot f(c) + 0.7 \cdot \Delta$，其中 $f(c)$ 是格式合规分数，$\Delta$ 是执行器得分提升

**阶段 D：能力边界迁移**
- 推理时，执行器根据任务描述从仓库中检索匹配的技能，将其前置到提示中
- 随着技能积累，执行器的能力边界持续迁移，通过递减的诊断阈值来追踪

**训练目标**：使用 GRPO 联合优化发现奖励和整理奖励：
$$J_{\text{GRPO}}(\theta) = J_{\text{disc}} + J_{\text{curate}} - \beta D_{\text{KL}}(\pi_\theta \| \pi_{\text{ref}})$$

### 关键创新
1. **诊断作为可学习的能力** — 首次将"盲点诊断"本身形式化为一个强化学习问题，而非固定流程或强模型提示。这是对现有"假设诊断已给定"范式的重要突破
2. **发现-整理正反馈循环** — 通过联合优化发现和整理两个目标，形成"更好的发现 → 更好的技能 → 暴露新的盲点"的持续进化循环，而不是独立优化某一环节
3. **极简强模型依赖** — 强模型仅在训练时作为 LLM Judge 使用，部署时完全移除。相比其他方法（强模型承担多重角色），SkillMentor 的依赖最轻
4. **跨执行器可迁移** — 技能以可读的 Markdown 文件形式存储，弱执行器训练出的技能可直接迁移到强执行器上使用，无需重新训练

### 数学公式（Markdown LaTeX）
- 盲点定义：$b = (\mathcal{T}, c)$，其中 $\mathcal{T}$ 是任务，$c$ 是纠正技能
- 整体目标：$\max_{\theta} \mathbb{E}_{\pi_{\theta}}[\sum_{t}(r_{\text{disc}}(q_t) + r_{\text{curate}}(c_t))]$
- 诊断差距（发现奖励）：$r_{\text{disc}} = \delta_i = \max(0, s_i^{\text{M}} - s_i^{\text{E}})$
- 技能整理奖励：$r_{\text{curate}} = 0.3 \cdot f(c) + 0.7 \cdot \Delta$
- GRPO 训练目标：$$J_{\text{GRPO}}(\theta) = J_{\text{disc}} + J_{\text{curate}} - \beta D_{\text{KL}}(\pi_\theta \| \pi_{\text{ref}})$$

## 3. 实验怎么设计的？

### 数据集
- **AppWorld**：面向长程规划（long-horizon planning）的基准，测试智能体在复杂任务链中的表现。评估指标包括 Accuracy 和 Interaction Steps
- **BFCLv3**：面向精确函数调用（precise function calling）的基准，包含 Agentic、Multi-Turn、Single-Turn 和 Hallucination 等多个子指标

### 基线方法
所有基线共享同样的约束条件：执行器冻结，零人类标注数据。对比方法包括：
- **No Skill**：执行器不使用任何技能，纯基线
- **Reflexion**：通过推理时反思提取纠正知识
- **MemP**：基于记忆的提示方法
- **ReasoningBank**：维护推理知识库，在推理时检索
- **Qwen3.5-4B / Qwen3.6-Flash / DeepSeek-V4-Flash**：作为 Prompt-based Mentor，使用相同架构和技能格式但不进行 RL 训练，直接对比学习诊断 vs 固定提示的效果

### 评估指标
- **AppWorld**：Accuracy（任务完成准确率）和 Step（交互步数，越低越好）
- **BFCLv3**：Agentic（智能体完成率）、M-Turn（多轮对话）、S-Turn（单轮对话）、Hallu.（幻觉抵抗）、Avg Acc（综合平均准确率）

### 主要结果

![[composition_compare_page1.png|800]]

> 图5：不同执行器最终技能库构成对比。Qwen3.5-9B（5类29个技能）、Qwen3.5-4B（6类42个技能）、MiMo-7B（6类40个技能）。

**表1：AppWorld 和 BFCLv3 主要结果**

| 执行器 | 方法 | AppWorld Acc | AppWorld Step | BFCLv3 Avg Acc |
|-------|------|-------------|--------------|---------------|
| **Qwen3.5-9B** | No Skill | 0.300 | 21.0 | 0.478 |
| | SkillMentor (Qwen3.5-4B) | **0.410** | **18.5** | **0.682** |
| | DeepSeek-V4-Flash (prompt) | 0.379 | 19.2 | 0.635 |
| **Qwen3.5-4B** | No Skill | 0.244 | 24.1 | 0.402 |
| | SkillMentor (Qwen3.5-4B) | **0.351** | **22.7** | **0.596** |
| | DeepSeek-V4-Flash (prompt) | 0.335 | 22.9 | 0.552 |
| **DeepSeek-R1-Distill-Qwen-7B** | No Skill | 0.208 | 27.5 | 0.355 |
| | SkillMentor (Qwen3.5-4B) | **0.305** | **24.0** | **0.523** |
| | DeepSeek-V4-Flash (prompt) | 0.290 | 25.2 | 0.495 |

**关键发现**：
1. **平均提升 44.2%**：SkillMentor 在所有三个执行器上均显著优于 No Skill 基线
2. **学习胜过规模**：RL 训练的 4B Mentor 始终优于通过提示使用的 DeepSeek-V4-Flash（更大的模型），表明诊断能力不是模型规模的副产品
3. **弱执行器受益更大**：相对提升从 Qwen3.5-9B 的 36.7% 到 DeepSeek-R1-Distill-Qwen-7B 的 46.6%，弱的执行器暴露出更大的能力差距，提供了更多诊断机会

## 4. 消融实验与结论

### 消融设计

**4.1 发现-整理联合优化消融**

| 配置 | 发现 | 整理 | 共享参数 | Acc | Step |
|------|------|------|---------|-----|------|
| A (完整) | ✓ | ✓ | ✓ | **0.351** | **22.7** |
| B | - | ✓ | ✓ | 0.292 | 25.4 |
| C | ✓ | - | ✓ | 0.303 | 23.8 |
| D | ✓ | ✓ | - | 0.336 | 23.5 |

- **B（去掉发现奖励）**：准确率降至 0.292，降幅最大，说明发现是主要学习信号
- **C（去掉整理奖励）**：准确率降至 0.303，也显著低于完整模型
- **D（分离参数训练）**：准确率 0.336，落后于共享参数版本，说明两个目标共享表征更有效

**4.2 诊断阈值调度对比**
- 静态阈值 0.5、线性递减 0.5→0.2、线性递增 0.5→0.8
- 递减调度最终表现最佳（0.351），因为追踪了自然缩小的差距分布
- 递增调度过早饱和，静态调度逐渐失效

**4.3 跨执行器迁移**

![[library_actions_page1.png|800]]

![[library_growth_page1.png|800]]

> 技能库演化分析：左图显示 AppWorld 和 BFCLv3 上的技能数量（蓝色）和平均诊断差距（橙色），右图显示管理操作占比。

**跨执行器迁移矩阵（AppWorld Acc）**：
- 强→弱迁移：有限，因为强执行器暴露的盲点少，生成的技能库遗漏了弱执行器仍需要的程序性知识
- 弱→强迁移：高度有效，弱执行器暴露更多盲点，产生更全面的技能库，迁移后甚至接近强执行器自训练结果
- 所有迁移组合均超过 No Skill 基线

**4.4 阈值调度比较**

![[threshold_appworld_page1.png|800]]

![[threshold_bfcl_page1.png|800]]

> 三种阈值调度在 AppWorld（左）和 BFCLv3（右）上的结果对比。

### 关键结论
1. **发现与整理构成正反馈循环**：联合优化优于独立优化，两者共享表征更有效。发现提供主要学习信号，整理则巩固发现成果
2. **盲点是非平稳的（non-stationary）**：修复现有失败会持续重塑未来诊断应聚焦的方向，需要渐进式探索
3. **技能库演化呈现阶段特征**：早期以 ADD 为主，中期出现 UPDATE，后期出现 MERGE，表明从获取新技能转向精炼和整合已有知识
4. **弱执行器→强执行器迁移有效**：技能库包含可迁移的诊断知识，不限于特定执行器
5. **强模型依赖轻且稳健**：Flash 级 API 即可达到接近最优效果，成本仅为旗舰模型的 1/5 到 1/10

## 5. 借鉴价值

### 对该领域的贡献
1. **提出诊断作为独立能力** — 将"发现盲点"从固定流程提升为可学习的能力，这是智能体自我进化领域的重要视角转变
2. **形式化盲点诊断的 RL 框架** — 定义了盲点、诊断差距、发现-整理循环等概念，为该方向后续研究提供了理论框架和实验范式
3. **验证了零监督自我进化的可行性** — 在冻结执行器、无人工标注的条件下实现了显著的性能提升，降低了智能体自我进化的工程门槛
4. **可解释、可迁移的技能库** — 以可读的 Markdown 文件存储纠正知识，支持人工检查、编辑和跨模型迁移

### 横向对比
- **vs SkillRL / SKILL0 / AgentEvolver**：这些方法训练执行器参数，将诊断隐含在训练信号中。SkillMentor 冻结执行器，将诊断作为显式学习目标，使诊断过程可观察、可分析
- **vs SkillOS / SkillOPT**：这些方法依赖预定义的数据集划分或验证集来提供诊断信号。SkillMentor 在无任何标注的条件下自主发现盲点
- **vs Reflexion / ReasoningBank**：这些方法使用强模型在推理时通过提示进行诊断，诊断过程本身不通过学习改进。SkillMentor 通过 RL 训练 Mentor，使诊断能力随经验增长

### 局限性
1. **依赖强模型作为 Judge**：虽然依赖已最轻，但训练过程仍需要强模型提供参考轨迹和评分，无法完全脱离对强模型的依赖
2. **环境交互开销**：Mentor 需要在环境中自由探索来生成诊断任务，这可能在复杂、高成本环境中不现实
3. **技能召回机制**：论文未深入研究技能检索的精确性问题，技能库增大后检索噪声可能成为瓶颈
4. **仅验证了工具型任务**：实验在 AppWorld 和 BFCLv3 上进行，主要涉及 API 调用和函数调用类任务，在更复杂的开放式任务（如代码生成、创意写作）上的效果未知

## 我的评价

**8.0/10** — 这篇论文抓住了智能体自我进化中被忽视的关键环节——"诊断"本身，并提出了一个干净、优雅的解决方案。方法设计清晰，实验充分，消融深入。最大的亮点是将"发现别人不会什么"和"学会自己做什么"明确分离，这一视角对领域有重要启发。不足在于环境依赖性和仅验证了工具型任务。整体上是一篇高质量的论文，期待看到后续在更复杂场景中的扩展。

## 相关论文
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis|SkillRL: Skill Reinforcement Learning for Agent Self-Evolution]] — 训练执行器使用技能库，对比方法
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis|SkillOS: Skill Operation System for LLM Agents]] — 外部技能库管理，对比方法
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis|AgentEvolver: Autonomous Agent Evolution]] — 自我博弈训练执行器，对比方法
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis|Reflexion: Language Agents with Verbal Reinforcement Learning]] — 推理时反思，对比方法

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2607.27360)
- [PDF 下载](https://arxiv.org/pdf/2607.27360)
- [HTML 版本](https://arxiv.org/html/2607.27360v1)