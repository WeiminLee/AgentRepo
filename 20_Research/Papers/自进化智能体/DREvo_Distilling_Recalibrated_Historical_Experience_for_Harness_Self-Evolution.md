---
paper_id: "2607.26722"
domain: "自进化智能体"
tags: ["论文笔记", "自进化智能体", "harness-self-evolution", "skill-distillation", "DREvo", "AAAI-2027"]
quality_score: 8.5/10
date: 2026-08-11
---

# DREvo: Distilling Recalibrated Historical Experience for Harness Self-Evolution

> Hanghui Guo, Weijie Shi, Zhangze Chen, Shengxiang Xu, Yishu Wang, Yimei Zhang, Wangze Ni, Jia Zhu, Shimin Di
> Southeast University, HKUST, Zhejiang Normal University, Zhejiang University of Technology, Zhejiang University
> AAAI 2027

## 摘要

**English:** Harness plays a critical role in large language model agent performance, and building a high-performing harness requires substantial expert effort. Therefore, recent research has increasingly explored harness self-evolution, which iteratively proposes, evaluates, and improves harnesses using historical trial experience. However, accumulated historical experience does not always translate into stable search guidance, and performance often fluctuates substantially across evolution iterations, making it difficult to reliably discover high-performing harnesses under a limited evolution budget. We identify two limitations in how existing harness self-evolution methods leverage historical experience: (1) Lack of dynamic reassessment of whether historical experience remains valid for the current harness, and (2) Lack of explicit mechanisms for translating valid historical experience into actionable search directions. To address these limitations, we propose a new harness self-evolution method, named DREvo, which integrates function-level evidence anchoring, state-dependent evidence recalibration, and role-conditioned search intent distillation to determine which historical evidence remains valid and where the harness should evolve next. Under limited evolution budgets, DREvo exhibits smoother evolution trajectories, achieves the highest accuracy on all five benchmarks, and delivers average gains of 16.2% and 14.2% over the evaluated baselines on domain reasoning and agentic tasks, respectively.

**Chinese:** Harness（执行框架）在大语言模型智能体的性能中扮演关键角色，构建高性能 harness 需要大量专家经验。近期研究开始探索 harness 自进化，即利用历史试验经验迭代地提出、评估和改进 harness。然而，累积的历史经验并不总能转化为稳定的搜索指导，性能在进化迭代中经常大幅波动，使得在有限的进化预算下难以可靠地发现高性能 harness。本文识别了现有方法在利用历史经验时的两个局限：(1) 缺乏对历史经验在当前 harness 下是否仍然有效的动态评估；(2) 缺乏将有效历史经验转化为可执行搜索方向的显式机制。为此提出 DREvo，整合了函数级证据锚定、状态依赖证据校准和角色条件搜索意图蒸馏，以确定哪些历史证据仍然有效以及 harness 下一步应向何处进化。在有限进化预算下，DREvo 展现出更平滑的进化轨迹，在全部五个基准上取得最高准确率，在领域推理和智能体任务上分别比基线平均提升 16.2% 和 14.2%。

## 1. 解决什么问题？

**核心问题：Harness 自进化中历史经验动态失效导致的搜索不稳定问题。**

Harness（执行框架）定义了 LLM Agent 在执行时的运作方式，包括上下文构建、记忆管理、工具调用和输出解析等。构建高性能 harness 需要大量人力专家经验，因此研究者提出了 **harness 自进化**——通过迭代的 propose-evaluate-feedback 循环，利用历史试验经验自动优化 harness。

然而，作者发现一个关键现象：**历史经验不断累积，但准确率并不单调提升，而是在迭代间大幅波动**（Figure 1(a) 展示的 S2D、USPTO、Law 三个数据集上，full-history 和 compressed-history 两种策略均表现出非平稳的进化轨迹）。

通过分析，作者将问题归结为两个具体局限：

![[2607.26722_AAAI_motivation_page1.png|929]]
> Figure 1: (a) 全历史和压缩历史复用均表现出非平稳进化，准确率反复回归和恢复；(b) 两个核心问题：哪些经验仍然有效？下一步应如何进化？

