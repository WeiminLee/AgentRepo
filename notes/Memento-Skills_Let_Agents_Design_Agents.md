---
date: "2026-03-19"
paper_id: "arXiv:2603.18743"
title: "Memento-Skills: Let Agents Design Agents"
authors: "Huichi Zhou, Siyuan Guo, Anjie Liu, et al."
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - 持续学习
  - 技能进化
  - 强化学习
quality_score: "8.5/10"
pdf_path: "2603.18743.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# Memento-Skills: Let Agents Design Agents

## 基础信息
- **论文ID**：arXiv:2603.18743
- **作者**：Huichi Zhou (UCL), Siyuan Guo (Jilin University), Anjie Liu (HKUST-GZ), Zhongwei Yu (HKUST-GZ), Ziqin Gong (HKUST-GZ), Bowen Zhao (HKUST-GZ), Zhixun Chen (HKUST-GZ), Menglong Zhang (HKUST-GZ), Yihang Chen (UCL) -- 算法团队；Jinsong Li, Runyu Yang, Qiangbin Liu, Xinlei Yu, Jianmin Zhou, Na Wang, Chunyang Sun (长三角 AI Lab) -- 工程团队；Jun Wang (UCL) -- 指导
- **机构**：University College London, Jilin University, HKUST(GZ), 长三角 AI Lab
- **发布时间**：2026-03-19
- **会议/期刊**：arXiv 预印本（2026-03-19 提交）
- **链接**：[arXiv](https://arxiv.org/abs/2603.18743) | [PDF](https://arxiv.org/pdf/2603.18743) | [本地PDF](2603.18743.pdf) | [代码](https://github.com/Memento-Teams/Memento-Skills) | [技能市场](https://skills.memento.run/market/)

## 摘要

### 英文摘要
We introduce Memento-Skills, a generalist, continually-learnable LLM agent system that functions as an agent-designing agent: it autonomously constructs, adapts, and improves task-specific agents through experience. The system is built on a memory-based reinforcement learning framework with stateful prompts, where reusable skills (stored as structured markdown files) serve as persistent, evolving memory. These skills encode both behaviour and context, enabling the agent to carry forward knowledge across interactions. Starting from simple elementary skills (like Web search and terminal operations), the agent continually improves via the Read-Write Reflective Learning mechanism introduced in Memento 2. In the read phase, a behaviour-trainable skill router selects the most relevant skill conditioned on the current stateful prompt; in the write phase, the agent updates and expands its skill library based on new experience. This closed-loop design enables continual learning without updating LLM parameters, as all adaptation is realised through the evolution of externalised skills and prompts. Unlike prior approaches that rely on human-designed agents, Memento-Skills enables a generalist agent to design agents end-to-end for new tasks. Through iterative skill generation and refinement, the system progressively improves its own capabilities. Experiments on the General AI Assistants benchmark and Humanity's Last Exam demonstrate sustained gains, achieving 26.2% and 116.2% relative improvements in overall accuracy, respectively.

### 中文翻译
我们提出 Memento-Skills，一个通用、可持续学习的 LLM 智能体系统，它扮演"设计智能体的智能体"角色：通过经验自主构建、适配和改进面向特定任务的智能体。系统构建在基于记忆的强化学习框架之上，使用有状态提示（stateful prompts），其中可复用的技能（以结构化 markdown 文件存储）作为持久化、可演化的记忆。这些技能编码了行为与上下文，使智能体能够跨交互传递知识。从简单的原子技能（如网页搜索和终端操作）出发，智能体通过 Memento 2 中引入的读写反思学习（Read-Write Reflective Learning）机制持续改进：在读阶段，行为可训练的技能路由器根据当前有状态提示选择最相关的技能；在写阶段，智能体根据新经验更新和扩展技能库。这一闭环设计实现了无需更新 LLM 参数的持续学习，所有适配都通过外部化技能和提示的演化完成。与依赖人工设计智能体的先前方法不同，Memento-Skills 使一个通用智能体能够为新任务端到端地设计智能体。通过迭代式技能生成和精炼，系统逐步提升自身能力。在 General AI Assistants 和 Humanity's Last Exam 基准上的实验表明持续增益，整体准确率分别实现了 26.2% 和 116.2% 的相对提升。

## 1. 解决什么问题？

### 背景
当前 LLM 智能体做复杂任务时，通常依赖人类专家预先设计好的工具、提示和策略。人在设计智能体时，需要根据任务特点手动编写 prompt、配置工具链、规划执行步骤——这是一个费时费力且无法泛化的过程。想象一下，如果你每次遇到一个新任务，都要重新写一套完整的 prompt 和工作流，这显然不 scalable。

Memento 系列（Memento 1 和 Memento 2）已经证明，通过有状态提示（stateful prompts）和记忆机制，LLM 可以在不更新参数的情况下积累经验。但这些经验是"原始的"——以自然语言轨迹的形式存储，缺乏结构化的可复用抽象。

### 问题是什么
**核心问题：如何让一个通用智能体自己学会设计和改进面向特定任务的智能体，而不需要人类介入？**

具体拆解：
1. **经验到技能的 gap**：原始交互轨迹（episodic traces）是稀疏的、含噪声的，如何从中提炼出结构化、可复用的技能？
2. **技能检索的质量**：传统的语义相似度检索（BM25、cosine）衡量的是"文本像不像"，而不是"这个技能对当前任务有没有用"——两者之间存在根本性的 mismatch。
3. **技能进化的闭环**：如何判断一个技能该不该改、怎么改、改完之后会不会退步？这需要一套自动化的信用分配（credit assignment）和回归防护机制。

## 2. 用了什么方法？

### 核心思想
**把技能当作可执行的外部记忆单元，让智能体通过"读-写-反思"闭环自己设计、检索、改进技能，不更新任何 LLM 参数。**

一句话版：一个通用智能体从 5 个基础技能出发，通过反复执行任务、分析失败、改写技能、自动回归测试，自己长出了包含 235 个领域专用技能的技能库——like a self-improving Swiss Army knife.

### 方法架构

**整体框架：Read-Write Reflective Learning Loop**

Memento-Skills 的核心是一个闭环流程，每一次任务交互都经历五个阶段：

1. **Observe（观察）**：接收任务描述和当前有状态提示 $x_t = (s_t, M_t)$，其中 $s_t$ 是任务上下文，$M_t$ 是当前记忆状态（技能库 + 统计信息）。
2. **Read（读取）**：行为对齐的技能路由器（Memento-Qwen）从技能库中检索最相关的技能。如果所有技能都不匹配，则引导 LLM 合成一个新技能。
3. **Act（执行）**：冻结的 LLM（Gemini-3.1-Flash）按照技能定义的多步骤工作流执行任务，产生执行轨迹。
4. **Feedback（反馈）**：一个评判器（judge）将执行结果与标准答案对比，给出成功/失败判定和失败原因分析。
5. **Write（写入）**：
   - **成功**：更新技能的效用分数（utility score）。
   - **失败**：首先进行**失败归因**（failure attribution），从执行轨迹中找出最应该负责的那一个技能；然后对该技能进行**定向改写**（targeted rewriting），添加 guardrails 或替代策略；所有改写结果通过**自动单元测试门**（auto unit-test gate）——生成一个合成测试用例，用评判器打分，若失败则回滚。
   - 当某个技能的**经验成功率**（empirical success rate）低于阈值 $\delta$ 且已有足够样本（$n \ge n_{\text{min}}$），系统升级到**技能发现**（skill discovery）：重构或合成全新技能。

**技能的结构定义**

一个技能是一个可复用的**文件夹**，包含：
- `SKILL.md`：声明式规范（描述性说明）
- 辅助脚本（helper scripts）
- 提示模板（prompts）
- 可执行代码（executable code）

这种多组件打包的设计确保了技能是"可独立检索、执行、精炼"的完整单元，而非零散的文本片段。

**行为对齐的技能路由器（Memento-Qwen）**

这是本文最核心的技术贡献之一。标准语义路由器（BM25、embedding 相似度）的问题在于：它们衡量的是文本的语义接近程度，而非**执行层面的效用**。一个技能可能和任务描述在语义上高度相关，但实际执行时却完全不适合。

Memento-Skills 通过**单步离线 RL** 训练了一个对比检索模型：

1. **数据构建**：从约 8k 个技能的 GitHub 仓库中采样约 3k 个作为种子数据，使用 LLM 为每个技能合成**正例查询**（该技能应该被选中）和**难负例查询**（同一领域/术语，但该技能不是正确的工具），再由 LLM 评判器过滤。
2. **训练目标**：最小化多正例 InfoNCE 损失：
   $$\mathcal{L}(\theta) = -\frac{1}{|P(i)|}\sum_{p \in P(i)}\log\frac{\exp(s_\theta(q_i, k_p)/\tau)}{\sum_{j \in B}\exp(s_\theta(q_i, k_j)/\tau)}$$
   其中 $s_\theta(q, k)$ 是查询 $q$ 和技能键 $k$ 之间的学习得分，$\tau$ 是温度参数。
3. **理论解释**：这个学习得分可以解释为**软 Q 函数**的近似——$s_\theta(q, k) \approx Q(q, k)$，路由器输出的是 Boltzmann 策略，即 KL 正则化下期望奖励的最大化器：
   $$\mu^*(k|q) = \frac{\exp(Q(q, k)/\tau)}{\sum_{k'}\exp(Q(q, k')/\tau)}$$

