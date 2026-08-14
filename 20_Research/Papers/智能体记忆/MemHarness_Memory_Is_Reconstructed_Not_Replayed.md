---
date: "2026-08-05"
paper_id: "arXiv:2607.28272"
title: "MemHarness: Memory Is Reconstructed, Not Replayed"
authors: "Rong Wu, Daocheng Fu, Licheng Wen, Xuemeng Yang, Shu Zou, Jianbiao Mei, Yuxin Wang, Hairong Zhang, Yu Yang, Tao Hu, Cong Zhang, Botian Shi, Pinlong Cai"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 记忆重建
  - memory-reconstruction
  - GRPO
  - RL-agent
quality_score: "8.5/10"
related_papers: []
created: "2026-08-05"
updated: "2026-08-05"
status: analyzed
---

# MemHarness: Memory Is Reconstructed, Not Replayed

## 基础信息
- **论文ID**：arXiv:2607.28272
- **作者**：Rong Wu, Daocheng Fu, Licheng Wen, Xuemeng Yang, Shu Zou, Jianbiao Mei, Yuxin Wang, Hairong Zhang, Yu Yang, Tao Hu, Cong Zhang, Botian Shi, Pinlong Cai
- **机构**：--
- **发布时间**：2026-07-30
- **会议/期刊**：cs.AI (arXiv preprint)
- **链接**：[arXiv](https://arxiv.org/abs/2607.28272) | [PDF](https://arxiv.org/pdf/2607.28272)
- **代码/资源**：未见公开

## 摘要

### 英文摘要
Retrieving past experiences has become a common strategy to enhance large language model agents. However, most existing memory-augmented agents treat retrieved experiences as static records to be replayed verbatim, injecting them into the context regardless of whether they align with the agent's current situation. This "replay" paradigm ignores the gap between the abstract, general nature of stored experience and the concrete, ever-changing states encountered at decision time, frequently causing negative transfer. In contrast, humans rarely recall past experiences verbatim; instead, they reorganize and adapt retrieved memories to fit the present context. Inspired by this, we propose MemHarness, a framework that equips LLM agents to actively harness and reconstruct past experiences based on the present context. At each decision step, a unified policy model critiques and reconstructs the retrieved experience conditioned on the current state, producing context-grounded guidance before acting. This reconstructive ability emerges naturally through end-to-end training with GRPO. Experiments on ALFWorld and WebShop show that MemHarness substantially outperforms pure RL and static memory-augmented baselines, demonstrating strong robustness in out-of-distribution (OOD) scenarios. Furthermore, our analyses reveal that this reconstruction objective not only prevents negative transfer but also serves as latent guidance during training, fundamentally improving the agent's intrinsic reasoning capabilities.

### 中文翻译
检索过往经验已成为增强大语言模型智能体的常见策略。然而，现有的大多数记忆增强智能体将检索到的经历视为静态记录，逐字逐句地回放，直接注入模型上下文，完全不考虑这些经验是否与智能体当前所处的具体情境相匹配。这种"回放"范式忽略了存储经验的抽象泛化性与决策时具体多变状态之间的鸿沟，经常导致负迁移。相比之下，人类很少逐字逐句地回忆过去；相反，他们会根据当前情境重新组织和调整检索到的记忆。受此启发，本文提出了 MemHarness，一个让 LLM 智能体能够根据当前上下文主动利用和重建过去经验的框架。在每个决策步骤中，一个统一的策略模型会基于当前状态对检索到的经验进行批判审查和重建，在行动前生成上下文对齐的指导。这种重建能力通过 GRPO 端到端训练自然涌现。在 ALFWorld 和 WebShop 上的实验表明，MemHarness 大幅优于纯 RL 和静态记忆增强基线，并在分布外（OOD）场景中表现出强大的鲁棒性。进一步的分析表明，这一重建目标不仅防止了负迁移，还在训练过程中充当了隐式引导，从根本上提升了智能体的内在推理能力。

## 1. 解决什么问题？

### 背景
让大语言模型做智能体（比如控制机器人完成家务、在网页上购物），很自然地会想到让它们"记住"过去的经验。比如智能体成功完成过"把书放到书架上"这个任务，下次遇到类似任务时，就可以参考之前的经验。现有的做法是：把过去成功的经验存成一个"记忆库"，遇到新任务时检索出最相关的几条，直接塞进提示词里让模型参考。

### 问题是什么
这种做法有一个根本问题：**检索到的经验是死的，但环境状态是活的。** 一条经验是在特定的环境条件下生成的（比如厨房的布局、桌上放的是杯子还是盘子），但智能体再次遇到类似任务时，环境状态可能已经完全不同了。直接把旧经验照搬过来，不仅没有帮助，反而会误导智能体做出错误决策——这就是"负迁移"（negative transfer）。

举个例子：智能体上次成功煮好了咖啡，记录了"从冰箱拿牛奶→倒进咖啡机→按下按钮"。但这次冰箱里没有牛奶，只有豆奶。如果逐字照搬经验，智能体可能会去冰箱拿不存在的牛奶，卡在原地。人类会怎么做？我们会意识到"这次没有牛奶，但可以用豆奶代替"——这就是**重建记忆**，而不是**回放记忆**。

论文的核心洞察是：**记忆不是用来回放的，而是用来重建的。**

## 2. 用了什么方法？

### 核心思想
MemHarness 在"检索记忆"和"执行动作"之间插入了一个**记忆重建步骤**：智能体拿到检索到的经验后，先对比一下"当时的环境状态"和"现在的环境状态"，然后根据当前情境改写经验，再基于改写后的指导做出行动决策。这个重建能力不需要人工标注，通过 GRPO 强化学习端到端训练自然涌现。

### 方法架构

![[2607.28272_fig1_paradigm.png|800]]

> 图1：三种记忆利用范式的对比。上：传统方法直接回放检索到的经验，存在状态不匹配的风险。中：人类会根据当前情境重建过往记忆。下：MemHarness 将检索到的经验重建为与当前状态对齐的指导。

![[2607.28272_fig2_framework.png|800]]

> 图2：MemHarness 框架总览。执行流程分为三个阶段：(1) 记忆检索——策略模型生成查询，检索相关的过往经验；(2) 上下文记忆重建——策略模型对比记忆的源状态与当前状态，重建适配的指导（若记忆无用则回退到自我推理）；(3) 动作生成——基于重建后的指导生成可执行动作。

**整体流程**：

1. **记忆检索（Memory Retrieval）**：策略模型根据当前观测生成查询，从经验记忆库中检索 top-k 相关经验，每个经验包含 `（经验内容，源状态）` 元组
2. **上下文记忆重建（Contextual Memory Reconstruction）**：将任务描述、当前历史窗口、检索到的经验元组拼接，输入策略模型。模型逐一对比每个经验的源状态与当前状态，识别状态变化，然后：
   - 如果经验仍然适用，保留并调整
   - 如果部分不适用，改写相关内容
   - 如果完全不适用，输出 `<EMPTY>`，回退到自我推理
3. **动作生成（Action Generation）**：基于重建后的指导（或自我推理结果），生成具体可执行动作

### 关键创新
1. **从"回放"到"重建"的范式转变** — 提出"检索→批判→重建→行动"五阶段决策框架，从根本上改变了记忆增强智能体的工作方式，将记忆从静态提示片段转变为上下文敏感的活指导
2. **统一策略模型端到端优化** — 重建和动作生成共享同一个策略模型参数，通过 GRPO 联合优化，无需人工标注重建标签。重建能力作为隐式推理过程在任务奖励驱动下自然涌现
3. **状态对比驱动的记忆过滤** — 策略模型通过对比经验的源状态与当前状态，自动学习判断哪些经验该保留、哪些该修改、哪些该丢弃。消融实验证明这种状态对比是重建机制的核心

### 数学公式

**问题建模**：将交互式决策建模为部分可观测马尔可夫决策过程（POMDP），策略 $\pi_\theta$ 基于历史窗口 $h_t$ 选择动作，目标是最大化期望累积回报：

$$\mathbb{E}_{\pi_\theta}\left[\sum_{t=1}^{T} R(s_t, a_t)\right]$$

**重建上下文**：拼接任务描述 $\mathcal{T}$、当前历史 $h_t$、检索到的经验元组 $(e_{t,i}, o_{t,i}^{src})$：

$$x_{\text{recon}} = \mathcal{T} \oplus h_t \oplus \bigcup_{i=1}^{k} (e_{t,i}, o_{t,i}^{src})$$

策略生成重建指导 $g_t \sim \pi_\theta(\cdot \mid x_{\text{recon}})$。若重建输出为 `<EMPTY>`，则回退到自我推理 $p_{\text{self}}$。

**GRPO 策略更新**：对每个任务采样 $G$ 条轨迹，计算组归一化优势：

$$A_i = \frac{R(\tau_i) - \text{mean}(\{R(\tau_k)\}_{k=1}^G)}{\text{std}(\{R(\tau_k)\}_{k=1}^G)}$$

优化目标（带裁剪和 KL 正则化）：

$$\mathcal{J}(\theta) = \mathbb{E}\left[\frac{1}{\sum_i |\tau_i|} \sum_{i=1}^{G} \sum_{j=1}^{|\tau_i|} \left( \mathcal{L}^{\text{CLIP}}_{i,j}(\theta) - \beta \mathbb{D}_{\text{KL}}[\pi_\theta \| \pi_{\text{ref}}] \right)\right]$$

## 3. 实验怎么设计的？

### 数据集
- **ALFWorld**：嵌入式家务任务环境，智能体需要在模拟房间中完成"拿起鸡蛋放到冰箱"等指令。包含 Pick、Look、Clean、Heat、Cool、Pick2 六个子任务
- **WebShop**：目标导向的在线购物环境，智能体需要根据用户需求浏览商品网页并下单购买

### 基线方法
论文对比了大量基线，分为三类：

1. **闭源 LLM**：GPT-4o、Gemini-2.5-Pro（零样本直接推理）
2. **提示/记忆增强方法**：ReAct、Reflexion、Mem0、ExpeL、MemP、SimpleMem
3. **RL 训练方法**：RLOO、GRPO、MemRL、EvolveR、Mem0+GRPO、SimpleMem+GRPO

### 评估指标
- **任务成功率（Success Rate, SR）**：主要指标，任务完成的百分比
- **平均任务得分（Average Score）**：WebShop 上额外使用，衡量购物质量

### 主要结果

| 方法 | ALFWorld SR (%) | WebShop SR (%) |
|------|:-:|:-:|
| Gemini-2.5-Pro | 62.1 | 35.9 |
| GPT-4o | 48.3 | 27.2 |
| ReAct | 14.5 | 7.8 |
| Reflexion | 16.4 | 16.7 |
| ExpeL | 21.0 | 18.3 |
| Mem0 | 8.6 | 5.0 |
| MemP | 10.7 | 15.0 |
| GRPO (纯RL) | 76.4 | 66.1 |
| Mem0+GRPO | 13.6 | 69.4 |
| SimpleMem+GRPO | 42.4 | 65.0 |
| **MemHarness (Ours)** | **85.2** | **75.6** |

**关键发现**：
- MemHarness 在 7B 参数规模下，大幅超越 GPT-4o 和 Gemini-2.5-Pro 等闭源大模型
- 纯 RL（GRPO）已经很强，但**加上外部记忆反而会降低性能**（Mem0+GRPO 从 76.4% 暴跌到 13.6%）——这印证了"逐字回放记忆导致负迁移"的核心论点
- MemHarness 通过记忆重建有效解决了这一矛盾，比纯 GRPO 在 ALFWorld 上高出 8.8 个百分点，在 WebShop 上高出 9.5 个百分点

## 4. 消融实验与结论

### 消融设计
论文通过多组消融实验验证各组件贡献：

1. **RL 必要性**：Cold Start 模型（仅格式对齐，无 RL）在 ALFWorld 上仅 7.6%
2. **原始记忆的噪声影响**：在 RL 训练基础上直接注入未经处理的原始记忆（"RL + Raw Memory"），性能从 76.4% 下降到 70.1%
3. **重建模块的必要性**：推理时去掉重建模块（"w/o reconstruction"），记忆直接回放，性能从 85.2% 下降到 79.6%
4. **推理时去掉所有记忆**（"w/o memory"）：仍然达到 83.0%，高于纯 RL 的 76.4%——说明训练过程中的重建目标**从根本上提升了模型的内在推理能力**
5. **外部 LLM 重建 vs 策略内建重建**：用 Qwen2.5-7B-Instruct 做零样本重建（不经过 RL 训练），性能从 85.2% 下降到 77.7%——说明零样本文本改写不够，**端到端 RL 训练是必要的**

### 关键结论

**重建机制如何工作？** 论文做了深入分析：

- **宏观层面——过滤**：当提供错误的源状态（随机替换为其他记忆的源状态），重建拒绝率显著上升（ALFWorld 上从 8.7% 到 13.3%），证明策略模型确实在对比源状态和当前状态
- **微观层面——反事实适应**：构建 1000 个反事实探测样本，对当前状态做最小编辑使记忆不再适用。结果显示模型会相应地增加调整和拒绝比例，说明重建对细粒度的状态变化敏感
- **训练动态**：训练过程中，ALFWorld 上的记忆检索逐渐收敛到稀疏策略（每 trajectory 仅 2-3 次检索），而 WebShop 上保持频繁检索——说明模型学会了根据任务特性调整记忆使用策略

## 5. 借鉴价值

### 对该领域的贡献
1. **提出了"记忆重建"范式**，替换了主流的"记忆回放"范式，为记忆增强智能体提供了新的设计思路
2. **经验证实的反直觉发现**：纯 RL 加上外部记忆反而会降低性能（负迁移），而"重建"机制能有效解决这一矛盾，这在智能体记忆领域有重要启示
3. **训练时重建、推理时可弃用**：即使推理时去掉记忆模块，模型性能仍然优于纯 RL 基线，说明重建目标在训练过程中起到了隐式课程学习的效果

### 横向对比
与 [[GovMem_When_Not_to_Write_Memory|GovMem]] 相比：
- GovMem 关注"写什么进记忆"（通过治理机制控制记忆写入质量）
- MemHarness 关注"怎么写出来"（重建检索到的记忆以适应当前状态）
- 两者互补：GovMem 可以控制写入质量，MemHarness 可以在读取时进行适配

与 [[ConsistencyGate_Preventing_Memory_Contamination_in_LLM_Agents_via_Self-Consistency_Admission_Control|ConsistencyGate]] 相比：
- ConsistencyGate 通过自一致性检查控制记忆使用
- MemHarness 更进一步，不仅决定是否使用，还主动改写不适用的内容

### 局限性
1. **论文未公开代码**，可复现性存疑
2. 仅在 ALFWorld 和 WebShop 两个仿真环境上验证，真实开放场景的表现未知
3. 记忆重建的推理成本高于简单回放，每次决策需要额外调用策略模型
4. 重建机制的"可解释性"仍有限——策略模型内部如何决定保留/修改/丢弃哪些内容，尚未完全透明
5. 基于 7B 模型，更大规模模型上是否保持优势待验证

## 我的评价

**8.5/10** — 这是一篇对智能体记忆领域有重要范式贡献的工作。"记忆不是回放而是重建"这个观点本身并不新颖（认知心理学早有类似发现），但 MemHarness 的贡献在于：**用 GRPO 端到端训练让重建能力自然涌现，不需要人工标注重建标签**，并且在实验上证明了"逐字回放记忆有害"这一反直觉现象。写作清晰、实验设计严谨、消融深入。如果能公开代码并扩展到更开放的环境，会成为智能体记忆领域的重要里程碑。

## 相关论文
- [[GovMem_When_Not_to_Write_Memory|GovMem]] — 控制"写什么进记忆"，与 MemHarness 的"怎么读出来"互补
- [[ConsistencyGate_Preventing_Memory_Contamination_in_LLM_Agents_via_Self-Consistency_Admission_Control|ConsistencyGate]] — 通过自一致性控制记忆使用，MemHarness 更进一步主动改写
- [[EvoArena_动态环境中追踪记忆进化的鲁棒智能体基准|EvoArena]] — 记忆进化的评测基准，可用于评估 MemHarness 的长期适应能力
- [[MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution|MetaSkill-Evolve]] — 技能进化的两时间尺度框架，与记忆重建的"宏观过滤+微观适应"有异曲同工之处

## 外部资源
- [arXiv Paper](https://arxiv.org/abs/2607.28272)
- [PDF](https://arxiv.org/pdf/2607.28272)