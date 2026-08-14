---
date: "2026-06-29"
paper_id: "arXiv:2606.29824"
title: "Neural Procedural Memory: Implicit Activation Steering"
authors: "Chengfeng Zhao, Yuqiao Tan, Shizhu He, Yequan Wang, Jun Zhao, Kang Liu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - activation-steering
  - procedural-memory
  - representation-engineering
  - contrastive-learning
quality_score: "8.0/10"
pdf_path: "2606.29824.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# Neural Procedural Memory: Implicit Activation Steering

## 基础信息
- **论文ID**：arXiv:2606.29824
- **作者**：Chengfeng Zhao, Yuqiao Tan, Shizhu He, Yequan Wang, Jun Zhao, Kang Liu（通讯作者）
- **机构**：中国科学院自动化研究所；中国科学院大学；北京智源人工智能研究院
- **发布时间**：2026-06-29
- **会议/期刊**：arXiv preprint (cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2606.29824) | [PDF](https://arxiv.org/pdf/2606.29824) | [本地PDF](2606.29824.pdf)

## 摘要

### 英文摘要
While Large Language Models (LLMs) excel as static solvers, transforming them into autonomous agents remains challenging. This transition requires continuous environmental interaction, yet current agents lack the necessary persistent procedural memory. Existing approaches predominantly employ Retrieval-Augmented Generation (RAG) to inject explicit textual guidelines into model contexts. However, relying solely on symbolic instructions can introduce a text-action disconnect, frequently failing to activate the internal representations necessary for correct task execution. To address this, the paper introduces Neural Procedural Memory (NPM), a training-free framework that represents agent memory through implicit activation steering rather than explicit instructions. By distilling procedural skills from historical contrastive experiences into steering vectors in the activation space, NPM directly activates the task-relevant neural mechanisms to guide task execution. Evaluations across four agent benchmarks show that NPM performs comparably to baselines using explicit textual instructions. Furthermore, the results show that combining implicit steering with explicit workflows provides complementary advantages, leading to more robust task execution. Representational analyses indicate that these steering vectors encode consistent task logic, forming organized structures within the activation space. These findings suggest that implicit activation steering provides a promising approach for managing agent memory.

### 中文翻译
LLM 作为静态求解器表现出色，但将其转化为自主 agent 仍具挑战性，因为 agent 需要持续的环境交互，而当前 agent 缺乏所需的持久程序性记忆。现有方法主要依赖 RAG 将显式文本指南注入模型上下文。然而，仅依赖符号化指令会引入**文本-行动脱节**问题——文本指令往往无法激活执行正确任务所需的内部表征。本文提出 **Neural Procedural Memory（NPM）**，一个免训练框架，通过**隐式激活引导**而非显式指令来表示 agent 记忆。NPM 将历史对比经验中的程序性技能蒸馏为激活空间中的引导向量，直接激活任务相关的神经机制来指导任务执行。在四个 agent 基准上的评估表明，NPM 与使用显式文本指令的基线方法性能相当，且隐式引导与显式工作流结合能提供互补优势，带来更鲁棒的任务执行。表征分析显示，这些引导向量编码了一致的任务逻辑，在激活空间中形成有组织的结构。这些发现表明，隐式激活引导为管理 agent 记忆提供了一条有前景的路径。

## 1. 解决什么问题？

### 背景
当前 LLM agent 系统普遍依赖**显式记忆**（explicit memory）——即用文本形式存储和检索经验、指南、工作流，然后在推理时注入到 prompt 上下文中。这种方法本质上是 RAG 范式：记忆 = 可检索的文本片段。

但这里有一个关键盲区：**文本指令和神经网络的实际执行之间存在鸿沟**。一段写得再好的文本指南，也不一定能可靠地激活模型中负责执行该任务的那些神经元回路。就像你告诉一个人"骑自行车时要保持平衡"，这串文字和他实际调动身体平衡的神经机制是两码事。

### 问题是什么
作者称之为 **text-action disconnect（文本-行动脱节）**：显式文本指令可能无法一致地转化为连续的动作序列。具体表现为：

1. **符号化指令的局限**：RAG 检索到的文本指南只是符号层面的指导，而 agent 的实际行为由模型内部的激活模式决定。两者之间没有直接映射关系。
2. **已有激活引导方法的粗糙**：CAA（Contrastive Activation Addition）和 Mass-Mean 等现有方法在整个数据集上应用固定的激活偏移，无法针对具体任务动态调整。
3. **无法利用失败经验**：大多数 agent 记忆系统只存储成功的经验，但失败轨迹中包含大量关于"什么不该做"的信息，这些信息被浪费了。

**核心矛盾**：记忆需要从"显式文本"变成"隐式神经表征"，才能绕过文本-行动脱节问题，直接调控 agent 的行为。

## 2. 用了什么方法？

### 核心思想
**把程序性记忆从"文本指令"改成"激活空间中的引导向量"**。30 秒版本：与其告诉 agent "你应该这样做"，不如直接在它的神经网络里"拧"一下，让它自然地做出正确行为。这个"拧"的方向和力度，是从历史成功和失败的对比中学习出来的。

### 方法架构

![[2606.29824_method_page1.png|800]]

NPM 框架包含三个阶段：

**阶段一：对比经验构建（Contrastive Experience Construction）**

在两种粒度上构建正负样本对：

- **轨迹间对比（Inter-trajectory）**：同一任务的成功轨迹 vs 失败轨迹，捕捉全局层面的"从失败到成功"的行为转变。对于每个训练任务，采样 16 条轨迹（温度 0.7，top-p 0.8，top-k 20），将成功和失败轨迹配对。
- **轨迹内对比（Intra-trajectory）**：在一条失败轨迹内部，定义"退化步骤集"（Degenerate Step Set）和"有效步骤集"（Effective Step Set）。退化步骤包括两类：冗余动作（连续重复相同命令）和无效动作（触发环境特定错误反馈）。通过启发式规则自动检测，误报率仅 0.61%，漏报率 6.34%。

轨迹内对比的设计解决了复杂任务中 agent 可能永远无法获得成功轨迹的冷启动问题——即使没有成功轨迹，也能从失败轨迹内部提取对比信号。

**阶段二：引导向量提取（Steering Vector Extraction）**

将文本对比转化为几何变换：
- 轨迹间对比：取完整轨迹的最后一个 token 的隐状态
- 轨迹内对比：对每个步骤内的 token 做 mean-pooling，再跨步骤取平均

这些表征被预计算并存储为历史任务的对比对集合，作为原始程序性记忆库。

**阶段三：推理时检索-合成-干预（Retrieval-Synthesis-Intervention）**

1. **检索**：用 dense retriever（sentence-transformers/all-mpnet-base-v2）找到 top-K 个最相似的历史任务（K=8）
2. **合成**：聚合检索到的表征集合，通过 PCA 提取对比差异的主导主成分，得到一个任务特定的引导向量
3. **干预**：在自回归生成过程中，每一步将引导向量注入残差流：`h_{l,t} = h_{l,t} + α · v_l(q)`，其中 α 是控制干预强度的标量

**粒度选择策略**：根据任务复杂度动态选择轨迹间或轨迹内引导。如果检索到的成功轨迹平均长度 L_q 超过基准全局平均长度的 1.5 倍，选择轨迹内引导（针对长程任务中的局部动作错误）；否则选择轨迹间引导（针对宏观规划指导）。

**校准机制**：通过 KL 散度校准动态选择最优 α，确保修改后的 next-token 分布不会过度偏离原始分布。

### 关键创新
1. **隐式激活引导作为 agent 记忆新范式** — 不再用 RAG 注入文本指令，而是直接在激活空间中用连续向量调控 agent 行为，从根源上绕过文本-行动脱节问题。完全免训练，不需要参数更新。

2. **双粒度对比经验提取** — 同时利用轨迹间（成功 vs 失败）和轨迹内（有效步骤 vs 退化步骤）的对比信号。轨迹内对比尤其巧妙：即使 agent 在复杂任务中永远没成功过，也能从失败轨迹内部提取"什么不该做"的信息。

3. **检索增强的动态引导向量合成** — 不同于 CAA/Mass-Mean 在整个数据集上使用固定的激活偏移，NPM 检索上下文相关历史任务，通过 PCA 动态合成任务特定的引导向量。这比静态方法提供了更精确的行为修正。

4. **可解释的引导向量** — 通过稀疏字典学习（16 维，top-3 稀疏度），将引导向量分解为语义上有意义的行为原语（behavioral primitives）。例如，"对食物物品的初始搜索规划"、"过早声明任务完成"、"空检查后系统性搜索柜子"。这揭示了引导向量的内部结构：轨迹间引导通过分布式、宏观调制运作（归一化熵 0.919），而轨迹内引导产生更集中、更有针对性的修正（top-3 集中度 43.6% vs 38.0%）。

### 数学公式

**引导向量注入**：
$$h_{l,t}^{\prime} = h_{l,t} + \alpha \cdot v_l(q)$$

其中 $h_{l,t}$ 是第 $l$ 层第 $t$ 步的残差流隐状态，$v_l(q)$ 是任务 $q$ 的引导向量，$\alpha$ 是干预强度。

**KL 散度校准**：
$$\alpha^* = \arg\max_{\alpha} \text{Score}(p_{\alpha}) \quad \text{s.t.} \quad D_{KL}(p_{\alpha} \| p_{\text{orig}}) \leq \tau$$

其中 $p_{\text{orig}}$ 是原始 next-token 分布，$p_{\alpha}$ 是干预后的分布，$\tau$ 是散度阈值。

## 3. 实验怎么设计的？

### 数据集
四个模拟 agent 基准：

| 基准 | 描述 | 任务类型 | 最大轮次 |
|------|------|----------|----------|
| **ALFWorld** | 文本化具身环境，agent 在模拟房间中导航并与家居物品交互 | 家居物品操作（找、清洁、加热、放置） | 50 |
| **WebShop** | 模拟电商网站，agent 执行搜索查询、浏览商品页面、选择匹配用户指令的商品 | 网络购物 | 15 |
| **ScienceWorld** | 小学科学实验室模拟，agent 遵循严格的程序逻辑进行实验 | 科学实验程序 | 30 |
| **BabyAI** | 部分可观测网格世界，agent 执行序列移动和操作命令 | 网格世界导航与操作 | 20 |

**数据构建**：对每个训练任务，使用目标模型采样 16 条轨迹（温度 0.7，top-p 0.8，top-k 20）。检索数量 K=8。

### 基线方法

| 范式 | 方法 | 描述 |
|------|------|------|
| 无记忆 | No Memory | 基座模型，无任何记忆增强 |
| 显式 | Insights | 全局程序性指南（Zhao et al., 2024）——文本化原则 |
| 显式 | Workflows | 具体执行模式（Wang et al., 2025b）——逐步文本指导 |
| 隐式 | CAA | 对比激活加法（Panickssery et al., 2024）——整个数据集上的固定激活偏移 |
| 隐式 | Mass-Mean | （Marks and Tegmark, 2024）——整个数据集上的固定均值差异 |
| 隐式 | **NPM（Ours）** | 来自对比经验的动态任务特定引导向量 |
| 混合 | NPM + Workflows | 隐式引导与显式文本工作流结合 |

### 评估指标
- **ALFWorld**：成功率（%）
- **WebShop**：平均奖励
- **ScienceWorld**：平均奖励
- **BabyAI**：平均奖励
- **Avg**：四个基准的综合平均分

### 主要结果

![[2606.29824_fused_comparison_page1.png|800]]

**主实验结果（Table 1）**：

| 模型 | 方法 | ALFWorld | WebShop | ScienceWorld | BabyAI | Avg |
|------|------|----------|----------|--------------|--------|-----|
| MiniCPM3-4B | No Memory | 23.88 | 32.21 | 7.29 | 27.00 | 22.60 |
| MiniCPM3-4B | Insights | 28.36 | 47.96 | 10.0 | 27.78 | 28.53 |
| MiniCPM3-4B | Workflows | 32.84 | 54.97 | 10.5 | 32.39 | 32.68 |
| MiniCPM3-4B | CAA | 23.88 | 13.85 | 6.29 | 30.29 | 18.58 |
| MiniCPM3-4B | Mass-Mean | 26.87 | 34.21 | 8.02 | 29.73 | 24.71 |
| MiniCPM3-4B | **NPM** | 31.34 | 43.53 | 8.70 | 31.91 | 28.87 |
| MiniCPM3-4B | **NPM + Workflows** | 38.81 | 51.21 | 10.97 | 36.90 | 34.47 |
| Qwen3-4B | No Memory | 30.60 | 44.81 | 18.40 | 18.75 | 28.14 |
| Qwen3-4B | **NPM** | 40.30 | 48.00 | 18.20 | 19.04 | 31.39 |
| Qwen3-4B | **NPM + Workflows** | 61.19 | 47.84 | 21.97 | 19.38 | 37.60 |
| Qwen3-8B | No Memory | 39.55 | 46.25 | 24.98 | 11.74 | 30.63 |
| Qwen3-8B | **NPM** | 56.72 | 48.24 | 26.07 | 14.26 | 36.32 |
| Qwen3-8B | **NPM + Workflows** | 66.42 | 53.94 | 31.89 | 15.31 | 41.89 |

**关键发现**：

1. **NPM 单独使用 vs 无记忆**：MiniCPM3-4B 从 22.60 提升到 28.87（+6.27），Qwen3-8B 从 30.63 提升到 36.32（+5.69）。隐式引导有效，且完全不需要文本记忆。

2. **NPM vs 显式基线**：NPM 单独使用时，性能接近甚至略低于 Workflows（MiniCPM3-4B: 28.87 vs 32.68），但考虑到 NPM 完全不使用文本指令，这个结果已经相当强。在 Qwen3-4B 的 WebShop 上，NPM 得分 48.00，超过了显式 Workflows 的 45.73。

3. **混合方案（NPM + Workflows）最强**：在所有模型和大多数基准上，隐式 + 显式的组合性能最佳。Qwen3-8B 混合方案达到 41.89 Avg，比纯 Workflows 的对应值（约 38+）更高。这证明隐式引导和显式工作流是互补的。

4. **CAA 和 Mass-Mean 的教训**：这两种在整个数据集上应用固定激活偏移的方法，在 WebShop 上（CAA: 13.85）甚至比 No Memory（32.21）还差。这说明**静态的、全局的激活偏移会破坏模型已有的能力**，而 NPM 的动态任务特定合成正是解决这个问题的关键。

5. **模型规模 scaling**：Qwen3-8B 的 NPM 提升幅度（+5.69）与 MiniCPM3-4B（+6.27）相当，说明方法在不同规模模型上都有效。

## 4. 消融实验与结论

### 消融设计

**消融一：单粒度 vs 双粒度（Figure 3）**

![[2606.29824_intensity_top3_concentration_page1.png|600]]

- **仅轨迹内引导**：在步骤密集型环境（如 ALFWorld）中表现好，因为能修正局部动作错误
- **仅轨迹间引导**：在需要宏观规划指导的环境（如 WebShop）中更有效
- **双粒度动态选择**：减少性能方差，在不同配置下提供稳定泛化，但在某些边界情况下偶尔低于 oracle 基线

**消融二：检索池大小 K（Figure 7）**

![[2606.29824_topk_sae_projection_pairs_page1.png|600]]

行为原语激活随检索池大小的变化呈现两种模式：
- **通用行为**（基础探索 F9、冗余观察 F0）：激活幅度随池大小持续增长
- **任务特定原语**（物品放置 F6、系统性搜索 F13、防止过早完成 F7）：在中等检索规模（K=4 或 K=8）达到峰值激活，之后因跨任务干扰而下降

这证实了动态合成的必要性：将检索限制在上下文相关的子集上，在降噪和信号保留之间取得平衡。

### 关键结论

1. **双粒度对比是必要的**：单一粒度的对比信号在不同任务类型上各有优势，动态选择策略提供了最稳定的泛化性能。

2. **检索规模有最优区间**：K 不是越大越好。K=8 是论文中的默认选择，在多数场景下表现良好，但 K=4 在某些任务上已经足够。

3. **引导向量具有可解释的结构**：通过稀疏字典学习揭示的几何一致性分析显示，引导向量形成了与任务类别对齐的对角块结构，说明它们确实编码了有意义的任务逻辑。

![[2606.29824_dispersion_entropy_page1.png|600]]

![[2606.29824_pca_inter_1_alfworld_Qwen3-4B_page1.png|600]]

**PCA 可视化**（上图）显示，轨迹间引导向量按任务类别自然聚类，形成清晰的对角块结构。这验证了引导向量不仅仅是在"扰动"模型，而是在向任务相关的方向进行有意义的表征调制。

## 5. 借鉴价值

### 对该领域的贡献
1. **开辟了 agent 记忆的新维度**：在显式记忆（文本）和参数化记忆（微调）之间，提出了"隐式神经记忆"的第三条路。这条路不需要训练，但比纯文本记忆更直接地调控行为。
2. **证明了隐式 + 显式是互补的**：混合方案一致最优，说明未来的 agent 记忆系统应该同时具备显式（文本）和隐式（激活向量）两个通道。
3. **提出了从失败中学习的新方法**：轨迹内对比可以在没有成功轨迹的情况下提取有用的信号，这对复杂环境中的 agent 学习有重要价值。

### 横向对比

| 维度 | [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents\|Memory as Controlled Process]] | [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents\|MSCE]] | [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation\|Distill Skills into Weights]] | NPM（本文） |
|------|------|------|------|------|
| **记忆范式** | 显式：动态决策何时检索/遗忘 | 显式：记忆→技能协同进化 | 参数化：用 distillation 把技能写入权重 | **隐式：激活空间引导向量** |
| **是否需要训练** | 否（在线 bandit 学习） | 否 | 是（on-policy self-distillation） | **否** |
| **记忆表示** | 文本（通过自适应策略管理） | 文本（从轨迹提炼为技能） | 模型权重 | **残差流中的连续向量** |
| **利用失败经验** | 通过失败信号调整策略 | 通过证据评估机制 | 通过零方差组发现 | **通过对比失败轨迹提取引导方向** |
| **核心机制** | MDP + Contextual Bandit | 治理机制 + 协同进化 | 技能卡 + 指数倾斜蒸馏 | **对比经验 → PCA → 残差流注入** |
| **与显式记忆的关系** | 本身就是显式记忆的管理者 | 本身就是显式记忆的进化者 | 替代显式记忆（蒸馏入权重） | **与显式记忆互补（混合最优）** |

