---
date: "2026-05-05"
paper_id: "arXiv:2605.01293"
title: "Lifting Traces to Logic: Neuro-Symbolic Skill Induction"
authors: "Jie-Jing Shao, Haiyan Yin, Yueming Lyu, Xingrui Yu, Lan-Zhe Guo, Ivor Tsang, James Kwok, Yu-Feng Li"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - neuro-symbolic
  - skill-induction
  - trace-to-skill
  - logic-grounded
quality_score: "8.5/10"
pdf_path: "2605.01293.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# Lifting Traces to Logic: Neuro-Symbolic Skill Induction

## 基础信息
- **论文ID**：arXiv:2605.01293
- **作者**：Jie-Jing Shao, Haiyan Yin, Yueming Lyu, Xingrui Yu, Lan-Zhe Guo, Ivor Tsang, James Kwok, Yu-Feng Li
- **机构**：State Key Laboratory of Novel Software Technology, Nanjing University; Centre for Frontier AI Research, A*STAR Singapore; School of Intelligence Science and Technology, Nanjing University; Department of Computer Science and Engineering, HKUST; School of Artificial Intelligence, Nanjing University
- **发布时间**：2026-05-05
- **会议/期刊**：ICML 2026 (Proceedings of the 43rd International Conference on Machine Learning, Seoul, PMLR 306)
- **链接**：[arXiv](https://arxiv.org/abs/2605.01293) | [PDF](https://arxiv.org/pdf/2605.01293) | [本地PDF](2605.01293.pdf)

## 摘要

### 英文摘要
Foundation model-driven agents often struggle with long-horizon planning due to the transient nature of purely prompting-based reasoning. While existing skill induction methods mitigate this by distilling experience into state-blind parameterized scripts, they fail to capture the conditional logic required for robust execution in dynamic environments. In this paper, we propose Neuro-Symbolic Skill Induction (NSI), a framework that lifts interaction traces into modular, logic-grounded programs. By synthesizing explicit control flows and dynamic variable binding, NSI empowers agents to discover when and why to act. This paradigm enables efficient generalization, allowing agents to induce skills from few-shot examples and flexibly adapt to unseen goals. Experiments on a series of agentic tasks demonstrate that NSI consistently outperforms state-of-the-art baselines, empowering agents to self-evolve into architects of logic-grounded skills.

### 中文翻译
基于基础模型的智能体在长程规划中常常失败，原因是纯提示推理的短暂性。现有技能归纳方法虽然通过将经验蒸馏为状态盲的参数化脚本来缓解此问题，但无法捕获动态环境中鲁棒执行所需的条件逻辑。本文提出神经符号技能归纳（NSI），一种将交互轨迹提升为模块化、逻辑基程序的框架。通过合成显式控制流和动态变量绑定，NSI 使智能体能够发现**何时**以及**为何**行动。该范式支持高效泛化，使智能体能从少量示例中归纳技能，并灵活适应未见目标。在三类智能体任务上的实验表明，NSI 一致性地超越现有最优基线，使智能体自进化为逻辑基技能的建筑师。

## 1. 解决什么问题？

### 背景
大模型驱动的智能体在长程任务（如 ALFWorld 中的多步家庭操作、WebShop 中的多步购物、TextCraft 中的递归合成）中面临核心挑战：LLM 的上下文窗口有限，而纯提示推理（如 ReAct、Reflexion）的推理链是瞬时的——每次新任务都要从头推理，无法复用经验。这导致智能体在长程任务中频繁出现"规划崩溃"。

现有 skill induction 方法尝试将交互轨迹（traces）蒸馏为可复用的技能。但这些技能本质上是**状态盲的参数化脚本（state-blind parameterized scripts）**——它们只编码了"做什么"（what）和"怎么做"（how），缺失了"何时做"（when）和"为什么做"（why）的条件逻辑。在动态环境中，同一个子任务可能因环境状态不同而需要完全不同的处理流程。

### 问题是什么
**核心问题**：如何从少量交互轨迹中归纳出包含显式条件逻辑和动态变量绑定的可复用技能程序？

**为什么现有方法搞不定**：
1. **State-blind scripts**（如 ASI、AWM）：只记录动作序列，线性执行，无法处理"如果冰箱门关着就先打开"这类条件分支。
2. **纯文本记忆**（如 Reflexion、AWM）：没有结构化的控制流，无法做条件判断和循环。
3. **参数化技能**（如 ASI）：有参数但缺少逻辑基的条件分支，在状态变化时失效——论文揭示了一个关键的"表达能力缺口"（expressiveness gap）：ASI 在某些任务上甚至不如非结构化的文本记忆 AWM。

## 2. 用了什么方法？

### 核心思想
**将交互轨迹提升为带 First-Order Logic 基的模块化程序**。NSI 不把技能当作"动作序列"，而是当作一个包含条件分支、循环、动态变量绑定的逻辑程序。LLM 负责感知层（从原始观测中提取结构化状态），而符号解释器负责执行层（确定性执行控制流图）。这种神经符号分离设计让技能既有神经网络的灵活感知能力，又有符号系统的确定性推理能力。

### 方法架构

![[2605.01293_modular_evolution_page1.png|800]]

NSI 框架由三个核心层次构成：

**第一层：神经符号技能表示（Neuro-Symbolic Skill Representation）**

每个技能定义为一个三元组 $\pi_{\omega} = (\theta_{\omega}, \phi_{\omega}, G_{\omega})$：
- $\theta_{\omega}$：调用参数（技能名、输入变量、输出变量、文档字符串）
- $\phi_{\omega}$：神经基模块（LLM 作为语义感知器，将原始观测处理为结构化符号状态 $Z_t$，使用 First-Order Logic 谓词）
- $G_{\omega}$：符号执行图（DAG，编码条件分支和动态变量绑定，由符号解释器执行）

关键设计：**神经感知与符号执行分离**——LLM 处理模糊的状态估计，程序处理确定性决策。

**第二层：四种发明的节点类型**

![[2605.01293_skill_comparison.png|600]]

NSI 在技能合成中发明了四种逻辑基算子：
1. **DataOp**（动态变量绑定）：使用 FOL 谓词查询符号世界状态，如 `select_one(x, is_type(x, 'apple') ∧ contains(loc, x))`，在执行前解析参数
2. **CheckOp**（条件分支）：评估状态谓词，如 `is_closed(fridge)`，决定执行流向
3. **LoopOp**（迭代控制流）：将重复子结构抽象为循环
4. **PrimitiveOp**（基元动作执行）：参数由共享作用域动态绑定

每个节点是独立模块，具有定义的变量接口，支持局部精化而无需全局重新生成。

**第三层：渐进式技能归纳（两阶段）**

**阶段一：轨迹内整合（Intra-Trajectory Consolidation）**
- 为每条示教轨迹合成一个"局部专家" $\pi_{\tau}$
- 通过迭代一致性检查-精化循环：扫描当前策略一致性失败的状态，进行结构整合——通常引入条件分支（CheckOp）来解决分歧
- 关键能力：即使从单条线性轨迹中也能发现潜在的分支逻辑

**阶段二：轨迹间合并（Inter-Trajectory Merging）**
- 贪心地将多个局部专家统一为全局技能 $\pi_{global}$
- 迭代识别最难的约束（覆盖最少的轨迹），通过基于 LLM 的 `Consolidate` 算子进行结构合并
- 更新仅在接受**可行性支配（Feasibility Dominance）**条件时生效：严格扩大覆盖范围同时保持一致性

**四种结构算子用于逻辑整合：**
1. **条件分支（Conditional Branching）**：通过谓词发明解决分歧路径（如插入 `if is_closed(fridge)` 统一不同轨迹）
2. **模块交叉（Modular Crossover）**：从捐赠技能中嫁接有用子图到全局技能，仅适配输入参数绑定
3. **变量提升（Variable Lifting）**：将硬编码常量转换为显式输入参数，通过发现跨轨迹的共享置换不变属性（如将 sink/basin 抽象为 "washable station"）
4. **循环折叠（Loop Folding）**：将重复的序列展开抽象为简洁的 LoopOp 节点

**在线技能进化：反射规划与技能打磨**

![[2605.01293_motivation_page1.png|800]]

当技能执行失败时，FailureNode 返回逻辑基诊断（如 `is_closed(fridge)`）。反射规划器使用此诊断反馈生成纠正计划。如果恢复成功，恢复轨迹作为新的条件分支嫁接到失败节点上——"生长"技能图。新子图最初为试探性（tentative），仅在持续成功后固化。如果恢复失败，更新技能的文档字符串以排除不可行上下文。

### 方法总览图

![[2605.01293_over_page1.png|800]]

### 关键创新
1. **从 state-blind 到 state-aware 的表示升级** — 首次将 First-Order Logic 条件逻辑引入 skill induction。技能不再是动作序列，而是包含 DataOp/CheckOp/LoopOp/PrimitiveOp 四种逻辑节点的可执行程序，解耦了神经感知（LLM）和符号执行（确定性解释器）。
2. **渐进式专业化到泛化的两阶段归纳** — 轨迹内整合（发现单条轨迹中的隐性分支逻辑）+ 轨迹间合并（通过 Feasibility Dominance 和 MDL 原则防止过拟合），在组合程序空间中高效搜索。
3. **四种结构算子驱动逻辑整合** — 条件分支、模块交叉、变量提升、循环折叠，每个都是 LLM 驱动的、可验证正确的程序合成原语。
4. **持续自进化：反射规划转为永久能力提升** — 运行时的失败通过符号诊断驱动纠正规划，成功恢复的轨迹被嫁接到技能图上作为新分支，将瞬态错误转化为永久逻辑改进。

## 3. 实验怎么设计的？

### 数据集

| Benchmark | 领域 | 描述 | 规模 | 归纳数据 |
|---|---|---|---|---|
| **ALFWorld** | 文本具身家庭任务 | 部分可观测下的长程决策，6 种任务类型 | 134 测试实例 | 每种任务类型 2 条标准示教（此前用于 in-context prompting） |
| **WebShop** | 电商平台 | 浏览产品页面、选择属性、执行满足用户查询的购买 | 未明确说明 | 1 条成功购买轨迹（one-shot 示教） |
| **TextCraft** | Minecraft 合成 | 递归任务的组合泛化（深度 2-4） | 200 个递归任务 | 3 条专家轨迹（仅 depth=1） |

### 基线方法
1. **ReAct** (Yao et al., 2022) — 推理与行动交替的提示策略
2. **Reflexion** (Shinn et al., 2023) — 基于语言的情景记忆，反思过去失败
3. **ADaPT** (Prasad et al., 2024) — 将整体任务分解为子目标
4. **StateAct** (Rozanov & Rei, 2025) — 行动前显式状态分析
5. **AWM** (Wang et al., 2025) — 从轨迹中抽象可复用工作流模式为文本记忆（含离线/在线变体）
6. **ASI** (Wang et al., 2025) — 诱导参数化程序性技能（无逻辑基控制流）
7. **NSI w.o. online honing** — 消融变体：去除在线反射规划机制
8. **NSI (Ours)** — 完整框架

所有方法使用 GPT-4o 作为骨干 LLM，temperature=0.0。

### 评估指标
- **Success Rate (%)** — 三个 benchmark 均使用
- **Reward Score (%)** — WebShop 额外报告
- **Average Sub-goal Steps per Skill Invocation** — 效率指标
- **Survival Analysis (Success Rate vs. Horizon Steps)** — 鲁棒性指标

### 主要结果

| Method | ALFWorld SR (%) | WebShop Score (%) | WebShop SR (%) | TextCraft SR (%) |
|---|---|---|---|---|
| ReAct | 85.8 | 44.0 | 20.0 | 62.0 |
| Reflexion | 84.3 | 40.8 | 23.0 | 59.0 |
| ADaPT | 67.9 | 45.8 | 29.0 | 72.5 |
| StateAct | 84.3 | 40.6 | 8.0 | 83.0 |
| AWM (offline) | 88.6 +/- 1.1 | 51.8 +/- 1.7 | 32.2 +/- 1.3 | 66.3 +/- 2.0 |
| AWM (online) | 91.3 +/- 0.8 | 49.2 +/- 1.9 | 30.0 +/- 2.0 | 92.5 +/- 3.6 |
| ASI | 70.6 +/- 1.9 | 7.7 +/- 1.7 | 7.5 +/- 3.0 | 77.8 +/- 1.8 |
| NSI w.o. online honing | 93.5 +/- 1.9 | 58.8 +/- 1.8 | 30.5 +/- 1.5 | 78.5 +/- 2.5 |
| **NSI (Ours)** | **98.0 +/- 1.2** | **76.5 +/- 1.2** | **44.5 +/- 1.5** | **95.2 +/- 0.8** |

**关键发现：**

1. **ASI 的表达能力缺口**：ASI（参数化脚本）在 WebShop 上得分仅 7.7%，甚至远低于非结构化的文本记忆 AWM（51.8%）。这说明没有条件逻辑的脚本在动态环境中是灾难性的——脚本在错误状态下盲目执行。

2. **NSI 离线版本已经最强**：即使在无在线打磨的情况下，NSI 在 ALFWorld（93.5%）和 WebShop Score（58.8%）上已超越所有基线。

3. **在线打磨的巨大增益**：WebShop Score 从 58.8% 跃升至 76.5%（+17.7pp），TextCraft 从 78.5% 跃升至 95.2%（+16.7pp），说明反射规划在高度动态环境中价值最大。

4. **效率提升**：NSI 每次技能调用平均封装约 7.4 个原子动作，将规划 horizon 压缩回 LLM 的舒适区。相比 ASI，平均原子步骤效率提升 100-140%。

5. **长程鲁棒性（生存分析）**：

![[2605.01293_survival_analysis.png|600]]

基线方法在约 22 步处出现"长程崩溃"（Long-Horizon Collapse）——成功率骤降至零。而 NSI 可持续维持性能至约 50+ 步。这直接证明了逻辑基技能对规划 horizon 的压缩效果。

## 4. 消融实验与结论

### 消融设计
论文仅报告了**NSI w.o. online honing**（去除在线反射规划/技能打磨）作为唯一消融变体：

| 消融 | ALFWorld SR | WebShop Score | WebShop SR | TextCraft SR |
|---|---|---|---|---|
| NSI w.o. online honing | 93.5% | 58.8% | 30.5% | 78.5% |
| Full NSI | 98.0% | 76.5% | 44.5% | 95.2% |
| **在线打磨增益** | **+4.5 pp** | **+17.7 pp** | **+14.0 pp** | **+16.7 pp** |

### 关键结论
1. **在线打磨对动态环境最为关键**：WebShop（+17.7pp）和 TextCraft（+16.7pp）的增益远大于相对静态的 ALFWorld（+4.5pp），说明反射规划的价值随环境动态性而增加。
2. **离线版本已足够强**：即使无在线打磨，NSI 在 ALFWorld 和 WebShop Score 上已超越所有基线，说明逻辑基程序表示本身具有巨大优势。
3. **未报告的消融**：论文未对四种结构算子（Branching/Crossover/Lifting/LoopFold）或四种节点类型进行独立消融，也未探索不同 LLM 骨干的影响——这是未来工作可以深挖的方向。

## 5. 借鉴价值

### 对该领域的贡献
1. **重新定义了 skill 的表示**：从"动作序列"升级为"逻辑程序"，为 memory-to-skill 方向建立了新的表示标准。
2. **神经符号分离的优雅设计**：LLM 做感知，符号解释器做执行——这种分离在 agent 系统设计中具有普适性。
3. **自进化机制**：将运行时失败转化为永久能力改进，为 agent 持续学习提供了可操作的范式。
4. **ICML 2026 顶会论文**：代表了该方向的学术认可度。

### 横向对比

| 维度 | ASI | AWM | SKILL-DISCO | NSI (本文) |
|---|---|---|---|---|
| 技能表示 | 参数化脚本 | 文本工作流 | FSM 子图 | 逻辑基程序 |
| 控制流 | 线性 | 线性 | 状态转移 | 条件分支+循环 |
| 变量绑定 | 静态参数 | 模板替换 | 图节点参数 | 动态 FOL 绑定 |
| 状态感知 | 无 | 隐式 | 有限状态 | 完整 FOL 谓词 |
| 自进化 | 无 | 无 | 无 | 反射规划+图嫁接 |
| 泛化机制 | 参数替换 | 模板匹配 | 子图替换 | 变量提升+模块交叉 |

### 局限性
1. **无独立结构算子消融**：四种算子（Branching/Crossover/Lifting/LoopFold）的各自贡献未被量化，无法判断哪些是核心机制。
2. **LLM 依赖**：Consolidate 算子和技能诱导依赖 LLM 进行程序合成，继承了 LLM 的失败模式（尽管有一致性检查来缓解）。
3. **计算成本未讨论**：论文未涉及推理延迟、token 消耗或符号解释器的失败模式。
4. **少样本约束**：实验仅使用 1-3 条示教轨迹，未探索更多数据如何影响技能质量。
5. **环境不确定性**：论文承认在部分可观测环境中无法完美验证技能假设，采用经验一致性替代。
6. **安全风险**：论文在 Impact Statement 中承认更强大的自主智能体可能被滥用于敏感领域。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]]：从 traces 中提取 FSM 子图作为可复用技能
- [[From_Procedural_Skills_to_Strategy_Genes|Procedural Skills → Strategy Genes]]：发现 compact Gene 表示优于 documentation Skill
- [[From_Raw_Experience_to_Skill_Consumption|Raw Experience to Skill Consumption]]：整体经验到技能消费框架
- [[Trace-to-Skill_Learning_Generalizable_Skills_from_Agent_Traces|Trace-to-Skill]]：经典 trace 到 skill 学习管线