基础嵌入模型是 **Qwen3-Embedding-0.6B**，经过上述微调后得到 Memento-Qwen。

**检索流水线**

完整的检索流程：BM25 稀疏召回 → Memento-Qwen 密集检索 → 得分感知的倒数秩融合（score-aware RRF）→ 可选的交叉编码器重排序 → Top-K 技能。

**自我进化引擎：技能级信用分配与回归防护**

- **失败归因**：一个失败归因选择器（failure attribution selector）检查完整的执行轨迹和评判器的理由，识别出对错误最负责的**单个技能**（而非整个流水线）。
- **技能改写**：一个技能改写器（skill rewriter）对目标技能进行文件级定向更新，针对观察到的失败模式添加 guardrails 或替代策略，同时保持技能的通用性。
- **技能发现**：当就地修补不足以恢复技能效用时，系统升级——要么用完全不同的方法重构现有技能，要么合成全新技能。
- **Tips 记忆**：系统维护一个 tips 记忆 $T_t$，累积来自失败案例的通用调试提示，并支持每个任务最多 $K$ 轮反馈重试。

### 关键创新

1. **技能作为外部记忆的最小单元** — 与 Memento 2 使用原始 episodic traces 或 GEPA 使用纯文本 prompt 指南不同，Memento-Skills 将可复用的技能文件夹（SKILL.md + 代码 + 提示 + 规范）作为记忆单元。每个技能是独立可检索、执行、精炼的多组件可执行包，在不更新任何 LLM 参数的情况下实现持续学习。这是将理论 SRDP 框架落地到具体可部署工件（artifact）的关键一步。

