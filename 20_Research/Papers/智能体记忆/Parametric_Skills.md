---
date: "2026-06-29"
paper_id: "arXiv:2606.30015"
title: "Parametric Skills"
authors: "Xuan Zhao, Haonan He, Qingyu Yang, Minglei Li, Jingqi Ye, Zelin Tan, Bo Wan, Peng Ye"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - parametric-skills
  - LoRA
  - hypernetwork
  - skill-compression
  - test-time-continual-learning
quality_score: "8.5/10"
pdf_path: "Parametric_Skills/2606.30015.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# Parametric Skills

## 基础信息
- **论文ID**：arXiv:2606.30015
- **作者**：Xuan Zhao, Haonan He, Qingyu Yang, Minglei Li, Jingqi Ye, Zelin Tan, Bo Wan, Peng Ye
- **机构**：Shanghai Artificial Intelligence Laboratory（上海人工智能实验室）主导，联合 University of Science and Technology of China、KTH Royal Institute of Technology、Fudan University、The Chinese University of Hong Kong。通讯作者 Peng Ye (yepeng@pjlab.org.cn)
- **发布时间**：2026-06-29
- **会议/期刊**：arXiv preprint (cs.CL -- Computation and Language)
- **链接**：[arXiv](https://arxiv.org/abs/2606.30015) | [PDF](https://arxiv.org/pdf/2606.30015) | [本地PDF](Parametric_Skills/2606.30015.pdf)

## 摘要

### 英文摘要
Since intelligence fundamentally relies on efficient skill acquisition (Chollet, 2019), the ability to leverage skills is critical. For LLMs, skills, manually authored or extracted from task trajectories, are textual recipes encoding mature problem-solving experience and are critical to agentic capabilities. Despite widespread deployment, their utility is limited by the model's ability to comprehend and follow skill instructions, especially under complex and long-context scenarios, where key instructions are difficult to locate and adhere to. To address this limitation, we propose **ParametricSkills**, a framework that can convert free-form textual skills into parameters at test time, enabling context-free skill exploitation. Specifically, we first construct a large-scale, high-quality skill library, and synthesize single-turn and multi-turn skill exploitation trajectories built around these skills with OpenCode. Using these data, we then train a hypernetwork that parameterizes both the skill content and the test-time exploitation methodology by receiving textual skills and converting them into LoRA adapters. Experimental results on six complex software engineering (SWE) subtasks demonstrate that, the proposed ParametricSkills averagely outperforms in-context learning by 6.44 points as judged by DeepSeek-V4-Flash, while also achieving significantly higher BERT Score and F1 score, confirming its effectiveness. Beyond performance, we further find that parametric skills, being inherently accumulative, offer a preliminary yet promising avenue toward test-time continual learning.

### 中文翻译
智能从根本上依赖于高效的技能获取。对于 LLM 而言，技能（无论是人工编写还是从任务轨迹中提取）是编码成熟问题解决经验的文本菜谱，对智能体能力至关重要。然而，尽管已被广泛部署，技能的效用受限于模型理解和遵循技能指令的能力，尤其是在复杂和长上下文场景中，关键指令难以定位和遵循。为解决这一限制，我们提出 **ParametricSkills**，一个能在测试时将自由形式的文本技能转换为模型参数的框架，实现上下文无关的技能利用。具体而言，我们首先构建了一个大规模、高质量的技能库，并用 OpenCode 合成了围绕这些技能的单轮和多轮技能利用轨迹。利用这些数据，我们训练了一个超网络，通过接收文本技能并将其转换为 LoRA 适配器，将技能内容和测试时利用方法论参数化。在六个复杂软件工程子任务上的实验结果表明，ParametricSkills 平均比 in-context learning 高出 6.44 分（DeepSeek-V4-Flash 评判），同时 BERT Score 和 F1 分数也显著更高，证实了其有效性。除性能提升外，我们还发现参数化技能天然具有可累积性，为测试时持续学习提供了一条初步但充满希望的道路。

## 1. 解决什么问题？

### 背景
LLM 智能体的大多数能力依赖于"技能"（skills）-- 编码成熟问题解决经验的文本配方。这些技能可以人工编写（如从 skills.sh、SkillsMP、skilldb 等公共仓库收集），也可以从智能体执行轨迹中自动提取。当前主流做法是将技能作为文本放置在上下文窗口（context window）中，让模型在推理时读取并遵循 -- 即 **in-context learning** 范式。

打个比方：这就像你每次做菜时都要把菜谱摊开在桌上，边看边做。菜谱长了，你容易看漏关键步骤；菜谱多了，你更难找到当前需要的那一步。

### 问题是什么
在复杂和长上下文场景中，模型**难以定位和严格遵循**嵌入在大量文本中的关键技能指令。具体表现为三个问题：

1. **定位困难**：当上下文窗口塞满技能文档、任务描述、历史对话等多类信息时，模型需要在大量文本中精确找到当前任务所需的那几行指令，这对注意力机制是严峻考验。
2. **遵循不严格**：即使找到了相关指令，模型在长上下文中也容易"遗忘"或"忽略"某些约束条件，导致技能执行不完整。
3. **上下文窗口消耗**：技能文档本身占用宝贵的上下文窗口空间，挤压了其他关键信息（如代码、历史交互）的可用容量。

现有方法（在上下文窗口中放置文本技能）在这些场景下表现不佳，尤其是对于较小的模型。**核心矛盾是：技能是有用的，但文本形式是瓶颈。**

## 2. 用了什么方法？

### 核心思想
**将文本技能"编译"为模型参数（LoRA adapters），在测试时通过超网络一次性完成转换，之后模型就像"学会了"这个技能一样执行任务，无需在上下文中反复查找技能指令。**

可以理解为：不再是"边看菜谱边做菜"，而是"把菜谱内化成本能" -- 看一眼菜谱，超网络直接把它编译进你的肌肉记忆（模型权重），然后你闭着眼睛也能做。

### 方法架构

![[2606.30015_method_pipeline_page1.png|800]]

ParametricSkills 框架包含三个核心组件和一条三阶段训练流水线：

**组件一：技能库构建（Skill Library）**
从两个来源收集技能：(1) 人工编写的技能文档，来自 skills.sh、SkillsMP、skilldb、npm、GitHub 等公开仓库，经过规范化、去重和质量检查；(2) 从智能体成功执行轨迹中自动挖掘的经验驱动技能，通过三阶段流水线（Summarize -> Extract -> Validate）生成。最终技能库包含 **45.8K 高质量技能**，覆盖 **13 个领域**（Software 26.4%、AI & LLM 14.2%、API & Auto 9.4%、Web & UI 7.9%、Content & Edu 7.2%、Testing & QA 6.9%、Security 5.9%、Data & ML 5.0%、DevOps & Cloud 4.4%、Product & Biz 3.0%、Design & Media、Other 7.3%）。

![[2606.30015_skill_distribution_compact_page1.png|600]]

![[2606.30015_data_curation_pipeline0625_page1.png|800]]

**组件二：训练数据合成**
使用 OpenCode 沙箱环境，围绕技能库中的技能合成两类训练轨迹：
- **单轮技能利用轨迹**（134,115 条，覆盖 10,936 个技能）：包含短 QA 式样本（用于基础技能激活）和真实仓库级场景样本（含干扰项，训练长上下文噪声环境下的鲁棒技能执行）
- **多轮技能利用轨迹**：在沙箱环境中逐步揭示任务信息、约束和证据，记录完整的智能体交互轨迹，转换后经质量验证纳入训练

**组件三：超网络（Hypernetwork）**
超网络采用与 SHINE（Liu et al., 2026）相同的架构，从 SHINE 最终检查点初始化。其工作流程为：
1. 冻结的文本编码器将技能文本嵌入为表示向量 z
2. 超网络将 z 映射为展开的 LoRA 参数（单次前向传播）
3. 生成的 LoRA 适配器合并到冻结的基础模型（Qwen3-8B）中进行推理

部署时**零梯度更新、零技能数据收集、零上下文窗口消耗**。

**三阶段训练流水线：**

1. **阶段一：技能重建预训练（Skill-Reconstruction Pretraining）** -- 超网络通过三个自监督自回归目标学习将文本技能编码为 LoRA 适配器：
   - **全量重建**（Full Reconstruction）：从适配器重建整个技能文档
   - **前缀补全**（Prefix Completion）：仅从章节边界截断的前缀推断完整文档
   - **章节级组件补全**（Section-Level Component Completion）：完形填空式任务，随机移除一个功能章节，要求从周围章节重建。这一目标特别提供了组合泛化的归纳偏置，并支持对已学技能的受控局部编辑

2. **阶段二：单轮技能利用微调（Single-Turn Skill-Exploitation Fine-Tuning）** -- 在 134,115 条单轮 QA 对上训练，包含短 QA 式样本和真实仓库级场景样本

3. **阶段三：多轮技能利用微调（Multi-Turn Skill-Exploitation Fine-Tuning）** -- 使用完整的多轮智能体交互轨迹训练，让超网络学会参数化技能利用的方法论

**多技能合并机制：**
对于需要多个技能的复杂场景，每个技能被编译为独立的 LoRA 适配器，通过**秩拼接（rank concatenation）**合并低秩因子，并应用**逐适配器范数校准（per-adapter norm calibration）**，防止高范数适配器主导合并结果。

**自我进化与持续学习：**
![[2606.30015_skill_example_page1.png|600]]

自我进化循环在文本空间中运行：技能生成器产生初始文本技能 -> 模型使用参数化技能回答 -> 验证器评估解决方案 -> 反馈用于修订单文本技能（最多 5 轮）。跨任务，已接受的参数化技能通过 Frobenius 范数归一化后，以 EMA（beta=0.1）合并到全局参数化技能中，实现**无需反向传播的测试时持续学习**。

### 关键创新
1. **测试时技能参数化（Test-time Skill Parameterization）** -- 通过超网络在单次前向传播中将自由形式文本技能转换为 LoRA 适配器，消除了模型对在长上下文中定位和遵循复杂文本指令的依赖。这直接解决了困扰 in-context 技能使用的指令遵循瓶颈，尤其对较小模型效果显著
2. **三阶段训练流水线与自监督预训练目标** -- 全量重建、前缀补全和章节级组件补全（完形填空式）的组合，迫使超网络同时捕获技能的全局语义和细粒度操作组件。章节级目标特别提供了组合泛化的归纳偏置
3. **基于秩拼接的多技能组合** -- 不是简单的逐因子组合，而是在更新空间中通过秩拼接合并低秩因子，配合逐适配器范数校准，防止高范数适配器主导，在 529 个多技能 SWE 任务上达到 60.12 的 LLM Judge 分数
4. **测试时持续学习** -- 技能在文本空间中进化（LLM 可推理修订），但在参数空间中验证。跨任务通过 EMA 累积参数化技能，无需反向传播，内存开销可忽略

### 数学公式（如果有）
超网络的核心映射可表示为：

$$\theta_{\text{LoRA}} = \mathcal{H}(\mathbf{z}), \quad \mathbf{z} = \text{Enc}(S_{\text{text}})$$

其中 $\mathcal{H}$ 为超网络，$\text{Enc}$ 为冻结的文本编码器，$S_{\text{text}}$ 为文本技能，$\theta_{\text{LoRA}}$ 为生成的 LoRA 参数。多技能合并时：

$$\theta_{\text{merged}} = \text{Concat}(\theta_1, \theta_2, \dots, \theta_k) \cdot \text{diag}(\alpha_1, \alpha_2, \dots, \alpha_k)$$

其中 $\alpha_i$ 为逐适配器范数校准系数。持续学习中，全局参数化技能 $\theta_{\text{global}}$ 通过 EMA 更新：

$$\theta_{\text{global}} \leftarrow \beta \cdot \theta_{\text{new}} + (1-\beta) \cdot \theta_{\text{global}}, \quad \beta=0.1$$

## 3. 实验怎么设计的？

### 数据集

**技能库：**
- 45.8K 高质量技能，覆盖 13 个领域
- 来源：公共仓库（skills.sh、SkillsMP、skilldb、npm、GitHub）+ 智能体执行轨迹自动挖掘
- 技能文档中位长度：728 tokens（均值 798.27，范围 111-2,048）

**训练数据：**
- 单轮技能利用数据：140,100 总实例，134,115 训练实例（54,220 场景式 + 79,895 非场景式），覆盖 10,936 个独特技能
- 中位每技能 5 个实例（均值 12.26，范围 1-60）
- 对话中位长度：1,511 tokens（均值 1,740.58，范围 155-8,183）

**评估数据集：**
- **SWE 单技能任务**：6 个子任务共 279 个任务 -- Feature/Patch (n=125)、Robustness Fix (n=55)、Refactor/API Migration (n=39)、Performance/Data (n=10)、Diagnosis/Search (n=30)、Configuration/Integration (n=20)
- **SWE 多技能任务**：529 个需要多技能合并的任务
- **HumanEval**：164 个问题（自我进化评估）；31 问题子集（持续学习评估）
- **Skill-Augmented HumanEval**：为 HumanEval 问题附加结构化 SKILL.md 文档（不泄露直接解法）

![[2606.30015_Skill-Augmented-HumanEval-Instance_page1.png|600]]

### 基线方法
1. **SHINE**（Liu et al., 2026）：基于超网络的上下文到 LoRA 方法，使用最终 SHINE 检查点
2. **In-Context**：文本技能放置在上下文窗口中（in-context learning）
3. **No-Skills**：不提供任何参数化或上下文技能
4. 多技能合并对比：**Factor-wise linear merge**（逐因子直接组合）vs **Rank-concatenation merge**（本文方法）
5. 自我进化对比：**Base model**（无技能）、**Base Parametric Skill**（初始生成技能 LoRA）、**Independent self-evolution**（无跨任务累积）

### 评估指标
1. **F1 Score**：模型输出与参考答案的 token 级重叠（0-1 量表）
2. **BERT Score**：使用 RoBERTa-large 计算（0-100 量表）
3. **LLM Judge Score**：DeepSeek-V4-Flash 根据详细评分标准评估语义正确性（0-100 量表）。评分标准：
   - 95-100：完全正确
   - 85-94：强正确
   - 70-84：大部分正确
   - 50-69：部分正确
   - 25-49：弱正确
   - 1-24：大部分不正确
   - 0：不正确
4. **Pass Rate**（HumanEval）：基于执行测试套件的正确/总数比例

![[2606.30015_evaluation_prompt_page1.png|600]]

### 主要结果

**单技能 SWE 任务（6 个子任务平均）：**

| Method | Avg F1 | Avg BERT | Avg LLM Judge |
|--------|--------|----------|---------------|
| SHINE | 0.4071 | 87.86 | 48.48 |
| No-Skill | 0.5047 | 88.81 | 57.65 |
| In-Context | 0.5062 | 88.94 | 57.65 |
| **ParametricSkills** | **0.5460** | **89.40** | **64.09** |

ParametricSkills 相比 In-Context 提升：**+6.44 点 LLM Judge**、**+1.17 BERT**、**+5.53% F1**。值得注意的是，SHINE（48.48）甚至低于 No-Skills（57.65），说明通用上下文到 LoRA 的超网络无法直接用于参数化技能生成，验证了三阶段训练流水线的必要性。

**各子任务 LLM Judge 分数（ParametricSkills vs In-Context）：**

| 子任务 | ParametricSkills | In-Context | 提升 |
|--------|-----------------|------------|------|
| Feature/Patch | 74.20 | 68.12 | +6.08 |
| Robustness Fix | 75.09 | 66.00 | +9.09 |
| Refactor/API Migration | 57.31 | 46.92 | +10.39 |
| Performance/Data | 38.50 | 33.00 | +5.50 |
| Diagnosis/Search | 61.67 | 57.83 | +3.84 |
| Configuration/Integration | 77.75 | 74.00 | +3.75 |

**多技能合并（529 任务）：**

| Method | Avg F1 | Avg Judge |
|--------|--------|-----------|
| Base model | 0.3147 | 12.44 |
| Single parametric skill | 0.3589 | 58.27 |
| Factor-wise linear merge | 0.3366 | 56.15 |
| **Rank-concat merge** | **0.3586** | **60.12** |

秩拼接合并（60.12）优于逐因子线性合并（56.15）和单参数化技能（58.27），验证了在更新空间中通过秩拼接组合适配器配合范数校准的有效性。

**自我进化（HumanEval，164 任务）：**

| Method | Correct/Total | Pass Rate |
|--------|---------------|-----------|
| No Skill | 133/164 | 81.09% |
| Base Parametric Skill | 123/164 | 75.00% |
| **Self-evolved Parametric Skill** | **139/164** | **84.76%** |

初始参数化技能（75.00%）低于无技能基线（81.09%），说明初始生成的技能质量不高。但经过最多 5 轮自我进化后提升至 84.76%，验证了迭代精炼的有效性。

**持续学习（HumanEval 子集，31 任务）：**

| Method | Correct/Total | Pass Rate |
|--------|---------------|-----------|
| Base model | 9/31 | 29.03% |
| Independent self-evolution | 12/31 | 38.71% |
| **Online continual merge** | **16/31** | **51.61%** |

跨任务 EMA 累积带来显著提升（+12.90 个百分点相比独立进化），证明参数化技能的跨任务迁移具有实际价值。

## 4. 消融实验与结论

### 消融设计
论文没有设立独立的传统消融实验章节，但以下实验起到了隐式消融作用：

1. **SHINE 作为超网络基线**：SHINE（48.48 LLM Judge）远低于 No-Skills（57.65），证明通用上下文到 LoRA 的超网络无法忠实地同时压缩技能内容和技能利用方法论。这直接验证了三阶段训练流水线（尤其是技能重建预训练）的必要性。

2. **多技能合并策略对比**：秩拼接合并（60.12）> 逐因子线性合并（56.15）> 单参数化技能（58.27），验证了在更新空间中组合适配器配合范数校准的优越性。

3. **自我进化轮次**：Base Parametric Skill（75.00%）< No Skill（81.09%）< Self-evolved（84.76%），展示了迭代精炼的完整轨迹：初始技能可能有害，但经过多轮进化可以超越无技能基线。

4. **持续累积 vs 独立进化**：Online continual merge（51.61%）vs Independent（38.71%）vs Base model（29.03%），证明跨任务 EMA 累积提供了有意义的迁移。

### 关键结论
- 超网络需要专门的技能重建预训练（不能直接用通用超网络）
- 章节级组件补全目标为组合泛化和局部编辑提供了关键归纳偏置
- 技能合并时，秩拼接+范数校准在更新空间中操作优于在因子空间直接组合
- 参数化技能天然支持增量累积，为测试时持续学习开辟了新范式

## 5. 借鉴价值

### 对该领域的贡献
1. **首次系统地在测试时将文本技能工程化转化为参数化技能**，建立了"文本技能 -> 超网络 -> LoRA 参数 -> 上下文无关推理"的完整范式
2. **解决了文本技能的核心瓶颈**：长上下文中的指令定位和遵循问题，使技能可以在不消耗上下文窗口的情况下被使用
3. **证明了参数化技能的可累积性**，为测试时持续学习（test-time continual learning）提供了初步但可行的技术路线
4. **提供了 45.8K 技能的大规模技能库和 134K 训练实例**，可作为后续研究的公共资源

### 横向对比

| 维度 | In-Context Learning | [[Neural_Procedural_Memory_Implicit_Activation_Steering\|Neural Procedural Memory]] | [[From_Procedural_Skills_to_Strategy_Genes\|Procedural Skills → Strategy Genes]] | **ParametricSkills** |
|------|-------------------|-------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|---------------------|
| 技能表示 | 文本（上下文窗口） | 激活向量（activation steering） | 紧凑 Gene（压缩文本） | LoRA 适配器（模型参数） |
| 是否需要训练 | 否 | 否（training-free） | 需要（Gene 编码器） | 需要（Hypernetwork） |
| 上下文窗口消耗 | 高（随技能增多线性增长） | 零 | 零 | 零 |
| 组合性 | 天然（文本拼接） | 有限 | 有限 | 秩拼接+范数校准 |
| 可累积性 | 有限 | 有限 | 有限 | 天然（EMA 合并） |
| 指令遵循质量 | 长上下文下降 | 不依赖指令 | 不依赖指令 | 不依赖指令 |
| 系统复杂度 | 低 | 中 | 中 | 高（需训练超网络+技能库） |

### 局限性
1. **技能库和微调轨迹可进一步扩展**：当前 45.8K 技能和 134K 训练实例仍有提升空间，更大规模的训练数据可能进一步增强超网络能力
2. **依赖 SHINE 预训练检查点**：ParametricSkills 目前依赖 SHINE 检查点进行超网络初始化。超越此检查点并进一步扩展超网络架构可能释放更大潜力
3. **持续学习中的分布偏移**：虽然 ParametricSkills 在持续学习方面展现了潜力，但无法应对更长学习迭代中的分布偏移。作者认为改进的超网络架构可以缓解此问题
4. **仅评估了 SWE 场景**：虽然覆盖了 6 个子任务类型，但其他领域（如数学推理、科学问答、多模态任务）的效果未知
5. **LoRA 容量限制**：有限秩的 LoRA 适配器能压缩多少技能信息？当技能数量或复杂度增长时可能存在信息瓶颈

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Neural_Procedural_Memory_Implicit_Activation_Steering|Neural Procedural Memory]]
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]
- [[From_Procedural_Skills_to_Strategy_Genes|Procedural Skills → Strategy Genes]]
- [[SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]]
- [[Ctx2Skill_From_Context_to_Skills|Ctx2Skill]]
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights]]