### 位置定位
NPM 在 agent 记忆研究中占据一个独特位置：**它是第一个将 representation engineering（表征工程）范式引入 agent 记忆的工作**。与 MemCon（优化显式记忆的管理策略）、MSCE（将记忆进化为技能文本）、Distill Skills into Weights（将技能蒸馏入模型参数）都不同，NPM 选择了一条全新的路径——在激活空间中直接操控行为。

### 局限性
1. **架构限制**：需要直接干预残差流，只能用于开放架构的模型（无法用于 GPT-4 等闭源 API 模型）。
2. **冷启动问题**：构建对比记忆库需要 agent 偶尔生成成功轨迹，在复杂环境中这意味着初始阶段可能没有足够的对比数据。
3. **启发式退化检测**：轨迹内对比依赖启发式规则（动作冗余、格式无效）检测退化步骤，无法识别不触发环境错误的隐式逻辑错误。总体误报率 0.61%，漏报率 6.34%。
4. **静态调制**：引导向量在整个生成过程中保持不变，缺乏在不同执行阶段切换行为原语的灵活性。论文指出探索动态干预（随任务执行阶段自适应调整）是未来方向。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as Controlled Process]]
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights]]

### 对比分析

| 维度 | MemCon | MSCE | SKALD | **NPM** |
|------|--------|------|-------|---------|
| 记忆本质 | 文本，需要自适应管理 | 文本，需要进化为技能 | 权重，通过蒸馏写入 | **激活向量，通过引导注入** |
| Training-free | 是 | 是 | 否（需蒸馏训练） | **是** |
| 干预层级 | 上下文层（prompt） | 上下文层（prompt） | 参数层（权重） | **表征层（激活）** |
| 文本-行动脱节 | 未解决 | 未解决 | 解决（技能在权重中） | **解决（直接调控激活）** |
| 可解释性 | 策略可解释 | 治理过程可追溯 | 技能卡可读 | **引导向量可分解为行为原语** |
| 闭源模型兼容 | 是 | 是 | 否 | **否** |
| 混合方案 | 无 | 无 | 无 | **有（+Workflows 最优）** |

