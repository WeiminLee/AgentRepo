---
date: "2026-08-11"
paper_id: "2608.07449"
title: "SkillProx: Self-Evolving Agent Skills via Proximal Textual Gradient Descent"
aliases: [SkillProx]
authors: "Mingxuan Zheng, Yujin Zhou, Chuxue Cao, Boqin Yin, Yuyao Zhang, Jiapeng Sun, Shuaishuai Gong, Sirui Han, Yike Guo"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill-evolution
  - proximal-gradient
  - closed-loop-diagnosis
  - utility-audit
  - skill-compression
  - forward-backward
quality_score: "8.3/10"
related_papers:
  - "SkillGrad_Optimizing_Agent_Skills_Like_Gradient_Descent"
  - "SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution"
  - "SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History"
  - "MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents"
  - "D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL"
  - "SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency"
  - "Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# SkillProx: Self-Evolving Agent Skills via Proximal Textual Gradient Descent

## 基础信息
- **论文ID**：2608.07449
- **作者**：Mingxuan Zheng, Yujin Zhou, Chuxue Cao, Boqin Yin, Yuyao Zhang, Jiapeng Sun, Shuaishuai Gong, Sirui Han, Yike Guo
- **机构**：香港科技大学（HKUST）、澳门大学
- **发布时间**：2026-08-07
- **会议/期刊**：arXiv (cs.AI, cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2608.07449) | [PDF](https://arxiv.org/pdf/2608.07449)
- **代码**：https://github.com/Steven011018/SkillProx

## 摘要

### 英文摘要
LLM agents increasingly adapt to recurring tasks by accumulating procedural knowledge in skills. These skills are lightweight, reusable textual artifacts that are loaded into the agent's context without weight updates. Recent methods refine skills through iterative task execution, failure diagnosis, and trajectory-guided text-space updates. However, existing frameworks lack explicit diagnosis--outcome feedback and treat deletion as a generic edit operation rather than a dedicated mechanism for consolidating accumulated knowledge. We introduce SkillProx, a proximal-gradient-inspired forward--backward framework that couples closed-loop diagnostic evolution with utility-aware proximal refinement. Motivated by a composite objective balancing task loss and skill complexity, the forward stage re-executes diagnosis-driven edits on the same task batch, rolls back regressions, and feeds measured outcomes into subsequent diagnoses. The backward stage decomposes the resulting skill into auditable knowledge units, estimates their contributions using a frozen leave-one-out utility audit, and applies validation-gated consolidation, demotion, or removal. Experiments on in-distribution and out-of-distribution benchmarks across multiple backbone LLMs show that SkillProx improves average accuracy by 3.0 percentage points over the strongest gradient-based baseline. Component ablations demonstrate the complementary effects of closed-loop diagnosis and proximal refinement.

### 中文翻译
LLM agent 越来越通过积累技能中的程序性知识来适应重复性任务。这些技能是轻量级、可复用的文本工件，在推理时加载到 agent 上下文中，不需要权重更新。最近的方法通过迭代任务执行、失败诊断和轨迹引导的文本空间更新来精炼技能。然而，现有关键方法缺乏明确的诊断-结果反馈，并将删除视为一种通用的编辑操作，而不是专门用于整合积累知识的机制。我们提出 SkillProx，一个受近端梯度启发的正向-反向框架，将闭环诊断进化与效用感知的近端精炼相结合。受平衡任务损失和技能复杂度的复合目标启发，前向阶段在同一任务批次上重新执行诊断驱动的编辑，回滚退化的编辑，并将测量到的结果反馈到后续诊断中。后向阶段将结果技能分解为可审计的知识单元，使用冻结的留一法效用审计估计它们的贡献，并应用验证门控的合并、降级或移除。在多个骨干 LLM 上的分布内和分布外基准测试中，SkillProx 相比最强的基于梯度的基线平均准确率提升 3.0 个百分点。组件消融实验展示了闭环诊断和近端精炼的互补效应。

## 1. 解决什么问题？

### 背景
LLM agent 在解决复杂任务时，越来越依赖 "技能"（skill）—— 轻量级的、可复用的文本工件，包含指令、代码模板、参考文档等，在推理时注入到 agent 上下文中，不需要修改模型权重。这些技能可以是手工编写的，也可以从 agent 的执行轨迹中自动合成。但 SkillsBench 等基准测试显示，一次性合成的技能在不同任务上的效果很不均匀，甚至可能带来负增益——因为一个技能构造时无法预见到它后续会遇到的各种场景。

### 问题是什么
现有技能进化方法（如 SkillGrad）存在两个关键局限性：

1. **未经验证的前向更新（Unverified Forward Updates）**：LLM 生成的诊断被当作有效的更新方向，不做验证就提交。诊断者说"应该这样改"，改完就提交，从来不重新执行确认这个修改是否真的提升了性能。诊断的语义合理性不能保证实际效果。

2. **无约束的技能膨胀（Unregulated Skill Growth）**：迭代打补丁让技能持续膨胀，但没有明确的机制来重新评估已积累的知识。结果技能中可能包含重复的指令、冲突的启发式规则、或者被错误泛化为可复用规则的任务特定解法，这些内容不仅增加文本复杂度，还会干扰有用知识。

核心问题：**如何将结果验证的前向诊断与结构感知的后向精炼耦合起来，使技能的任务能力和已积累的结构共同进化？**

## 2. 用了什么方法？

### 核心思想
SkillProx 受近端梯度下降（Proximal Gradient Descent, PGD）的启发，将技能进化形式化为一个**前向-后向框架**：前向阶段用闭环诊断进化来优化技能的任务性能（类似梯度下降中的梯度步），后向阶段用效用感知的近端精炼（Prox）来控制技能复杂度（类似 PGD 中的近端步）。两者协同工作，形成一个"诊断-验证-压缩"的完整循环。

### 方法架构
![[截屏2026-08-11 17.03.08.png|1039]]

**Figure 1 说明**：SkillProx 流水线。前向阶段迭代执行、诊断和修补当前技能，使用同批次重执行来接受有益的更新或回滚被拒绝的更新，并带结果反馈。在 K 次更新后，后向阶段在固定的验证集上审计知识单元的效用，并应用验证门控的合并、降级或移除。被接受的编辑产生最终技能 X*。

### 关键创新
1. **闭环前向诊断进化（Closed-Loop Forward Update）** — 每次诊断后，补丁必须在同一任务批次上重新执行并通过性能门控。如果补丁导致硬准确率或平均单元格准确率下降，则回滚并重试，最多尝试 3 次。被拒绝的编辑方向及其观测到的效果作为反馈传递给后续诊断。这打破了"写即提交"的开放循环，实现了诊断与结果的协同进化。

2. **冻结效用审计（Frozen Utility Audit）** — 将前向阶段得到的技能分解为可审计的知识单元（L2 章节、L3 参考文件），通过留一法（leave-one-out）在固定验证集上测量每个单元的边际效用。正效用表示移除后性能下降（该单元有用），负效用表示移除后性能反而提升（该单元有害或冗余）。

3. **验证门控的近端精炼（Validation-Gated Proximal Refinement / Prox）** — 受近端算子启发，对效用审计标记为负或零的候选单元，依次尝试合并（consolidate）、降级（demote）或移除（remove）。每次编辑必须满足：结构有效性、严格复杂度降低、验证硬准确率不下降（δh=0）、单元格准确率下降不超过 2%（δc=0.02），且累计压缩比不超过 10% 软阈值（ρ=0.10）。不合格的编辑被丢弃。

### 数学公式（Markdown LaTeX）

**复合优化目标**（概念性，非直接优化目标）：
$$
\min_{X \in \mathcal{X}} J_\lambda(X) := \mathcal{L}_\mathcal{T}(X) + \lambda \mathcal{G}(X), \quad \lambda \geq 0
$$

其中 $\mathcal{L}_\mathcal{T}(X)$ 是任务损失，$\mathcal{G}(X)$ 是技能文本复杂度，$\lambda$ 是权衡系数。

**标准近端梯度下降**（提供概念框架）：
$$
v_k = x_k - \eta \nabla f(x_k)
$$
$$
x_{k+1} = \text{prox}_{\eta\lambda g}(v_k) = \arg\min_x \left\{ \lambda g(x) + \frac{\|x - v_k\|^2_2}{2\eta} \right\}
$$

**前向门控条件**（接受/拒绝编辑）：
$$
\text{Gate}_{\text{fwd}}(\tilde{X}^{(j)}_k) = \mathbb{1}[H_{B_k}(\tilde{X}^{(j)}_k) \geq H_{B_k}(X_k)] \times \mathbb{1}[C_{B_k}(\tilde{X}^{(j)}_k) \geq C_{B_k}(X_k)]
$$

**单元边际效用**（留一法）：
$$
u^{\text{hard}}_i = H_V(X_f) - H_V(\text{Ablate}(X_f, q_i))
$$
$$
u^{\text{cell}}_i = C_V(X_f) - C_V(\text{Ablate}(X_f, q_i))
$$

**后向验证门控条件**：
$$
H_V(T_m) \geq H_V(X^{(m)}) - \delta_h, \quad \delta_h = 0
$$
$$
C_V(T_m) \geq C_V(X^{(m)}) - \delta_c, \quad \delta_c = 0.02
$$
$$
1 - \frac{\mathcal{G}(X^{(m)})}{\mathcal{G}(X_f)} < \rho, \quad \rho = 0.10
$$

## 3. 实验怎么设计的？

### 数据集
- **SpreadsheetBench Verified（IID）**：表格处理基准测试的人工验证子集，用于分布内评估。训练/验证/测试划分比例 2:1:8。
- **WikiTableQuestions（OOD）**：维基百科表格问答数据集，用于评估技能的域外泛化能力。
- **HiTab（OOD）**：层次化表格数据集，另一个域外评估基准。

### 基线方法
- **No Skill**：没有辅助技能，纯模型能力
- **Human Skill**：手工编写的技能作为基础
- **EvoSkill**：通过迭代失败分析发现和编辑技能
- **Trace2Skill**：从轨迹蒸馏技能
- **SkillOpt**：带文本学习率和保留集门控的技能优化
- **SkillGrad**：最相关基线，将技能包视为结构化参数，用轨迹级损失证据和文本梯度更新

### 评估指标
- **Hard Accuracy**：硬准确率，任务完全正确（所有测试用例全部通过）的比例
- **Mean Cell Accuracy**：平均单元格准确率，更细粒度的评估

### 主要结果

**Table 2: 三个骨干模型上的主要结果（三种基准测试）**

| 模型 | 方法 | Spreadsheet (IID) | WikiTQ (OOD) | HiTab (OOD) |
|------|------|:---:|:---:|:---:|
| Qwen3.5-4B | SkillGrad | 19.3 | 69.7 | 65.4 |
|  | **SkillProx** | **21.0** | **78.5** | **69.2** |
| Qwen3.5-27B | SkillGrad | 51.3 | 85.2 | 77.5 |
|  | **SkillProx** | **51.3** | **86.8** | **78.5** |
| Qwen3.6-27B | SkillGrad | 50.0 | 84.8 | 78.3 |
|  | **SkillProx** | **54.5** | **86.2** | **80.0** |

关键发现：
- SkillProx 在所有三个骨干模型上都将 Human Skill 基础转化为净正信号。在 Qwen3.6-27B 上，将基础技能从 36.7 提升至 54.5（+17.8 pp）。
- 在 IID 任务上，SkillProx 在所有三个骨干模型上取得最佳准确率，方差最低（如 ±0.5 vs ±7.6 for SkillOpt on Qwen3.6-27B）
- 在 OOD 任务上，SkillProx 展现出稳健的泛化能力，而 SkillOpt 在 OOD 上严重过拟合垮塌（如 4B 模型上 WikiTQ 仅 26.0，HiTab 仅 16.0）

## 4. 消融实验与结论

### 消融设计
在 Qwen3.6-27B 上，对两个核心组件分别做消融：

| 变体 | 均值±标准差 | Δ准确率 |
|------|:---:|:---:|
| w/o 闭环诊断（仅 Prox） | 53.0±1.0 | −1.5 |
| w/o Prox（仅闭环前向） | 52.0±1.0 | −2.5 |
| SkillProx（完整） | **54.5±0.5** | — |

**τ 阈值扫描**：在 5 个负阈值和 6 个正阈值上扫描 τ，发现 τ = −0.001 时达到最高准确率 52.3%，压缩率 25.7%。即使 τ = 0.050（移除 74.9% 内容），准确率仍保持在 51.0%。性能在压缩超过约 80% 后开始下降。

**模型规模与技能长度分析**：Qwen3.5-4B 的最终技能长度约比 27B 长 45%（40.4k vs 27.9k 字符），差异主要来自参考文件（25.6k vs 12.6k）。27B 模型的技能长度与 IID 硬准确率呈负相关（r = −0.628），表明更长的技能不一定更有效。

### 关键结论
1. **两个组件互补**：移除 Prox 的损失（−2.5 pp）大于移除闭环诊断的损失（−1.5 pp），但两者都不可或缺。完整方法方差最低（±0.5 vs ±1.0），说明两个组件稳定增益而非依赖有利初始化。
2. **闭环诊断稳定下尾而非提升上界**：10 个种子实验显示，闭环进化将硬准确率从 50.30±2.50 提升至 51.40±1.51，六个胜、两个平、两个负，其核心效果是稳定最差情况而非均匀提升上限。
3. **适度压缩反而提升性能**：在 Pareto 前沿上，多个 Prox 设置同时实现了更高的压缩率和更高的准确率，说明适度缩减可以移除重复规则和上下文干扰。
4. **更小的模型从 Prox 获益更大**：4B 模型比 27B 模型获得更强的 Prox 压缩（29.4% vs 19.0%），因为小模型在前向阶段更倾向于激进地写入。
5. **冻结审计与动态验证门控缺一不可**：审计识别候选，但部分负效用候选在动态验证中仍被拒绝，说明两者必须结合。

## 5. 借鉴价值

### 对该领域的贡献
1. **首次将近端梯度下降的概念引入技能进化**：将技能进化系统形式化为前向（任务性能优化）和后向（复杂度控制）的复合优化问题，提供了清晰的理论框架。
2. **闭环诊断-结果反馈**：通过同批次重执行和结果门控，将诊断从"语义合理"导向"结果有效"，直接解决了开放循环方法中"写了就提交"的问题。
3. **效用感知的知识合并机制**：将删除提升为专门的治理操作，而非通用编辑之一，通过留一法审计和验证门控实现选择性的知识合并、降级或移除。

### 横向对比
- **vs SkillGrad（最直接基线）**：SkillGrad 将技能视为参数，用文本梯度和动量更新，但前向诊断不验证效果、后向不压缩。SkillProx 在 SkillGrad 基础上增加了闭环验证和 Prox 后处理，平均提升 3.0 pp。
- **vs SkillOpt**：SkillOpt 有文本学习率和保留集门控，但 SkillProx 的闭环诊断（同批次重执行 + 回滚 + 重试）提供了更细粒度的在线验证，且在 OOD 上避免了 SkillOpt 的严重过拟合垮塌。
- **vs SkillHone**：SkillHone 关注跨会话的持续进化，通过持久决策历史保留诊断理由。SkillProx 更关注单次进化循环内的前向-后向优化，两者互补——SkillHone 解决"决策历史流失"，SkillProx 解决"验证缺失和技能膨胀"。
- **vs SkillReducer**：SkillReducer 对已有技能做路由压缩和 body 重构，目标是 token 效率。SkillProx 的 Prox 阶段也做压缩但目标不同——是效用驱动的知识合并而非静态压缩，且 Prox 是进化循环的一部分而非事后清理。
- **vs D2Skill**：D2Skill 构建双粒度技能库（任务级 + 步骤级）用于 Agentic RL，关注技能库的构建和维护。SkillProx 关注的是单个技能的进化过程，粒度不同。
- **vs MemSkill**：MemSkill 将记忆操作学习为可进化的技能，关注记忆系统。SkillProx 关注的是任务执行技能本身的进化，应用场景不同但方法论上有共鸣——都强调闭循环和效用评估。
- **vs Library Drift**：Library Drift 揭示技能库级别的积累退化问题，SkillProx 的 Prox 阶段可以在单个技能层面作为反漂移机制，但 SkillProx 主要解决的是单技能膨胀而非多技能库的检索退化。

### 局限性
1. **仅在一个领域验证**：所有实验都在表格处理（Spreadsheet Bench）领域，虽然包含 OOD 基准（WikiTQ、HiTab），但仍是同类型任务。在代码生成、网页操作、对话等更多领域的泛化尚未验证。
2. **计算开销较大**：前向阶段需要同批次重执行（最多 3 次尝试），后向阶段需要留一法评估（n 个单元 + 1 次基线），验证阶段也需要多次评估。总执行次数为 O((n+M)|V|)，在技能规模大时可能很昂贵。
3. **依赖验证集质量**：Prox 阶段依赖固定的验证集 V 进行效用审计和门控。如果验证集不能代表真实分布，可能会导致错误的合并决策。
4. **τ 阈值需要手动调优**：候选阈值 τ 需要手动选择，虽然有理论上的近似关系（λ_eff ≈ τ/̄c），但最佳 τ 值仍依赖经验扫描。
5. **留一法审计的近似性**：冻结效用审计假设各单元效用独立，但实际中知识单元之间存在交互效应，留一法可能无法完全捕捉这种交互。
6. **种子分析揭示方差较大**：10 种子实验中，闭环诊断在部分种子上仍出现负收益（2 个种子），说明方法对初始条件或数据划分仍有一定敏感性。

## 我的评价

**8.3/10** — 将近端梯度下降的思想优雅地迁移到技能进化领域，前向-后向框架设计清晰，闭环诊断是解决"验证缺失"的重要一步，Prox 阶段的效用审计和验证门控提供了实用的知识合-并机制。实验设计扎实，消融实验和 τ 扫描提供了丰富的分析。不足之处在于领域单一（仅表格处理）和计算开销较大，但在自进化智能体技能治理这个快速发展的子领域里，这是一个方法论上的重要贡献。

## 相关论文
- [[SkillGrad_Optimizing_Agent_Skills_Like_Gradient_Descent|SkillGrad]] — 最直接基线，也是文本梯度方法，SkillProx 在此基础上加入闭环验证和 Prox 后处理
- [[SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution|SkillOpt-Lite]] — 用零阶优化形式化技能优化，SkillProx 的 Prox 阶段与其有相似的收敛保障思路
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] — 关注跨会话持续进化，SkillProx 关注单次进化循环内优化，两者互补
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 记忆操作作为可进化的技能，方法论上共享闭循环和效用评估思想
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] — 双粒度技能库，关注技能库构建维护，粒度不同但有共同问题意识
- [[SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]] — 技能压缩优化，与 Prox 有部分重叠但目标不同（token 效率 vs 效用驱动知识合并）
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries|Library Drift]] — 技能库级别漂移，Prox 可作为单技能反漂移机制

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.07449)
- [PDF](https://arxiv.org/pdf/2608.07449)
- [代码（即将发布）](https://github.com/Steven011018/SkillProx)