2. **行为对齐的技能路由器（单步离线 RL）** — 不是依赖语义相似度，而是用多正例 InfoNCE 损失优化执行成功率。将路由建模为单步 MDP，学习的得分解释为软 Q 函数，路由器输出 KL 正则化的 Boltzmann 策略。正例和难负例查询由 LLM 合成并由评判器过滤，无需人工标注即可生成高质量训练数据。

3. **自我进化引擎：技能级信用分配 + 回归防护** — 精准定位失败责任到单个技能（而非整个流水线），定向文件级改写添加 guardrails 或替代策略，保持通用性。当就地修补不够时升级到技能发现（重构或合成新技能）。所有变更通过自动单元测试门：生成合成测试用例并执行，失败则回滚，防止退化。

4. **理论收敛保证与三个独立改进杠杆** — 继承 Memento 2 的 SRDP 框架收敛保证。渐近性能 gap 分解为三个独立项：LLM 质量（$\epsilon_{\text{LLM}}$）、记忆覆盖半径（$r_M$）、检索误差（$\delta_M$），每个由独立的杠杆控制（更强的 LLM、更多轮次、更好的嵌入）。随着技能库越来越密集，覆盖半径缩小，同时降低 LLM 泛化负担和检索误差，产生经验观察到的边际递减曲线。

