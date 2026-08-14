---
date: "2026-08-06"
paper_id: "arXiv:2608.01678"
title: "Progressive Agent Skill Generation via Reinforcement Learning (Skill-α)"
authors: "Junhao Shen, Zhanqiu Zhang, Yiwen Guo, Hong Cheng"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill-generation
  - reinforcement-learning
  - rollback-reward
  - trace-to-skill
  - GRPO
  - skill-editing
quality_score: "8.8/10"
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# Progressive Agent Skill Generation via Reinforcement Learning (Skill-α)

## 基础信息
- **论文ID**：arXiv:2608.01678
- **作者**：Junhao Shen, Zhanqiu Zhang, Yiwen Guo, Hong Cheng
- **机构**：--（源码 `.tex` 未提取到 affiliation 字段）
- **发布时间**：2026-08-03
- **会议/期刊**：ICLR 2026 投稿模板（`iclr2026_conference.sty`）
- **链接**：[arXiv](https://arxiv.org/abs/2608.01678) | [PDF](https://arxiv.org/pdf/2608.01678) | [代码](https://github.com/ejhshen/skill-alpha)

## 摘要

### 英文摘要
Recent large language model agents often use external skills as modular procedural units that condition inference and improve complex task solving. Existing skill generation methods largely rely on heuristics or pipeline-style consolidation, which must be specially designed for different evidence sources. In contrast, learning-based approaches offer a more unified way to model skill generation across heterogeneous sources. However, learning-based skill generation remains challenging because skills lack a natural supervision signal based on relevance or correctness; their value can largely be determined only by whether they improve the behavior of the agent on downstream tasks. To address this challenge, we propose Skill-$\alpha$, a reinforcement learning method for progressively generating high-quality agent skills. Specifically, we formulate skill generation as a sequential editing process that decomposes skill construction into individually evaluable edits, and introduce a novel rollback reward that evaluates each edit by comparing downstream execution under the original and edited skills on an anchored query. Extensive experiments show that Skill-$\alpha$ generates more effective skills than methods based on heuristics or pipelines in both document-to-skill and experience-to-skill settings. Under the main GPT-4o worker, Skill-$\alpha$ improves average downstream success rates over the strongest skill-generation baseline by 3.3 points on CL-Bench and 6.7 points on tau2-bench.

### 中文翻译
近期 LLM 智能体常把外部技能（skill）当作模块化的程序单元，用来条件化推理、提升复杂任务求解。现有的技能生成方法大多依赖启发式或流水线式整合，必须针对不同的证据来源单独设计。相比之下，基于学习的方法能更统一地建模异构来源的技能生成。但基于学习的技能生成仍很困难，因为技能缺乏基于相关性或正确性的天然监督信号——它们的价值几乎只能通过"是否改善智能体在下游任务上的行为"来判断。为解决这一挑战，我们提出 Skill-α：一种通过强化学习逐步生成高质量智能体技能的方法。具体地，我们把技能生成形式化为一个**顺序编辑过程**，将技能构建分解为一个个可单独评估的编辑动作，并提出一种新的 **rollback reward（回滚奖励）**，通过在锚定查询（anchored query）上比较原始技能与编辑后技能的下游执行来评估每个编辑。大量实验表明，无论是 document-to-skill 还是 experience-to-skill 场景，Skill-α 都比基于启发式或流水线的技能生成方法更有效。在主要 GPT-4o worker 下，Skill-α 在 CL-Bench 上相对最强基线平均提升 3.3 个点、在 tau2-bench 上提升 6.7 个点。

## 1. 解决什么问题？

### 背景
LLM 智能体解决复杂任务时，一种实用的增强方式就是给它们**外部技能**——把"如何拆解任务、如何调用工具、如何检查中间结果"写成可复用的程序性模块，注入到推理过程中，而不需要重新训练模型。既然技能这么好用，一个关键问题就来了：**能不能自动生成高质量技能？** 技能来源有两类：一是文档/规则/任务描述（document-to-skill），二是成功或失败的执行轨迹（experience-to-skill）。

### 问题是什么
现有技能生成方法分成两条路，但都有硬伤：
- **启发式 / 流水线式**（如 AutoSkill、Ctx2Skill、Trace2Skill、SkillPro）：需要为不同证据来源**单独设计**流水线，且缺乏"每条证据应该如何改变技能"的明确指导。它们不是在学习，而是在照着写死的步骤整合。
- **学习式**（本文想走的路）：更统一，但卡在一个根本障碍上——**技能没有天然监督信号**。数学推理、网页搜索、记忆管理都能用准确答案或执行结果来评估，但一个技能写得好不好，只能通过"它让下游 worker 智能体表现变好还是变坏"来间接判断。一个写得很通顺的技能可能冗余、过分特化、甚至误导；一个很紧凑的编辑却可能大幅改善行为。这就是**基于执行的信用分配（execution-grounded credit assignment）**难题，也是学习式技能生成的核心障碍。

## 2. 用了什么方法？

### 核心思想
把技能生成从"一次性写出完整技能"改成**一系列局部的编辑决策**：给定当前技能草稿和新证据，生成器决定是**新增规则、修订含混规则、合并重叠内容、删除有害内容、还是保持不变**。然后用一个 **rollback reward** 给每个编辑打信号——把原始技能和编辑后技能放在**同一条锚定查询**上跑同一个下游 worker，用验证器对比两者的结果，从而把下游执行反馈归因到单个编辑上。这样技能生成就被转成了一个可训练的统一学习问题。

### 方法架构

![[2608.01678_overview.png|800]]]]