**局限 1：What is still valid?（缺乏动态校准）**
- 历史经验具有高度**状态依赖性**。每条试验记录反映了在特定 harness 实现、执行结果和任务上下文下的组件修改效果。
- 随着进化推进，后续修改可能改变早期经验所依赖的组件状态，导致之前有效的修改失效，之前无效的方向反而变得可行。
- 现有方法通常将历史经验作为静态有效证据保存，缺乏对其在当前状态下适用性的显式校准。

**局限 2：Where to evolve next?（缺乏显式搜索意图）**
- 历史经验不仅是对过去的记录，更应是指导后续修改的证据。
- 一个 harness 通常包含多个相互关联的组件和大量代码，而历史经验包含异构证据。
- 简单地将全部历史经验或摘要暴露给 proposer，将修改决策留给了隐式推理，可能导致不稳定的进化方向。

## 2. 用了什么方法？

**DREvo** 包含三个核心组件，形成从原始日志 → 锚定证据 → 校准证据 → 搜索意图的完整管道：

![[2607.26722_AAAI_method_page1.png|981]]
> Figure 2: DREvo 框架总览：将历史证据锚定到函数级别，在当前 harness 状态下校准其有效性，并蒸馏为显式搜索意图。

### 2.1 Function-Level Evidence Anchoring（函数级证据锚定）

**目标：** 将粗糙的迭代级试验日志转化为细粒度、可定位到具体 harness 组件的证据单元。

**具体做法：**
1. **Harness 组件化表示：** 将 harness 表示为一组功能组件 $\mathcal{C}$（如工具使用、记忆管理等），每个组件对应一个函数实现 $f_c$。
2. **结构化日志解析：** 从试验日志 $\tau_t$ 中提取反馈 $\mathbf{o}_t=(\mathbf{g}_t,\mathcal{Q}_t,\mathcal{F}_t)$，包括全局统计、任务级结果和失败模式频率。
3. **函数级差异分析：** 计算 $h_{t-1}$ 到 $h_t$ 的行级代码 diff，将每个 diff hunk 映射到其所属的函数组件，识别修改的组件并收集代码变更 $\delta_{t,c}$。
4. **证据单元构建：** 对每个修改组件 $c$，构建证据单元 $e_{t,c}=(c,f_c,\delta_{t,c},\mathbf{o}_t,\Delta_t,\rho_e,w_e,p_t)$，其中：
   - $\rho_e$：二值极性（$+1$ 正向，$-1$ 负向），基于性能变化 $\Delta_t$ 判断
   - $w_e$：初始权重（单组件编辑 $1.0$，多组件编辑 $0.5$）
   - $p_t$：溯源指针

### 2.2 State-Dependent Evidence Recalibration（状态依赖证据校准）

**目标：** 动态评估历史证据在当前 harness 状态下的有效性，从两个维度进行校准。

**维度 1：历史可靠性 $r_t(e)$**
- **结果一致性 $\operatorname{cons}_t(e)$：** 衡量历史调用记录对当前证据极性的支持程度，由支持极性 $\rho_e$ 的性能变化绝对值加权
  $$\operatorname{cons}_t(e)=\frac{\sum_{j\in\mathcal{I}_t(e)}\mathbb{I}[\rho_j(e)=\rho_e]|\Delta_j(e)|}{\sum_{j\in\mathcal{I}_t(e)}|\Delta_j(e)|+\epsilon}$$
- **新鲜度 $\operatorname{fresh}_t(e)$：** 时间衰减，$\operatorname{fresh}_t(e)=0.9^{\,t-\ell_t(e)}$，其中 $\ell_t(e)$ 是最近记录所在迭代
- **综合：** $r_t(e)=\operatorname{cons}_t(e)\operatorname{fresh}_t(e)$