### 对比分析

| 对比维度 | SKILL-DISCO | Strategy Genes | NSI (本文) |
|---|---|---|---|
| 表示形式 | FSM 子图 | Compact Gene | Logic-grounded program |
| 关注点 | What + How | 压缩+泛化 | When + Why + What + How |
| 条件逻辑 | 隐式（状态转移） | 无 | 显式（FOL 谓词+CheckOp） |
| 变量机制 | 图节点参数 | 参数化 | 动态 FOL 绑定+变量提升 |
| 自进化 | 无 | 无 | 反射规划+图嫁接 |
| 表达能力 | 中等 | 高（compact） | 最高（logic-grounded） |

### 位置定位
NSI 的神经符号方法可以视为 SKILL-DISCO 的**升级版**：SKILL-DISCO 的 FSM 子图是 NSI logic programs 的一种特例（缺少动态变量绑定和 FOL 条件推理）。在动态环境中，NSI 的显式条件逻辑比 SKILL-DISCO 的静态状态转移更鲁棒。

Strategy Genes 发现 compact Gene 优于 documentation Skill，而 NSI 的 logic-grounded programs 可以视为一种**结构化 Gene**：既有 Gene 的 compact 特性，又有显式逻辑的可解释性和鲁棒性。两者结合暗示：最优的技能表示应该是 **compact + logic-grounded** 的——这正是 memory-to-skill 方向的核心追求。

## 我的评价

**8.5/10** — 将 skill 从 state-blind scripts 提升为 FOL 基逻辑程序，神经符号分离设计优雅，反射规划自进化机制实用，但对结构算子的消融不足和计算成本缺失留有遗憾。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — FSM 子图技能表示，NSI 的逻辑程序可视为其升级版
- [[From_Procedural_Skills_to_Strategy_Genes|Procedural Skills → Strategy Genes]] — Compact Gene 表示，NSI 的逻辑程序可视为结构化 Gene
- [[From_Raw_Experience_to_Skill_Consumption|Raw Experience to Skill Consumption]] — 经验到技能消费的完整框架
- [[Trace-to-Skill_Learning_Generalizable_Skills_from_Agent_Traces|Trace-to-Skill]] — 经典 trace 到 skill 学习管线
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans]] — 在线轨迹验证，与 NSI 的反射规划互补
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]] — 技能修订，与 NSI 的技能打磨机制可对比
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — 记忆-技能协同进化，与 NSI 的自进化范式呼应

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.01293)
- [PDF](https://arxiv.org/pdf/2605.01293)
- [ICML 2026 Proceedings](https://proceedings.mlr.press/v306/) (PMLR 306)