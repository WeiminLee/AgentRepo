---
date: "2026-08-11"
paper_id: "2608.05970"
title: "SkillMemo: Expert-guided Skill Memory Framework for Compositional Embodied Manipulation"
aliases: [SkillMemo]
authors: "Changyuan Wang, Chubin Zhang, Zhenyu Wu, Runhao Li etc."
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-memory
  - embodied-manipulation
  - MoE
  - compositional-generalization
  - robotics
  - episodic-memory
quality_score: "8.3/10"
related_papers:
  - "MemoryVLA"
  - "MSCE"
  - "HiSkill"
  - "D2Skill"
  - "ASPIRE"
  - "Anything2Skill"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# SkillMemo: Expert-guided Skill Memory Framework for Compositional Embodied Manipulation

## 基础信息
- **论文ID**：2608.05970
- **作者**：Changyuan Wang, Chubin Zhang, Zhenyu Wu, Runhao Li, Angyuan Ma, Ke Chao, Yinan Liang, Xiuwei Xu, Ziwei Wang, Yansong Tang, Jiwen Lu
- **机构**：清华大学深圳国际研究生院、清华大学自动化系、南洋理工大学、北京师范大学
- **发布时间**：2026-08-06（v1）
- **会议/期刊**：arXiv preprint (cs.RO, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.05970) | [PDF](https://arxiv.org/pdf/2608.05970) | [项目页](https://changyuanwang17.github.io/SkillMemo/)

## 摘要

### 英文摘要
Embodied visuomotor models, including Diffusion Policy (DP) and Vision-Language-Action (VLA) models, have demonstrated promising performance on robotic manipulation benchmarks. However, their potential remains fundamentally constrained by the scarcity of large-scale embodied trajectory datasets, leading to insufficient compositional generalization in out-of-distribution (OOD) scenarios with limited capability to capture reusable skill structures. To address this limitation, we propose Skill-Based Memory (SkillMemo) framework that implicitly decomposes long-horizon demonstrations into latent atomic skills and integrates skill-level features into a dynamic episodic memory bank for solving compositional tasks. Specifically, we first introduce an expert-guided trajectory segmentation module built upon a Mixture-of-Experts (MoE) architecture, which implicitly partitions trajectories into distinct skill primitives represented by learned gating coefficients. We further design a skill-level episodic memory architecture that stores compact skill representations as retrievable key-value pairs. During inference, the memory bank retrieves the most relevant skill primitives which are subsequently fused with the model's current gating distribution, providing a robust contextual prior to refine action predictions. Extensive experiments on the simulation benchmark and real-world manipulation tasks demonstrate that SkillMemo consistently enhances both DP and VLA backbones, achieving state-of-the-art performance and outperforming $\pi_{0.5}$, while exhibiting strong compositional generalization to unseen task configurations.

### 中文翻译
具身视运动模型（包括 Diffusion Policy 和 VLA 模型）在机器人操作基准上展现了亮眼性能，但其潜力被大规模具身轨迹数据的稀缺性所根本性制约，导致在分布外场景中组合泛化能力不足，且缺乏捕捉可复用技能结构的能力。为解决这一局限，本文提出 Skill-Based Memory (SkillMemo) 框架，隐式地将长程演示分解为潜在原子技能，并将技能级特征集成到动态情景记忆库中，用于解决组合任务。具体地，首先引入基于 Mixture-of-Experts (MoE) 架构的专家引导轨迹分割模块，隐式地将轨迹划分为由学习到的门控系数表示的技能原语。进一步设计技能级情景记忆架构，将紧凑的技能表示存储为可检索的键值对。推理时，记忆库检索最相关的技能原语，融合到模型当前的门控分布中，提供鲁棒的上下文先验来精化动作预测。在仿真基准和真实世界操作任务上的大量实验表明，SkillMemo 持续提升 DP 和 VLA 主干网络，达到 SOTA 性能且超越 $\pi_{0.5}$，同时展现出对未见过的任务配置的强组合泛化能力。

## 1. 解决什么问题？

### 背景
具身视运动模型（如 Diffusion Policy 和 VLA 模型）近年来在机器人操作领域取得了巨大成功。DP 将控制建模为迭代去噪过程，VLA 模型则通过大规模视觉-语言预训练后再用机器人轨迹微调。但这些模型从根本上受限于**大规模机器人数据集的高昂采集成本**——训练数据不足时，学到的策略往往是"整体性"的，无法捕捉到可复用的行为结构。当面对**未见过的物体-容器-指令组合**（即 OOD 场景）时，性能急剧下降。

### 问题是什么
现有方法缺乏对**行为层面技能级特征**的显式记忆机制。具体来说：
1. **整体式策略缺乏可组合性**：传统 VLA 把整个轨迹用单一网络编码，无法分解出独立的技能原语，因此面对新组合时无从复用已有经验。
2. **现有记忆方法粒度太粗**：MemoryVLA 等方案存储的是**整体视觉-语义特征**（场景级），缺乏对**细粒度行为模式**（技能级）的结构化存储与检索能力。
3. **组合泛化需要技能级重用**：要让机器人应对"从未见过的物体-容器搭配"，必须能从过往经验中提取并组合原子技能。但现有方法要么不做分解（纯 VLA/DP），要么依赖显式动作标签或外部知识库。

核心问题：**能否在不依赖显式动作标签的前提下，隐式地从演示轨迹中分解出原子技能，并以结构化的方式存储和检索，从而实现鲁棒的组合泛化？**

## 2. 用了什么方法？

### 核心思想
SkillMemo 通过 **MoE 架构隐式地将长程轨迹分解为原子技能原语**，并将每个技能的门控分布（gating profile）作为紧凑表示存入**键值情景记忆库**。推理时，根据当前观测检索最相关的历史技能，将其门控分布与当前预测融合，提供行为先验来精化动作预测。一句话：**把"过往经验中的行为片段"显式记忆下来，遇到新组合时按需拼接复用。**

### 方法架构
![[2608.05970_Comparison_page1.png|1209]]

*图 2：SkillMemo 框架总览。Expert-Guided Trajectory Segmentation 模块通过 MoE 路由隐式提取原子技能；Skill-Level Memory Architecture 结构化存储并动态修剪这些门控分布，使推理时能根据上下文检索，实现组合泛化。*

![[2608.05970_Visualization_page1.png|800]]

*图 3：专家激活权重可视化。门控系数在关键动作阶段（如抓碗、开灶）出现明显峰值，验证了 MoE 模块成功隐式地让专家网络专门化到不同的语义运动原语。*

### 关键创新
1. **专家引导的隐式轨迹分割（EGTS）** — 基于 MoE 架构，用门控网络的激活模式隐式地划分轨迹为原子技能，无需显式动作标签或手工分割边界。通过 Partial Information Decomposition (PID) 损失鼓励专家间的互补专门化。
2. **技能级情景记忆架构（SLMA）** — 将每个技能段的门控分布作为键值对存入记忆库，推理时通过余弦相似度检索最相关的 N 个技能，融合到当前门控分布中，提供行为先验。
3. **动态记忆更新与修剪机制** — 有限容量记忆库中，基于时间戳、使用频率、检索可靠性三指标进行优先级修剪，模拟人类认知中的遗忘机制，保持记忆库紧凑且相关。

### 数学公式

**MoE 层计算**：给定中间特征 $h_t$，MoE 层输出为：
$$y_t = \sum_{i=1}^{N} g_i(h_t) \cdot E_i(h_t)$$

**PID 损失**（鼓励专家专门化与互补）：
$$\mathcal{L}_{\text{PID}} = -[I(\{A,B\}; G) - I(A; G) - I(B; G)]$$

**记忆键（压缩表示）**：对每个技能段 $\tau_m$ 做时间聚合：
$$k_m = \frac{1}{L} \sum_{t \in \tau_m} h_t$$

**推理时检索**：当前观测特征 $q_t$ 与记忆键 $k_m$ 的余弦相似度：
$$s(q_t, k_m) = \frac{q_t \cdot k_m}{\|q_t\|\|k_m\|}$$

**记忆融合**：检索到的门控分布与当前预测加权平均：
$$g'(q_t) = \lambda g(q_t) + (1-\lambda) \frac{1}{N} \sum_{n=1}^{N} v_n[t']$$