**维度 2：结构兼容性 $q_t(e)$**
- 将证据创建时的组件代码和当前 harness 中的对应组件代码分别解析为 AST
- 计算树编辑距离（Tree Edit Distance, TED）作为兼容性度量
  $$q_t(e)=1-\frac{\operatorname{TED}(T_e,T_t)}{|T_e|+|T_t|}$$
- 仅比较锚定组件，不相关组件的变化不影响兼容性

**最终校准权重：**
$$w_e=\frac{2r_t(e)q_t(e)}{r_t(e)+q_t(e)+\epsilon}$$
使用调和平均形式，可靠性 $r_t(e)$ 和兼容性 $q_t(e)$ 被视作联合必要条件——单方面高不能补偿另一方面的低。

### 2.3 Role-Conditioned Search Intent Distillation（角色条件搜索意图蒸馏）

**目标：** 将校准后的历史证据蒸馏为显式搜索意图，指定目标组件和修改方向。

**步骤 1：证据分区**
基于校准权重 $w_e$ 和阈值 $\theta=0.5$，将检索到的证据分为三个决策集：
- $\mathcal{X}_t$（可靠正向证据）：$w_e>\theta, \rho_e=+1$
- $\mathcal{A}_t$（可靠负向证据）：$w_e>\theta, \rho_e=-1$
- $\mathcal{T}_t$（低置信度证据）：$w_e\leq\theta$

**步骤 2：角色激活（Algorithm 1）**
定义四种搜索角色，按优先级选择：
| 角色 | 条件 | 含义 |
|------|------|------|
| **Exploit** | $\mathcal{X}_t\neq\varnothing$ | 强制遵循可靠正向经验，继承或精炼已验证的修改 |
| **Avoid** | $\mathcal{A}_t\neq\varnothing$ | 避免已知有害的修改方向，保持其他搜索空间开放 |
| **Retest** | $\mathcal{T}_t\neq\varnothing$ | 将低置信度证据作为非绑定参考，proposer 自主决定 |
| **Explore** | 无证据或 Retest 失败 | 无证据约束，自由确定修改方向和组件 |

**步骤 3：搜索意图蒸馏**
将当前迭代的失败模式 $\mathcal{F}_t$ 和角色关联证据蒸馏为显式搜索意图 $s_t$：
$$s_t=G(a_t,\mathcal{F}_t,\mathcal{Z}_t^{a_t}),\qquad h_{t+1}\sim\mathcal{P}(\cdot\mid h_t,s_t)$$
其中 $G$ 根据角色语义实例化，将失败模式和角色关联证据转化为目标组件和修改方向。

## 3. 实验怎么设计的？

### 3.1 任务与数据集

| 类别 | 数据集 | 任务 | 评估指标 |
|------|--------|------|----------|
| 领域推理 | USPTO | 化学反应预测 | 准确率 |
| 领域推理 | Symptom2Disease (S2D) | 医疗诊断 | 准确率 |
| 领域推理 | Law | 法律推理 | 准确率 |
| 智能体任务 | Terminal-Bench 2.0 (TB2) | 终端交互（Easy/Med/Hard） | 成功率 |
| 智能体任务 | SWE-Bench Verified | 代码修复（8个仓库） | 成功率 |

### 3.2 基线方法

**领域推理：** Naive、Few-Shot (8/32/all)、MCE、ACE、Meta-harness
**智能体任务：** OpenHands、Terminus-KIRA、Terminus-2、Mini-SWE-Agent、Claude Code、AHE、Meta-harness

### 3.3 模型与进化设置

- **Proposer（生成 harness）：** Claude Opus 4.6（1M-token 上下文窗口）
- **Evaluator（评估 harness）：** GPT-OSS-120B（领域推理）/ DeepSeek-V4-Flash（智能体任务）
- **进化迭代：** 20 轮（领域推理）/ 10 轮（智能体任务）
- **每轮候选：** 3 个（领域推理）/ 2 个（智能体任务）

### 3.4 主要结果

**总表（Table 1）：**