### 数学公式

**状态定义**（来自 Memento 2 SRDP 框架）：
$$x_t = (s_t, M_t)$$
其中 $s_t$ 是任务上下文，$M_t$ 是当前记忆状态。通过将状态扩展为包含记忆，反射 MDP（Reflected MDP）恢复了马尔可夫性质。

**KL 正则化软策略迭代**：
$$\pi^* = \arg\max_\pi \mathbb{E}_\pi\left[\sum_t \gamma^t(r_t - \tau \cdot \text{KL}(\pi(\cdot|x_t) \| \pi_0(\cdot|x_t)))\right]$$

**路由器策略**（Boltzmann 形式）：
$$\mu^*(k|q) = \frac{\exp(Q(q, k)/\tau)}{\sum_{k'}\exp(Q(q, k')/\tau)}$$

**渐近性能 gap 分解**：
$$\text{Gap} = f(\epsilon_{\text{LLM}}, r_M, \delta_M)$$
三个独立杠杆：更强 LLM 降低 $\epsilon_{\text{LLM}}$，更多轮次降低覆盖半径 $r_M$，更好嵌入降低检索误差 $\delta_M$。

## 3. 实验怎么设计的？

### 数据集

**GAIA (General AI Assistants)**
- 来源：Mialon et al., ICLR 2023
- 特点：真实世界问题，需要多步推理、多模态处理、网页浏览和通用工具使用，答案无歧义
- 划分：验证集 165 题，拆分为 100 训练 + 65 测试
- 难度：Level 1, Level 2, Level 3
- 关键特征：**问题极度多样化，训练和测试之间几乎没有推理模式重叠**

**Humanity's Last Exam (HLE)**
- 来源：Center for AI Safety, Scale AI, and HLE Contributors Consortium, Nature 2026
- 特点：2,500 道专家级学术问题，涵盖 8 个学科（数学、人文、自然科学、工程、计算机科学、生物、化学、物理、其他）
- 划分：788 训练 + 342 测试，均匀分布
- 关键特征：**结构化学科分类体系，同一领域内技能可迁移**

**技能数据库（路由器训练用）**
- 约 8k 个技能，从 GitHub 公开仓库爬取
- 过滤条件：stars > 500，SHA-256 去重
- 约 3k 个技能采样为种子数据，生成合成查询
- 140 个合成路由查询用于离线路由器评估
- 公开可访问：https://skills.memento.run/market/

### 基线方法

1. **Read-Write 消融基线**：保留完整的读写反思学习循环（技能检索、LLM 执行、反馈收集），但**禁用所有技能级优化**——无失败归因、无技能改写、无技能发现。技能被检索和执行，但从不改进。**这隔离了自我进化机制的贡献**。
2. **BM25**：稀疏/词法检索基线，代表传统信息检索方法。
3. **Qwen3-Embedding-0.6B**：密集语义嵌入基线（Memento-Qwen 微调前的基础模型）。
4. 所有实验使用 **Gemini-3.1-Flash** 作为冻结的底层 LLM。

### 评估指标

- **Accuracy / Success Rate**：端到端正确回答问题的百分比。
- **Recall@K**：离线检索质量 —— 正确答案技能是否出现在路由器 Top-K 候选中（K=1, 5, 10）。
- **Route Hit Rate**：路由器 Top-1 选择是否为适合任务的技能（真实轨迹上的端到端指标）。
- **Judge Success Rate**：完整轨迹是否实际解决了任务（真实轨迹上的端到端指标）。
- **Training Accuracy Across Rounds (R0-R3)**：每轮反思学习后的渐进式改进。
- **Skill Library Growth**：技能数量增长（定量）和 t-SNE 可视化嵌入覆盖（定性）。