### 对比分析

| 对比维度 | Neural Procedural Memory | SkillEvolBench | Strategy Genes | **ParametricSkills** |
|----------|--------------------------|----------------|----------------|---------------------|
| 核心机制 | 激活空间中的向量导向 | 文本技能演化基准 | 紧凑 Gene 编码 | LoRA 超网络参数化 |
| 技能形态 | 隐式激活向量 | 显式文本 | 压缩文本（Gene） | 模型参数（LoRA） |
| 训练方式 | Training-free | 文本层面演化 | 训练 Gene 编码器 | 训练超网络 |
| 上下文依赖 | 无 | 有（文本在上下文中） | 无 | 无 |
| 可累积性 | 未探索 | 未探索 | 有限 | 核心特性（EMA 合并） |
| 持续学习 | 不支持 | 不支持 | 不支持 | 原生支持（测试时） |

### 位置定位

ParametricSkills 在 agent skill 表示领域占据了独特的位置 -- **参数化技能表示（Parametric Skill Representation）**。它与 Neural Procedural Memory（隐式激活向量）和 Strategy Genes（紧凑文本编码）形成了一条从"完全隐式"到"紧凑编码"到"参数化"的表示光谱：

```
隐式激活向量（NPM）→ 紧凑文本编码（Strategy Genes）→ 参数化 LoRA（ParametricSkills）→ 显式文本（In-Context / SkillEvolBench）
```