| 方法 | USPTO | S2D | Law | TB2 | SWE-Bench |
|------|-------|-----|-----|-----|-----------|
| Meta-harness | 14.0 | 86.8 | 45.0 | 29.2 | 38.6 |
| ACE | 16.0 | 77.8 | 29.0 | -- | -- |
| AHE | -- | -- | -- | -- | 61.8 |
| **DREvo (Ours)** | **25.0** | **89.2** | **49.0** | **42.7** | **67.6** |
| 超越第二优 | +9.0 | +2.4 | +4.0 | +7.9 | +0.8 |

**发现：** DREvo 在所有 5 个基准上取得最高准确率，平均提升 16.2%（领域推理）和 14.2%（智能体任务）。

**细粒度分析（Table 2）：**
- TB2 上，DREvo 在 Easy 任务上持平最佳，在 Medium（49.1%）和 Hard（26.7%）任务上均取得最高成功率，且 Hard 任务上的领先幅度（+10.0）大于 Medium（+7.3），表明**任务越复杂，DREvo 的效果越显著**。
- SWE-Bench 上，DREvo 在 8 个仓库组中的 5 个上排名第一或并列第一，**整体提升非单一仓库驱动**。

## 4. 消融实验与结论

### 4.1 组件消融（Table 3）

| A | R | D | USPTO | S2D | Law | TB2 |
|---|---|---|---|---|---|---|
| x | x | x | 12.0 | 78.8 | 34.0 | 29.2 |
| v | x | x | 20.0 | 81.1 | 37.0 | 29.2 |
| v | v | x | 23.0 | 86.3 | 39.0 | 35.9 |
| v | x | v | 18.0 | 84.0 | 42.0 | 37.1 |
| **v** | **v** | **v** | **25.0** | **89.2** | **49.0** | **42.7** |

**A=锚定, R=校准, D=蒸馏**

**结论：**
- **A 单独使用**：在领域推理上提升 8.0/2.3/3.0 点，但 TB2 无变化（仅锚定不够）
- **A+R**：全部四个结果提升，TB2 提升 6.7 点（校准有效）
- **A+D（无 R）**：在 Easy 任务上达 100%，Hard 达 26.7%，但总体落后于完整模型
- **A+R+D**：所有基准上最强，TB2 比 A+D 高出 5.6 点（三个组件互补）

### 4.2 进化轨迹分析（Figure 3）

![[2607.26722_acc_ctx_page1.png|800]]
> Figure 3: DREvo vs Meta-harness 在领域推理任务上的准确率和上下文大小对比

- DREvo 在早期迭代快速提升，进化轨迹更平滑，大幅振荡更少
- DREvo 的 proposer 上下文保持在约 2.9K tokens（结构化搜索规格的额外开销可控）
- Meta-harness 上下文超过 5.3K tokens 时准确率大幅波动
- DREvo 的改进**不是通过暴露更多历史信息或更好的上下文压缩实现的**

### 4.3 状态漂移鲁棒性分析（Figure 4）

![[2607.26722_aaai_fig_controlled_state_drift_page1.png|800]]
> Figure 4: 受控组件状态漂移下的性能变化。Drift 扰动目标组件，保持历史证据不变。Blind Reuse 不进行状态校准直接使用证据。

- 在 16 种设置（4 种漂移类型 × 4 个基准）中：
  - **盲用证据：** 平均下降 5.3 点，仅 2/16 设置保持或提升
  - **DREvo：** 平均提升 0.6 点，11/16 设置保持或提升
- 最大差距出现在 S2D 的 prompt 漂移下：从 -10.0 提升到 +6.0
- 虽然在 retrieval 和 LLM-call 漂移下仍有退化，但 DREvo 始终减轻了过时证据的负面影响

## 5. 借鉴价值

### 贡献