> 图1：Skill-α 总览。**左**：推理时，生成器顺序读取证据，对当前技能 $z_{t-1}$ 施加一系列局部编辑动作，从初始技能 $z_0$ 逐步生成最终技能 $z_T$。**右**：训练时，生成器从当前技能状态采样一组候选动作，构建对应的编辑后技能，在同一个证据相关的锚定查询上用基准专用验证器评估，得到的 rollback reward 用于 GRPO 更新。


**形式化**：技能编辑是逐步进行的——
$$A_t\sim\pi_\phi(\cdot\mid z_{t-1},x_t),\qquad z_t=\mathrm{Edit}(z_{t-1},A_t)$$
其中 $A_t$ 是条件于当前技能状态 $z_{t-1}$ 与证据 $x_t$ 的局部编辑动作。理想目标是最小化 fixed worker 在 held-out 查询上行为分布与教师分布间的 KL 散度：
$$\min_{\phi}\mathbb{E}_{}\left[D_{\mathrm{KL}}\!\left(p^\star_{\mathcal{M}}(\tau\mid q)\;\|\;\pi_{\psi}(\tau\mid z,q)\right)\right]$$

### 关键创新
1. **把技能生成形式化为顺序编辑决策问题** — 一次生成会纠缠抽象、去噪、冲突消解、压缩等多个操作，信用分配很弱；拆成局部编辑后，每个动作都能独立评估，同时统一了 document-to-skill 和 experience-to-skill 两种来源。
2. **rollback reward（回滚奖励）** — 核心训练信号。直接奖励"编辑后跑一次下游任务"不够，因为正确的答案可能来自 worker 自身能力或简单查询，而非这个编辑。rollback reward 把原始与编辑后技能放在**同一锚定查询**上对比，本地隔离出"这个编辑到底改变了什么"。公式为：
   $$R_{\mathrm{rb}}(A_t^{(i)})=\begin{cases}1, & \text{if } A_t^{(i)}\neq\text{Noop} \text{ and } r_{t,i}^{\mathrm{edit}} > r_t^{\mathrm{ctrl}}\\ 1, & \text{if } A_t^{(i)}=\text{Noop} \text{ and no other valid edit beats } r_t^{\mathrm{ctrl}}\\ 0, & \text{otherwise}\end{cases}$$
3. **五元编辑动作空间** $\mathcal{A}=\{\text{Create}, \text{Update}, \text{Merge}, \text{Prune}, \text{Noop}\}$ — 不只是**新增**，还包含**合并、删除、以及"不变"（Noop）**。消融证明：删除/合并（Merge/Prune）和合理的不变判断（Noop）都是技能库健康的关键，纯累积反而导致冗余冲突。
4. **GRPO 训练 + 结构化编辑策略** — 从 Qwen3-8B 初始化，先 SFT 预热（DeepSeek-V4-Pro 合成数据），再用 GRPO 优化，worker 保持 GPT-4o 固定。这使策略学习的是"局部编辑状态"而非完整的生成轨迹。

## 3. 实验怎么设计的？

### 数据集
- **CL-Bench**（document-to-skill）：4 个类别——Rule System Application、Procedural Task Execution、Domain Knowledge Reasoning、Empirical Discovery & Simulation。GPT-5.5 作为 LLM-as-judge 按任务专用 rubric 评估。
- **SpreadsheetBench**（experience-to-skill）：基于执行的表格操作。
- **tau2-bench**（experience-to-skill）：工作流技能复用，含 Airline、Retail、Telecom 三个子域。