## 3. 实验怎么设计的？

### 数据集
- **LIBERO 基准**[34]：包含 Goal、Spatial、Object、Long 四个任务套件，每套 10 个不同操作任务。LIBERO-Long 专门测试长程操作能力。采用 7-DoF Franka Panda 机器人，输入为单张 RGB 图像 + 语言指令，输出 7 维连续动作（6-DoF 末端位姿 + 夹爪指令）。
- **真实世界 UR5e 任务**：5 个接触性操作任务（Strawberry in Bowl、Lemon on Plate、Corn in Pot、Butter in Pot、Chip Bucket on Table），每任务 50 条专家演示，40 次独立 rollout 评估。

### 基线方法
- **DP 骨干**：Diffusion Policy [1]、Sparse Diffusion Policy [2]、Consistency Policy [35]、IMLE Policy [3]、STEP [36]
- **VLA 骨干**：OpenVLA [8]、TriVLA [37]、CogACT [38]、$\pi_0$ [21]、$\pi_{0.5}$ [7]、MemoryVLA [18]、UniAct [15]、UniVLA [6]
- 所有 SkillMemo 版本在对应骨干上叠加 EGTS + SLMA 模块

### 评估指标
- **成功率（Success Rate）**：每任务 50 次 rollout 的平均成功率（LIBERO）、每任务 40 次 rollout 的平均成功率（真实世界）
- **OOD 组合泛化**：在未见过的物体-容器组合上评估，测试技能的可迁移组合能力