### 位置定位
这四篇论文构成了 agent 记忆研究的三个方向：
- **MemCon 和 MSCE**：在"显式文本记忆"范式内优化——一个优化管理策略，一个优化进化机制
- **SKALD（Distill Skills into Weights）**：走"参数化记忆"路线——把技能烧进模型权重
- **NPM**：开创"隐式神经记忆"路线——在激活空间中直接存储和注入记忆

NPM 的独特价值在于它证明了：**即使不改变参数、不写文本指令，仅仅在推理时"拧"一下激活方向，就能让 agent 表现得更好。** 而且这种"拧"和文本指令是互补的——两者结合效果最好。

## 我的评价

**8.0/10** — 开辟了 agent 记忆的"第三条路"（隐式激活引导），思路新颖、实验扎实、可解释性分析亮眼，但架构限制（仅开放模型）和冷启动问题是实际落地的障碍。

## 相关论文
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as Controlled Process]]
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
- [[Distill_Skills_into_Weights_Not_Prompts_Abstract_Skills_as_Privileged_Signals_for_On-Policy_Self-Distillation|Distill Skills into Weights]]
- CAA (Panickssery et al., 2024) — Contrastive Activation Addition
- Mass-Mean (Marks and Tegmark, 2024) — 固定均值差异激活引导

## 外部资源
- [arXiv](https://arxiv.org/abs/2606.29824)
- [PDF](https://arxiv.org/pdf/2606.29824)
- 会议/期刊：arXiv preprint (cs.CL)，暂未标注投稿会议