### 基线方法
- **Document-to-skill**：No Skill、Anthropic Skill-Creator、Progressive Prompt Skill、Ctx2Skill、AutoSkill。
- **Experience-to-skill**：No Skill、Anthropic Skill-Creator、Progressive Prompt Skill、ExpeL、AWM、Trace2Skill、SkillX、SkillPro。
- 所有方法用**同一份** GPT-4o 轨迹池（source evidence），在 held-out 任务上评估；另测 cross-worker 转移到 Claude-Sonnet-4.5。

### 评估指标
**Pass rate（通过率 %）**：下游 worker 在 held-out 任务上的成功率。越高越好。

### 主要结果
**Document-to-skill（CL-Bench，GPT-4o）**：

| 方法 | Procedural Task | Avg. |
|------|----------------|------|
| No Skill | 4.30 | 8.57 |
| Anthropic Skill-Creator | 5.38 | 7.01 |
| AutoSkill | 3.23 | 6.37 |
| Ctx2Skill | 4.30 | 7.07 |
| **Skill-α** | **9.68** | **10.38** |

**Experience-to-skill（GPT-4o）**：

| 方法 | SpreadsheetBench | Airline | Retail | Telecom | tau2 Avg. |
|------|-----------------|---------|--------|---------|-----------|
| No Skill | 18.00 | 40.00 | 47.50 | 12.50 | 33.33 |
| SkillPro | 15.50 | 55.00 | 72.50 | 20.00 | 49.17 |
| **Skill-α** | **27.50** | **65.00** | **80.00** | **22.50** | **55.83** |

跨 worker 转移到 Claude-Sonnet-4.5 时 Skill-α 在 SpreadsheetBench、Airline、Telecom、tau2 平均上仍最佳或并列最佳（tau2 Avg. 70.33），证明学到的是可迁移的任务知识而非 worker 专属提示捷径。

## 4. 消融实验与结论

### 消融设计
四项消融，同一评估协议：
- **SFT only**：去掉 RL，只保留监督预热。
- **w/o rollback reward**：用直接 verifier reward 替代 rollback reward。
- **w/o Merge/Prune**：从编辑空间去掉合并与删除动作。
- **w/o Noop**：去掉"不变"动作，强制每步都修改技能。

### 关键结论
| Variant | CL-Bench Avg. | SpreadsheetBench | tau2 Avg. |
|---------|--------------|------------------|-----------|
| **Skill-α (full)** | **10.38** | **27.50** | **55.83** |
| SFT only | 3.46 | 15.50 | 44.17 |
| w/o rollback reward | 3.68 | 17.00 | 46.67 |
| w/o Merge/Prune | 4.74 | 20.00 | 39.17 |
| w/o Noop | 9.55 | 22.00 | 53.33 |

- **rollback reward 是关键**：去掉后性能骤降到接近 SFT only，说明它才是把"局部编辑"和"下游改善"绑定的信号。
- **删除/合并不可省**：w/o Merge/Prune 在 tau2 上掉到 39.17，证明技能构建需要显式的合并与删除，而不是无脑累积。
- **Noop 是校准动作而非偷懒捷径**：w/o Noop 仍较强（53.33），但 full 更好；训练动态图显示去掉 rollback reward 时动作分布被 Noop 主导（保守的不编辑策略），反证了弱信用分配会诱导不编辑。
- **渐进式生成**：对证据顺序鲁棒（shuffled/reverse 变化不大），但强依赖证据粒度——batch size=4 最优（27.50 / 55.83），1 或 8 都明显退化（太小 myopic 过度反应局部失败，太大信息过载削弱编辑聚焦）。

## 5. 借鉴价值

### 对该领域的贡献
**把"技能生成"从启发式流水线推向了可训练的统一学习范式**。核心贡献是 rollback reward——它解决了"技能没有天然监督信号"这一学习式技能生成的根本障碍，用锚定对比把下游执行的信用归因到单个局部编辑。这是 trace→skill 方向第一次系统地用 RL 学"如何编辑技能"，而非照流水线整合证据。