### 主要结果

**DP 骨干对比（模拟环境）**：

| 模型 | Push-T | BlockPush | Kitchen | 平均 |
|------|--------|-----------|---------|------|
| DP [1] | 52.9 | 73.6 | 57.1 | 61.2 |
| SDP [2] | 53.5 | 72.9 | 56.3 | 60.9 |
| CP [35] | 53.2 | 73.2 | 56.0 | 60.8 |
| IMLE [3] | 53.7 | 77.2 | 57.5 | 62.8 |
| STEP [36] | 49.7 | 76.9 | 58.1 | 61.6 |
| **SkillMemo** | **55.2** | **78.1** | **60.6** | **64.6** |

**VLA 骨干对比（LIBERO 基准）**：

| 方法 | 参数量 | Goal | Spatial | Object | Long | 平均 |
|------|--------|------|---------|--------|------|------|
| OpenVLA [8] | 7.0B | 78.0 | 85.0 | 86.8 | 54.0 | 76.0 |
| CogACT [38] | 7.6B | 90.2 | 97.2 | 98.0 | 88.8 | 93.2 |
| $\pi_0$ [21] | 3.3B | 95.8 | 96.8 | 98.8 | 85.2 | 94.2 |
| MemoryVLA [18] | 7.3B | 96.4 | 98.4 | 98.4 | 93.4 | 96.5 |
| UniAct [15] | 0.5B | 68.7 | 72.1 | 75.7 | 51.4 | 67.2 |
| **UniAct-SkillMemo** | 0.6B | **73.4** | **80.2** | **79.8** | **57.2** | **72.7** |
| UniVLA [6] | 8.5B | 91.8 | 96.5 | 95.6 | 92.0 | 93.9 |
| **UniVLA-SkillMemo** | 8.9B | **94.5** | **98.1** | **97.8** | **93.2** | **95.9** |
| $\pi_{0.5}$ [7] | 3.3B | 98.0 | 98.8 | 98.2 | 92.4 | 96.8 |
| **$\pi_{0.5}$-SkillMemo** | 3.6B | **99.0** | **99.4** | **98.2** | **95.4** | **98.0** |

**真实世界单任务**：

| 模型 | Strawberry in Bowl | Lemon on Plate | Corn in Pot | Butter in Pot | Chip Bucket on Table |
|------|-------------------|---------------|------------|--------------|---------------------|
| DP | 77.5 | 77.5 | 82.5 | 62.5 | 67.5 |
| **SkillMemo** | **82.5** | **80.0** | **90.0** | **75.0** | **77.5** |

**真实世界 OOD 组合泛化**：