### 主要结果

**GAIA 基准：**
| 指标 | Read-Write 基线 | Memento-Skills | 提升 |
|------|----------------|----------------|------|
| 训练成功率 (R0 → R3) | -- | 65.1% → 91.6% | -- |
| 测试准确率 | 52.3% | 66.0% | +13.7 pp (26.2% 相对) |

**HLE 基准：**
| 指标 | Read-Write 基线 | Memento-Skills | 提升 |
|------|----------------|----------------|------|
| 训练成功率 (R0 → R3) | -- | 30.8% → 54.5% | -- |
| 测试准确率 | 17.9% | 38.7% | +20.8 pp (116.2% 相对) |

**HLE 各学科 R3 训练结果（Memento-Skills）：**
| 学科 | 成功率 |
|------|--------|
| 人文学科 | 66.7% |
| 生物学 | 60.7% |
| 化学 | 62.4% |
| 数学 | 51.2% |
| 其他 | 57.0% |
| 物理学 | 47.4% |
| 计算机科学 | 46.5% |
| 工程学 | 42.1% |

**HLE 各学科测试结果（Memento-Skills）：**
| 学科 | 准确率 |
|------|--------|
| 生物学 | 57.4% |
| 人文学科 | 41.0% |
| 其他 | 46.3% |
| 化学 | 27.6% |
| 数学 | 41.5% |
| 物理学 | 32.6% |
| 计算机科学 | 30.8% |
| 工程学 | 21.7% |

**路由器评估（Memento-Qwen vs 基线）：**
| 指标 | BM25 | Qwen3-Emb | Memento-Qwen |
|------|------|-----------|--------------|
| Recall@1 | 0.32 | 0.54 | 0.60 (+10%) |
| Recall@5 | 0.47 | 0.79 | 0.82 |
| Recall@10 | 0.53 | 0.86 | 0.90 |
| Route Hit Rate | 0.29 | 0.53 | 0.58 |
| Judge Success | 0.50 | 0.79 | 0.80 |

**技能库增长：**
- GAIA：5 个原子种子技能 → 41 个技能
- HLE：5 个原子种子技能 → 235 个技能，组织为 8 个语义簇（Search/Web 48, Quantum/Physics 47, Math/Chemistry 44, Code/Text 38, Download/Verify 28, Clinical/Excel 27, Chess/Game 20, Python/Script 19）

## 4. 消融实验与结论

### 消融设计

**主消融：Read-Write 基线（技能进化机制的贡献）**
- 设计：保留完整的读写反思学习循环（检索、执行、反馈），但**禁用所有技能级优化**——无失败归因、无技能改写、无技能发现。技能被检索和执行，但从不改进。
- 目的：隔离自我进化引擎（失败归因 + 技能改写 + 技能发现 + 自动测试门）的贡献。

**路由器消融（BM25 vs Qwen3 vs Memento-Qwen）**
- 设计：对比三种路由器变体在合成检索质量（Recall@K）和真实端到端轨迹指标（Route Hit Rate, Judge Success Rate）上的表现。
- 目的：验证行为对齐训练（单步 RL）相对于传统语义检索的增益。

**隐式消融（跨任务迁移）**
- 设计：通过对比 GAIA（无结构化分类）和 HLE（有结构化学科分类）上的测试表现，观察技能迁移效果。
- 目的：验证领域对齐（domain alignment）是技能跨任务泛化的关键条件。

### 关键结论

1. **自我进化引擎贡献显著**：GAIA 上 +13.7 pp（26.2% 相对），HLE 上 +20.8 pp（116.2% 相对）。HLE 上的差距更大，因为其结构化学科分类使技能迁移成为可能，而消融基线无法利用这一点。

2. **词法匹配不是行为效用的好代理**：BM25 的 Recall@1 仅 0.32，Route Hit Rate 仅 0.29——它衡量的是词面相似度，而非执行层面的适用性。