### 横向对比
- **vs 启发式/流水线（AutoSkill、Ctx2Skill、Trace2Skill、SkillX、SkillPro）**：它们为每种证据源单独设计流水线；Skill-α 用一个渐进编辑框架统一覆盖两种来源，且训练比反复用固定 prompt 更稳定（对比 Progressive Prompt Skill 的不稳定增益）。
- **vs 既有 trace→skill 结构派（SkillDisCo PFSM 子图、MIND-Skill 质量约束）**：三者都被"筛选/保留机制比生成机制更关键"这一共识驱动——Skill-α 用 Merge/Prune/Noop 动作显式实现筛选与保留，与 SkillDisCo 把 110 条技能压到 5 条、SkillPro 的 FIFO 消融是同一洞察，但走的是**学出来的编辑策略**而非人工设计规则。

### 局限性
1. **reward/verifier 接口仍是基准依赖的** — CL-Bench 用 GPT-5.5 rubric judge，SpreadsheetBench/tau2 用环境反馈，还没有通用型 verifier。
2. **技能表示是纯文本** — 未覆盖多模态技能格式。
3. **训练信号止步于局部 rollback 对比** — 未做更长程的、跨完整生成轨迹的训练信号。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（2026-07-27 深读，2606.26669）
- [[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills|Skill-Pro]]（非参数 PPO 学可复用技能）
- [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons|Trace2Skill]]（轨迹→可迁移技能）
- [[20_Research/Papers/AgentSkill/From_Agent_Failures_to_Text_Policies|From Agent Failures to Text Policies]]（失败→文本策略）

### 对比分析

| 对比维度 | Skill-α（本文） | SkillDisCo | Skill-Pro | 差异分析 |
|----------|----------------|------------|-----------|---------|
| 核心问题 | 从异构证据学出高质量技能 | 从成功轨迹提炼 PFSM 可执行技能 | 从经验非参数 PPO 学可复用技能 | **发散**：Skill-α 问"如何学编辑"，SkillDisCo 问"结构怎么表示"，Skill-Pro 问"如何学技能本身" |
| 方法范式 | RL 顺序编辑 + rollback reward | 蒸馏+编译（启发式五阶段流水线） | 非参数 PPO（KNN 检索经验） | **不同路径**：Skill-α 学出的编辑策略，SkillDisCo 是人工设计的流水线，Skill-Pro 是检索式 |
| 筛选/保留机制 | Merge/Prune/Noop 动作显式实现 | 技能库压缩（110→5条） | FIFO 消融证明保留机制关键 | **殊途同归**：三者都证明"筛选与保留"是技能库健康的关键，呼应领域共识 |
| 实验设计 | CL-Bench + SpreadsheetBench + tau2，跨 worker | ALFWorld + WebArena | tau2 等 | Skill-α 覆盖 doc+experience 双源，更全面 |
| 结论一致性 | 渐进编辑 + 删除合并优于纯累积 | 压缩结构优于碎片技能库 | 保留机制决定上限 | **互相支持**：与"筛选比生成更关键"共识完全一致 |

### 位置定位
- **本文在领域中的位置**：**已有路线的改进者 + 新范式的开创者**——在 trace→skill 的学习式分支上，第一个用 RL 把"编辑技能"本身训练出来，补齐了 SkillDisCo（结构）、MIND-Skill（质量约束）之外缺的"学习式"这条腿。
- **与已有论文的演进关系**：SkillDisCo（结构蒸馏）→ Skill-Pro（非参数学习）→ **Skill-α（RL 编辑学习）** 构成 trace→skill 的演进线，Skill-α 站在这条线最现代的端点。
- **后续研究方向**：结合 MIND-Skill 的质量约束（重建/结果/rubric 损失）与 Skill-α 的 rollback reward，构造"既学编辑又有可验证质量"的混合框架；或把 verifier 做成通用型，摆脱基准依赖。

## 我的评价

**8.8/10** — 用 rollback reward 系统解决了"技能无天然监督信号"的信用分配难题，把 trace→skill 从启发式流水线推入可训练的统一学习范式，与 SkillDisCo/MIND-Skill 背后的"筛选与保留机制更关键"共识相互印证。局限在 verifier 仍基准依赖、技能表示为纯文本。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 对比：结构蒸馏 vs 学习编辑，同属 trace→skill
- [[Skill-Pro_Learning_Reusable_Skills|Skill-Pro]] — 对比：非参数 PPO 学技能 vs RL 学编辑
- [[Trace2Skill_Distill_Trajectory-Local_Lessons|Trace2Skill]] — 引用：经验→技能基线
- [[From_Agent_Failures_to_Text_Policies|From Agent Failures to Text Policies]] — 引用：失败经验→文本策略

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.01678)
- [PDF](https://arxiv.org/pdf/2608.01678)
- [代码](https://github.com/ejhshen/skill-alpha)