从左到右，可解释性递减，但集成度和上下文独立性递增。ParametricSkills 在"紧凑性"和"可用性"之间找到了一个平衡点：LoRA 适配器比文本紧凑得多，比激活向量更具可控性和可组合性，且支持通过 EMA 进行增量累积。

**对 memory-to-skill 方向的启示**：ParametricSkills 为 memory-to-skill 提供了第三种选择 -- 除了"显式文本技能"和"隐式激活向量"之外，还可以是"参数化技能"。Memory -> skill -> parameter 的链条意味着：从 memory 提取的技能最终可以集成到模型权重中，实现真正的"学到"而非"提示"。这为构建自进化智能体提供了新的技术路径：智能体在交互中积累经验 -> 经验提炼为文本技能 -> 文本技能通过超网络编译为参数 -> 参数累积形成持续改进的能力。

## 我的评价

**8.5/10** -- 将文本技能编译为 LoRA 参数是一次优雅的范式创新，三阶段训练流水线设计扎实，持续学习能力尤为亮眼，但对 SHINE 的依赖和仅限 SWE 的评估范围限制了其通用性。

## 相关论文
- [[Neural_Procedural_Memory_Implicit_Activation_Steering|Neural Procedural Memory]] -- 激活导向的隐式程序记忆
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] -- 从经验到技能的演化基准
- [[From_Procedural_Skills_to_Strategy_Genes|Procedural Skills → Strategy Genes]] -- 程序技能到策略基因的压缩
- [[SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]] -- 技能 token 效率优化
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights]] -- 技能蒸馏到权重
- [[Ctx2Skill_From_Context_to_Skills|Ctx2Skill]] -- 从上下文到技能的反向路径
- [[AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution|AutoSkill]] -- 经验驱动的终身技能学习
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] -- 编码智能体的自进化技能

## 外部资源
- [arXiv](https://arxiv.org/abs/2606.30015)
- [PDF](https://arxiv.org/pdf/2606.30015)
- 代码/项目页面：暂无公开链接