| 未见任务 | Strawberry in Bowl | Lemon on Plate | Butter in Pot | DP | **SkillMemo** |
|---------|-------------------|---------------|--------------|-----|-------------|
| Strawberry in Bowl | ✓ | ✓ | | 77.5 | **82.5** |
| Lemon on Plate | ✓ | ✓ | | 77.5 | **80.0** |
| Strawberry on Plate | ✓ | ✓ | | 65.0 | **75.0** |
| Lemon in Bowl | ✓ | ✓ | | 62.5 | **75.0** |
| Strawberry in Pot | ✓ | ✓ | ✓ | 60.0 | **70.0** |
| Lemon in Pot | ✓ | ✓ | ✓ | 57.5 | **72.5** |
| Butter in Bowl | ✓ | ✓ | ✓ | 65.0 | **70.0** |
| Butter on Plate | ✓ | ✓ | ✓ | 60.0 | **67.5** |

## 4. 消融实验与结论

### 消融设计

**EGTS + SLMA 逐模块消融**（UniAct 骨干，LIBERO 三套件）：

| EGTS | SLMA | Goal | Spatial | Object |
|------|------|------|---------|--------|
|  |  | 68.7 | 72.1 | 75.7 |
| ✓ |  | 71.1 | 78.6 | 79.3 |
| ✓ | ✓ | 73.4 | 80.2 | 79.8 |

**DP 骨干消融**：

| EGTS | SLMA | Push-T | BlockPush | Kitchen |
|------|------|--------|-----------|---------|
|  |  | 52.9 | 73.6 | 57.1 |
| ✓ |  | 53.6 | 76.5 | 59.1 |
| ✓ | ✓ | 55.2 | 78.1 | 60.6 |

**专家数量影响**：

| 专家数 N | Goal | Spatial | Object | 推理时间 (s) |
|---------|------|---------|--------|-------------|
| 1 | 68.7 | 72.1 | 75.7 | 3.20 |
| 2 | 69.7 | 75.6 | 77.9 | 2.78 |
| 3 | 70.3 | 76.3 | 78.5 | 3.60 |
| 5 | 71.1 | 78.6 | 79.3 | 3.93 |
| 8 | 72.3 | 78.9 | 79.5 | 5.43 |
| 10 | 72.7 | 79.5 | 80.1 | 7.94 |

### 关键结论
1. **EGTS 单独已有效**：仅添加 EGTS（隐式轨迹分割）就在所有任务套件上带来一致提升，证实 MoE 隐式分解的有效性。
2. **SLMA 进一步增益**：叠加记忆架构后，在需要组合推理的任务（Spatial、Object）上增益更显著，符合"记忆提供技能级先验"的设计目标。
3. **专家数 N=5 为最优性价比**：超过 5 个专家后精度提升边际递减，但推理时间线性增长（N=10 时达 7.94s），因此取 N=5 为默认配置。
4. **专家激活与语义动作对齐**：门控权重在关键动作时刻（如抓碗、开灶）出现显著峰值，验证了 MoE 的隐式分割确实捕捉到了语义上有意义的运动原语。

## 5. 借鉴价值

### 对该领域的贡献
1. **首次将 MoE 隐式分解 + 情景记忆组合应用于具身操作**：此前 MoE 在机器人领域多用于多任务策略混合（如 Sparse DP），但从未被用于隐式技能分割和记忆检索。SkillMemo 提供了一个轻量级、无需显式标签的技能分解与复用方案。
2. **即插即用，兼容主流 VLA/DP 骨干**：EGTS 和 SLMA 作为附加模块，可无缝集成到任意 VLA 或 DP 骨干中，且实验验证了在 UniAct、UniVLA、$\pi_{0.5}$ 等不同规模骨干上均有效。
3. **真实世界 OOD 组合泛化的有力证据**：在未见过的物体-容器组合上稳定提升 7.5-15% 的成功率，证实了技能级记忆对组合泛化的关键作用。