3. **语义嵌入更好但仍不够**：Qwen3-Embedding 相比 BM25 有显著提升（Recall@1 0.54 vs 0.32），但仍有 46% 的 Top-1 路由错误，因为它缺少执行层面的行为信号。

4. **单步 RL 微调有效注入行为信号**：Memento-Qwen 在所有指标上取得最大且最一致的提升，Recall@1 从 0.54 提升到 0.60（+10% 相对），Route Hit Rate 从 0.53 提升到 0.58。

5. **技能迁移依赖领域对齐**：GAIA 上大多数训练中优化的技能在测试时从未被触发——因为没有足够相似的测试问题。HLE 的结构化学科分类使技能迁移成为可能，一个在生物学训练问题上精炼的技能可以被复用于未见过的生物学问题。

## 5. 借鉴价值

### 对该领域的贡献

1. **首次将 SRDP 框架落地为可部署系统**：Memento 2 提供了理论框架，Memento-Skills 将其转化为实际可运行的智能体系统，技能文件夹作为可执行的外部记忆单元，实现了理论与工程的统一。

2. **行为对齐检索的范式**：将技能检索从"语义匹配"升级为"效用预测"，通过单步离线 RL 训练路由器，为智能体系统中的检索问题提供了新的解决思路。这个思路可以泛化到其他需要"选择最佳工具/策略"的场景。

3. **自动化的信用分配与自我进化**：技能级失败归因 + 定向改写 + 自动测试门，构成了一套完整的自动化迭代改进机制，无需人类介入即可实现持续性能提升。

4. **外部记忆与参数更新的等价性探索**：通过展示无需更新 LLM 参数即可实现 116.2% 的相对提升，为"外部记忆能否替代参数更新"这一基础问题提供了有力证据（尽管缺少与 fine-tuning 的直接对比）。

### 横向对比

| 维度 | Memento-Skills | [[MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation\|MUSE-Autoskill]] | [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills\|SkillEvolBench]] | [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs\|EvoClawBench]] |
|------|---------------|------|------|------|
| 记忆单元 | 可执行技能文件夹（SKILL.md + 代码 + 提示） | 技能创建 + 记忆管理 | episodic → procedural skill 演化 | 从运行中学习可复用技能 |
| 技能检索 | 行为对齐 RL 路由器（InfoNCE + Q-function） | 语义检索 | 基准测试定义 | 基准测试定义 |
| 自我进化 | 失败归因 + 定向改写 + 自动测试门 + 技能发现 | 有进化机制 | 评估框架 | 评估框架 |
| LLM 参数 | 冻结（不更新） | 可能涉及参数更新 | 基准测试，不限定方法 | 基准测试，不限定方法 |
| 理论保证 | SRDP 收敛理论 + 三维 gap 分解 | 无 | 无 | 无 |
| 评估基准 | GAIA + HLE | 自有评估 | 自有基准 | 自有基准 |
| 核心差异 | **以技能为可执行外部记忆，行为对齐检索，全自动闭环进化** | 侧重技能创建和记忆管理 | 关注 episodic 到 procedural 的演化路径 | 关注从 agent 运行轨迹中学习技能 |

### 局限性

1. **跨任务迁移受限于领域对齐**：GAIA 上大多数训练中优化的技能在测试时从未被触发。技能迁移高度依赖领域对齐，对于高度多样化的任务集，自我进化带来的收益有限。

2. **领域依赖的性能天花板**：HLE 上工程学在 R3 就饱和在 42.1%，某些推理领域可能难以仅靠技能级抽象覆盖。

3. **沙箱安全未评估**：论文明确指出沙箱安全（系统是否在不破坏任何东西的前提下解决任务）作为第三个评估维度留待未来工作。

4. **百万级技能的扩展性未知**：Parzen 核在超大规模技能库（约 100 万）下的适用性和精确收敛速率尚未解决。