1. **问题识别：** 首次系统识别了 harness 自进化中的**非平稳搜索行为**，并将其归因于**历史经验动态失效**和**搜索意图缺失**两个根本问题。
2. **方法论创新：** 提出了完整的**证据锚定 → 校准 → 蒸馏**管道，将隐式的历史经验利用转化为显式、可追踪的搜索决策过程。
3. **状态校准机制：** 结合历史可靠性（结果一致性 + 新鲜度）和结构兼容性（AST 树编辑距离）的双维度校准，为评估历史经验的有效性提供了可计算的方法。
4. **角色化搜索策略：** 通过四种搜索角色（Exploit/Avoid/Retest/Explore）将证据分区策略化为搜索意图，实现了探索-利用的显式平衡。
5. **实验验证：** 在 5 个多样化的基准上，包括领域推理和智能体任务，均取得最佳结果。

### 横向对比

| 方法 | 核心思想 | 是否锚定 | 是否校准 | 搜索意图显式化 |
|------|---------|---------|---------|---------------|
| **Meta-harness** | 压缩历史摘要复用 | 否（迭代级） | 否（静态复用） | 否（隐式推理） |
| **ACE** | 进化 playbook 积累策略 | 否（playbook 级） | 否 | 部分（策略积累） |
| **AHE** | 轨迹蒸馏 + 可验证反馈 | 否（轨迹级） | 否 | 否（隐式） |
| **SkillHone** | 从 agent trace 提炼 skill | 否（trace 级） | 否（静态 skill） | 部分（skill 复用） |
| **SkillProx** | 代理 skill 的渐进式更新 | 是（skill 级） | 部分（skill 更新） | 部分（skill 选择） |
| **Branch2Skill** | 搜索回溯式 skill 提取 | 否（branch 级） | 否 | 否 |
| **DREvo (Ours)** | 函数级证据校准蒸馏 | 是（函数级） | 是（双维度校准） | 是（角色化搜索意图） |

对比中，DREvo 最独特的贡献在于：
- **证据粒度：** 函数级锚定比迭代级、轨迹级更细粒度，可定位到具体组件
- **校准机制：** 双维度校准（历史可靠性 + 结构兼容性）是其他方法没有的
- **搜索意图显式化：** 通过角色蒸馏将证据转化为搜索指令，而非让 proposer 隐式推断

### 局限性

1. **跨组件证据校准不足：** 当前校准仅评估单个证据锚定组件的状态变化，但 harness 组件间存在交互，修改一个组件可能影响其他组件上证据的有效性。作者在 Future Work 中承认了这一点。
2. **角色选择策略固定：** 当前的角色激活策略（Algorithm 1）基于简单优先级规则，在更长进化视野下可能需要更自适应的角色选择策略。
3. **AST 比较的局限性：** 树编辑距离作为结构兼容性的代理，可能无法捕捉语义等价但结构不同的代码变化。
4. **单组件编辑假设：** 方法鼓励单组件修改以简化归因，但实际中可能需要多组件协同修改。
5. **计算开销：** 每轮都需要进行 AST 解析、树编辑距离计算和证据检索，虽然 proposer 上下文保持较小，但整体开销可能高于简单方法。

## 6. 与已有笔记的对比分析

### 6.1 vs SkillHone

**SkillHone** 从 agent trace 中提炼 skill（策略知识），聚焦于如何从执行轨迹中提取可复用的高层策略。DREvo 则聚焦于 **harness 代码级**的修改证据校准，两者在抽象层级上不同：
- SkillHone：trace → skill（行为策略抽象）
- DREvo：log → function-anchored evidence → search intent（代码修改证据）

**共同点：** 都关注历史经验的有效利用；不同点在于 DREvo 更强调**证据的动态校准**（状态变化后旧证据可能失效），而 SkillHone 的 skill 一旦提取通常被视为静态知识。

### 6.2 vs SkillProx

**SkillProx** 提出代理 skill 的渐进式更新（proximal updates），通过限制 skill 更新的幅度来保持稳定性。DREvo 的校准机制和 SkillProx 的渐进更新有相似动机——都试图避免过度激进的修改导致性能退化。

**关键差异：**
- SkillProx 的稳定性通过**更新幅度约束**实现（proximal），DREvo 通过**证据有效性评估**实现（recalibration）
- SkillProx 关注 skill 的渐进优化，DREvo 关注每次迭代中修改方向和证据的匹配
- DREvo 的搜索意图蒸馏提供了更细粒度的搜索方向控制