### 横向对比
- **vs MemoryVLA**：MemoryVLA 存储的是**整体视觉-语义特征**（场景级），而 SkillMemo 存储的是**分解后的门控行为分布**（技能级）。MemoryVLA 更擅长场景理解，SkillMemo 更擅长行为复用。实验显示 SkillMemo 在 LIBERO 上平均 98.0% vs MemoryVLA 96.5%。
- **vs [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]**：MSCE 面向 LLM 智能体，做三层记忆治理 + 技能结晶，**免训练**但依赖语言模型推理。SkillMemo 面向机器人，用 MoE 做**隐式可训练**的技能分解，记忆是**门控分布**而非文本策略。两者互补：MSCE 适合高层的策略治理，SkillMemo 适合低层的动作原语复用。
- **vs [[HiSkill_Empowering_LLM_Agents_with_Hierarchical_Skill_Graphs|HiSkill]]**：HiSkill 用图组织技能间关系（分解/时序/兼容/支撑/恢复），SkillMemo 用 MoE 隐式编码"哪些专家在何时激活"。HiSkill 更侧重关系建模，SkillMemo 更侧重隐式发现 + 记忆检索。
- **vs [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]]**：D2Skill 用双粒度（任务级 + 步骤级）技能库 + 效用感知维护，面向 agentic RL。SkillMemo 用单粒度（技能级门控分布）+ 时间/频率/可靠性三指标修剪，面向机器人操作。两者在技能维护策略上思路相似。
- **vs [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]]**：ASPIRE 在 code-as-policy 范式下通过失败诊断 + 修复蒸馏技能，是**显式符号化**的技能。SkillMemo 是**隐式学习**技能表示（门控权重）。ASPIRE 的技能可读可编辑，SkillMemo 的技能更紧凑但不可解释。
- **vs [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]]**：Anything2Skill 从外部知识库编译技能契约，SkillMemo 从轨迹隐式学习技能。前者面向 RAG 场景，后者面向机器人操作。

### 局限性
1. **技能不可解释**：MoE 门控权重虽然隐式编码了技能，但无法像文本或代码技能那样被人理解或编辑。这使得"技能审计"和"技能修正"变得困难。
2. **记忆容量有限**：Mmax=1000 的记忆库在长程终身学习场景中可能不够，且修剪策略（时间/频率/可靠性）相对简单，可能过早丢弃潜在有用的技能。
3. **仅限连续动作空间**：方法针对机器人操作（6-DoF 末端位姿 + 夹爪）设计，能否推广到离散动作空间（如 GUI 操作）或对话式任务尚不明确。
4. **MoE 训练开销**：虽然推理时开销可控，但训练时 MoE 的负载均衡和 PID 损失增加了训练复杂度。
5. **缺乏跨具身验证**：实验仅在 Franka Panda 和 UR5e 上验证，未测试跨机器人形态的迁移能力。

## 我的评价

**8.3/10** — 干净利落的技术路线：MoE 隐式分割 + 情景记忆检索，结构清晰、实验充分、即插即用。作为"把技能记忆引入具身操作"的实证工作，论文在 LIBERO 和真实世界都给出了令人信服的改进。但技能不可解释 + 缺乏终身学习场景验证，限制了其在更广泛应用中的可信度。与 MSCE 的治理式技能管线形成有趣对比：SkillMemo 重隐式学习，MSCE 重显式治理。

## 相关论文
- [[MemoryVLA_Perceptual-Cognitive_Memory_in_Vision-Language-Action_Models|MemoryVLA]] — 同类记忆增强 VLA 方法，但使用整体视觉-语义记忆而非技能级门控分布
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — 面向 LLM 的记忆-技能协同进化治理，与 SkillMemo 形成隐式 vs 显式、连续动作 vs 离散动作的鲜明对比
- [[HiSkill_Empowering_LLM_Agents_with_Hierarchical_Skill_Graphs|HiSkill]] — 层次技能图组织技能间关系，SkillMemo 用 MoE 隐式编码技能激活模式
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] — 双粒度技能库 + 效用感知维护，与 SkillMemo 在记忆维护策略上相似
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 机器人领域通过失败诊断蒸馏显式技能，与 SkillMemo 的隐式学习形成对比
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 从外部知识编译技能，SkillMemo 从轨迹隐式学习

## 外部资源
- [arXiv 论文页](https://arxiv.org/abs/2608.05970)
- [PDF 下载](https://arxiv.org/pdf/2608.05970)
- [项目主页](https://changyuanwang17.github.io/SkillMemo/)
- 代码：暂未公开