5. **单一 LLM 主干**：所有实验仅使用 Gemini-3.1-Flash，未验证不同质量 LLM 主干下的表现，也未通过受控实验逐一验证三个独立改进杠杆（更强 LLM、更多轮次、更好嵌入）的独立性。

6. **缺少与参数更新方法的直接对比**：仅与静态 Read-Write 消融和路由器基线对比，未与 fine-tuning 方法（SFT、RLHF、DPO）直接对比，无法实证验证"外部记忆可替代参数更新"这一核心主张。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation|MUSE-Autoskill]] — 技能创建与记忆管理，侧重技能生命周期管理
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 从 episodic 经验到 procedural skill 的演化基准
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — 从 agent 运行轨迹中学习可复用技能的基准

### 对比分析

Memento-Skills 与上述三篇工作的核心区别在于：

1. **与 MUSE-Autoskill 的对比**：两者都关注技能的创建和管理，但 Memento-Skills 的独特之处在于——（a）将技能定义为可执行的多组件文件夹而非纯文本描述，（b）使用行为对齐的 RL 路由器而非语义检索，（c）提供基于 SRDP 的理论收敛保证。MUSE-Autoskill 更偏向技能生命周期管理的工程实现，Memento-Skills 则在理论上更深入。

2. **与 SkillEvolBench 和 EvoClawBench 的对比**：这两篇是**基准测试**，定义了评估 episodic-to-skill 演化的任务和指标，但不提供具体的演化方法。Memento-Skills 是一个**完整的系统实现**，在 HLE 和 GAIA 基准上展示了实际的自我进化效果。可以认为 Memento-Skills 是这两篇基准测试所倡导方向的成熟落地。

3. **共同的领域脉络**：四篇工作共同指向一个核心命题——**智能体应该从经验中自动提炼可复用技能**。这是当前 agent 研究从"人类设计"走向"自主进化"的关键转折点。Memento-Skills 在这个方向上走得最远，提供了从理论到工程到实验的完整闭环。

### 位置定位

在 memory-to-skill 的研究谱系中，Memento-Skills 处于**从理论到系统的桥梁位置**。它继承了 Memento 2 的 SRDP 理论框架，将其落地为可部署的工程系统，同时为 SkillEvolBench 和 EvoClawBench 所定义的"技能演化"方向提供了当下最强的实证支撑。它连接了三个层面：理论（SRDP 收敛保证）、系统（技能文件夹 + 自我进化引擎）、实证（GAIA + HLE 上的显著提升）。

## 我的评价

**8.5/10** — 从理论到系统的完整闭环，行为对齐路由器和自我进化引擎是两大亮点，但缺少与参数更新方法的直接对比和跨 LLM 主干的验证，扣 1.5 分。

**优点**：
- 理论-工程-实验三位一体，论证链条完整
- 行为对齐路由器的设计精巧且有理论依据（InfoNCE → Q-function → Boltzmann 策略）
- 自动化回归防护（单元测试门）保证了自我进化的安全性
- 技能库增长数据（5 → 235）直观展示了系统的自举能力

**不足**：
- 缺少与 fine-tuning 方法的直接对比，削弱了"外部记忆可替代参数更新"这一核心主张
- 仅在一个 LLM 主干上实验，无法验证框架的通用性
- 跨任务迁移的局限性未有解决方案（仅指出问题）
- 安全性和可扩展性留待未来工作

**为什么关注这篇**：这是 memory-to-skill 方向当前最完整的系统级实现，提供了从理论到落地的完整路径。行为对齐检索的思路可以迁移到其他需要"智能选择"的场景（如工具选择、策略选择）。整体评分 8.5 分，扣分主要来自实验覆盖面的不足。

## 相关论文
- [[MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation|MUSE-Autoskill]]
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]]

## 外部资源
- [arXiv](https://arxiv.org/abs/2603.18743)
- [PDF](https://arxiv.org/pdf/2603.18743)
- [代码](https://github.com/Memento-Teams/Memento-Skills)
- [技能市场](https://skills.memento.run/market/)