### 6.3 vs Branch2Skill

**Branch2Skill** 在搜索树中维护分支，回溯后提取 skill。DREvo 和 Branch2Skill 都关注历史经验的管理，但方向不同：
- Branch2Skill 关注**搜索空间的维护**（分支回溯、多个搜索路径）
- DREvo 关注**证据的时效性校准**（同一路径上的证据更新）

**互补性：** 两者可以结合——在 Branch2Skill 的分支搜索框架中，使用 DREvo 的证据校准机制来评估每个分支上历史经验的有效性。

## 我的评价

**质量评分：8.5/10**

**优点：**
1. **问题定义清晰：** 非平稳搜索行为是 harness 自进化中实际存在的关键问题，本文首次系统识别。问题定位精准，motivation 强。
2. **方法逻辑完整：** 从锚定到校准到蒸馏，形成了完整的证据管理管道，三个组件环环相扣，逻辑自洽。
3. **实验充分：** 5 个差异化基准 + 细粒度分析 + 消融 + 漂移鲁棒性，验证了每个组件的贡献和整体效果。
4. **写作质量高：** 从问题识别到方法设计到实验验证，论证链条清晰，公式推导严谨。
5. **实用价值：** 在有限预算下显著提升搜索稳定性，有实际部署价值。

**不足：**
1. **跨组件交互未建模：** 校准仅针对单个组件，但 harness 组件间可能存在交互效应，一个组件上的证据变化可能影响其他组件的证据有效性。
2. **角色选择策略过于简单：** 当前 Algorithm 1 基于固定优先级，没有考虑长期搜索策略的自适应调整。
3. **AST 比较的代价：** 树编辑距离计算复杂度较高，可能影响大规模 harness 的进化效率。
4. **对比基线不够全面：** 缺少与 AutoHarness、Self-Harness 等近期方法的直接对比。
5. **泛化性讨论不足：** 实验集中在特定 LLM（Claude Opus 4.6）作为 proposer，其他 LLM 作为 proposer 的效果未探讨。

**总体评价：** 本文方法是 harness 自进化领域的重要进展，解决了实际痛点（搜索不稳定），方法论扎实。证据校准的"双维度"设计（历史可靠性 + 结构兼容性）是亮点，搜索意图蒸馏的"角色化"策略使探索-利用平衡显式化。虽然存在跨组件交互等未解决的问题，但整体贡献在 AAAI 2027 中属于高质量论文。与已有 SkillHone/SkillProx/Branch2Skill 笔记的方法相比，DREvo 在**证据治理**（谁有效、何时失效）方面提供了独特的视角。

## 相关论文

- [[Meta-harness_End-to-end_Optimization_of_Model_Harnesses|Meta-harness: End-to-end Optimization of Model Harnesses]] (Lee et al., 2026)
- [[SkillHone|SkillHone: 从 agent trace 中提炼策略知识]]
- [[SkillProx|SkillProx: 代理技能的渐进式更新]]
- [[Branch2Skill|Branch2Skill: 搜索回溯式 skill 提取]]
- ACE: Agentic Context Engineering (Zhang et al., 2025)
- AHE: Agentic Harness Evolution (Lin et al., 2026)
- MCE: Meta Context Engineering via Agentic Skill Evolution (Ye et al., 2026)
- AutoHarness: Synthesizing Task-Specific Constraint Code (Lou et al., 2026)
- Self-Harness: Adapting to Foundation Model Requirements (Zhang et al., 2026)

## 外部资源

- arXiv: [2607.26722](https://arxiv.org/abs/2607.26722)
- PDF: [https://arxiv.org/pdf/2607.26722](https://arxiv.org/pdf/2607.26722)
- 代码（匿名）：https://anonymous.4open.science/r/DREvo-E89D
- DOI: [10.48550/arXiv.2607.26722](https://doi.org/10.48550/arXiv.2607.26722)