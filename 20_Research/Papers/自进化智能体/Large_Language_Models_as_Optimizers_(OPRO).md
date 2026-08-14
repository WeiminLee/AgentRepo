---
date: "2023-09-07"
paper_id: "2309.03409"
title: "Large Language Models as Optimizers (OPRO)"
authors: "Chengrun Yang, Xuezhi Wang, Yifeng Lu, Hanxiao Liu, Quoc V. Le, Denny Zhou, Xinyun Chen"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 提示词进化
  - LLM-as-Optimizer
  - 黑盒优化
  - Prompt-Optimization
quality_score: "7.5/10"
related_papers:
  - Promptbreeder
  - EvoPrompt
  - APE
  - Chain-of-Thought
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Large Language Models as Optimizers (OPRO)

## 核心信息
- **论文ID**：arXiv:2309.03409
- **作者**：Chengrun Yang\*, Xuezhi Wang, Yifeng Lu, Hanxiao Liu, Quoc V. Le, Denny Zhou, Xinyun Chen\*（\* 同等贡献）
- **机构**：Google DeepMind
- **发布时间**：2023-09-07（v1），2024-04-15（v3）
- **会议/期刊**：预印本（cs.LG, cs.AI, cs.CL）
- **链接**：[arXiv](https://arxiv.org/abs/2309.03409) | [PDF](https://arxiv.org/pdf/2309.03409) | [HTML](https://arxiv.org/html/2309.03409v3)
- **代码**：[github.com/google-deepmind/opro](https://github.com/google-deepmind/opro)

## 摘要翻译

### 英文摘要
Optimization is ubiquitous. While derivative-based algorithms have been powerful tools for various problems, the absence of gradient imposes challenges on many real-world applications. In this work, we propose Optimization by PROmpting (OPRO), a simple and effective approach to leverage large language models (LLMs) as optimizers, where the optimization task is described in natural language. In each optimization step, the LLM generates new solutions from the prompt that contains previously generated solutions with their values, then the new solutions are evaluated and added to the prompt for the next optimization step. We first showcase OPRO on linear regression and traveling salesman problems, then move on to our main application in prompt optimization, where the goal is to find instructions that maximize the task accuracy. With a variety of LLMs, we demonstrate that the best prompts optimized by OPRO outperform human-designed prompts by up to 8% on GSM8K, and by up to 50% on Big-Bench Hard tasks.

### 中文翻译
优化无处不在。基于梯度的算法虽是解决各类问题的强力工具，但许多真实应用中梯度并不可得，这给无导数优化带来挑战。本文提出 **Optimization by PROmpting（OPRO）**——一种把大语言模型（LLM）当作优化器的简洁有效方法：优化任务以自然语言描述，在每个优化步中，LLM 根据包含"历史解及其评分"的提示生成新解，新解被评估后加入提示进入下一步。作者先在线性回归与旅行商问题（TSP）上展示 OPRO 的可行性，随后切入主应用——**提示词优化**：目标是找到使任务准确率最大化的自然语言指令。在多种 LLM 上的实验表明，OPRO 优化的最优提示词在 GSM8K 上比人工设计的提示词最多提升 8%，在 Big-Bench Hard（BBH）上最多提升 50%。

### 核心要点提炼
- **研究背景**：无导数优化难、提示词空间大且离散、人工 prompt engineering 成本高且模型/任务相关
- **研究动机**：LLM 能理解自然语言并从上下文示例中识别模式，可把"优化问题"直接用自然语言描述并交给 LLM 迭代求解
- **核心方法**：元提示（meta-prompt）携带"优化轨迹（历史解+分数）+ 任务描述 + 示例"，LLM 每步生成多个新解，评分后入轨迹，直至收敛
- **主要结果**：GSM8K 上 +8%（"Take a deep breath and work on this problem step-by-step." 达 80.2%），BBH 上 +50%
- **研究意义**：首次系统地把 LLM 作为通用黑盒优化器，并落地到 prompt 优化场景，开启"LLM as optimizer"路线

## 研究背景与动机

### 领域现状
- 传统优化算法（梯度下降、启发式、专用求解器）需要针对任务定制，且要求形式化定义目标函数与决策空间
- 提示词工程高度依赖人工试错，LLM 对 prompt 格式敏感：语义相近的 prompt 性能可相差悬殊（如 GSM8K 上 "Let's think step by step." 71.8% vs "Let's work together to solve this problem step by step." 49.4%）
- 已有自动 prompt 优化工作：APE [69]（同语义改写）、基于自然语言反馈的迭代编辑 [45]、EvoPrompt [21]（遗传算法式）

### 现有方法的局限性
- 连续 prompt 优化（soft prompt）需要梯度和可微访问，仅适配开源模型
- 离散 prompt 优化常用 LLM 一次性生成或基于反馈编辑，未充分利用完整优化轨迹
- 离散、庞大且模型相关的 prompt 空间使黑盒搜索难度大

### 研究动机
LLM 既能理解自然语言描述，又能从 in-context demonstrations 中识别模式。若把"过去解+分数"作为上下文示例喂给 LLM，让它在"看到历史好解→生成更好解"的闭环里迭代，就能把任意黑盒优化问题转化为 LLM 的提示任务，无需梯度、无需形式化更新规则。

## 研究问题

### 核心研究问题
能否仅用自然语言描述优化问题，并让 LLM 基于历史解+分数的轨迹迭代生成更优解？该方法在数学优化（线性回归、TSP）与 prompt 优化（GSM8K、BBH）上效果如何？

## 方法概述

### 核心思想
把优化器"降维"成一个 LLM 调用：每一步把"问题描述 + 历史解-分数对（按分数升序）+ 元指令"拼成 meta-prompt 喂给 optimizer LLM，让它输出若干新解；评估后加入轨迹，再进入下一步。这等价于让 LLM 在自然语言空间里做黑盒迭代优化。

### 方法框架

#### 整体架构

OPRO 的关键组件：
1. **Optimizer LLM**：负责生成新解（候选 prompt 或数学解）
2. **Scorer LLM / 评估器**：对新解打分（prompt 优化场景下是任务准确率）
3. **Meta-prompt**：优化器输入，包含三部分——优化问题描述、优化轨迹（历史解+分数，升序）、元指令
4. **迭代循环**：生成 → 评估 → 入轨迹 → 终止（无法提出更优解或达最大步数）

![[workflow.pdf|700]]

> 图2（论文 Figure 2）：OPRO 框架。meta-prompt 作为 optimizer LLM 输入，LLM 生成新解，新解评分后与分数一起加入 meta-prompt 供下一步使用。meta-prompt 包含优化轨迹中的解-分数对、任务的自然语言描述，以及（在 prompt 优化场景下）少量任务示例。

#### 各模块详细说明

**模块1：Meta-prompt 设计**
- **功能**：承载优化所需的全部上下文信息
- **输入**：历史解+分数、任务描述、示例
- **输出**：一段自然语言提示
- **三部分**：
  1. **优化问题描述**：目标函数与约束的自然语言描述（如 "generate a new instruction that achieves a higher accuracy"），可加非正式正则化（"the instruction should be concise and generally applicable"）
  2. **优化轨迹**：过去解+分数，按分数升序排列；LLM 可识别高分解的共同模式，在好解基础上构造更好的解——无需显式定义更新规则
  3. **（prompt 优化特有）任务示例**：从训练集随机采 3 个 input-output 对，展示生成指令的插入位置
- **关键设计**：轨迹按升序排列，配合 LLM 的 recency bias——末尾更靠近高分解，鼓励 LLM 沿好解方向延伸

**模块2：解生成**
- **每步多样本**：同一 meta-prompt 采样 8 次（默认），生成 8 个新解，提升稳定性、快速发现方向
- **温度调节探索/利用**：低温（0/0.5）缺乏探索易卡同一解；高温（1.5/2.0）忽略轨迹缺乏利用；**默认温度 1.0** 综合最佳
- **稳定性**：避免早期低质解拖累，多样本并行生成平滑方差

**模块3：Prompt 优化的评估设置**
- **Scorer LLM**：把生成的指令拼到任务输入前/后，贪心解码（温度 0）算训练集准确率作为分数
- **指令插入位置**：
  - `Q_begin`：指令放在问题前
  - `Q_end`：指令放在问题后
  - `A_begin`：指令放在答案开头（适用于预训练非指令微调模型）
- **训练集规模**：GSM8K 用 3.5% 训练集，BBH 用 20%，即可泛化到测试集

### 关键创新

1. **LLM 作为通用自然语言优化器**：不依赖梯度或形式化更新规则，仅靠自然语言描述与历史轨迹即可优化——首次系统化"LLM as optimizer"范式
2. **Meta-prompt 携带完整优化轨迹**：与 APE（一次性生成）和基于反馈的单点编辑不同，OPRO 让 LLM 看到解-分数对的完整轨迹并升序排列，利用 in-context learning 自动识别改进方向
3. **每步多样本 + 温度调参平衡探索/利用**：把 SGD 里 mini-batch 降方差的思想迁移到 LLM 采样上，8 个/步为最佳折中
4. **发现反直觉的高效 prompt**：如 "Take a deep breath and work on this problem step-by-step." 在 GSM8K 上 80.2%，超越经典 "Let's think step by step."（71.8%）

## 实验结果

### 数据集

| 数据集 | 规模 | 用途 | 训练集使用比例 |
|--------|------|------|----------------|
| GSM8K | 7,473 训练 / 1,319 测试 | 小学数学推理 | 3.5% |
| Big-Bench Hard (BBH) | 23 任务，每任务最多 250 例 | 多领域推理 | 20% |
| MultiArith | - | 迁移评估 | - |
| AQuA | - | 迁移评估 | - |
| Linear Regression | 50 合成点 | 连续优化案例 | - |
| TSP | n∈{10,15,20,50}，每组 5 例 | 离散优化案例 | - |

### 实验设置

#### 基线方法
- **Prompt 优化**：
  - 人工 prompt：`Let's think step by step.` [Kojima et al. 2022]（CoT 始祖）
  - 人工 prompt：`Let's work this out in a step by step way to be sure we have the right answer.` [Zhou et al. 2022]（APE）
  - `Let's solve the problem.`、空字符串
  - **EvoPrompt** [21]（遗传算法式 prompt 优化）对比
  - 单步 50 个指令一次性生成（消融）
- **TSP**：Nearest Neighbor (NN)、Farthest Insertion (FI)、Gurobi 求解器（oracle）

#### 评估指标
- 任务准确率（accuracy %）
- TSP optimality gap（与 oracle 距离差比）
- 收敛步数、探索的唯一解数

#### 实验环境
- **Optimizer LLM**：预训练 PaLM 2-L、PaLM 2-L-IT、text-bison、gpt-3.5-turbo、gpt-4
- **Scorer LLM**：预训练 PaLM 2-L、text-bison
- 默认每步 8 个新解，温度 1.0，meta-prompt 保留历史前 20 个最优解，200 步上限

### 主要结果

#### 主实验结果：GSM8K

| Scorer | Optimizer / 来源 | 指令位置 | Top 指令 | Acc |
|--------|------------------|----------|----------|-----|
| PaLM 2-L | 人工 [Kojima] | A_begin | Let's think step by step. | 71.8 |
| PaLM 2-L | 人工 [Zhou] | A_begin | Let's work this out in a step by step way... | 58.8 |
| PaLM 2-L | 人工 | A_begin | (空) | 34.0 |
| PaLM 2-L | **OPRO / PaLM 2-L-IT** | A_begin | **Take a deep breath and work on this problem step-by-step.** | **80.2** |
| PaLM 2-L | **OPRO / PaLM 2-L** | A_begin | **Break this down.** | **79.9** |
| PaLM 2-L | **OPRO / gpt-3.5-turbo** | A_begin | A little bit of arithmetic and a logical approach will help us quickly arrive at the solution... | **78.5** |
| PaLM 2-L | **OPRO / gpt-4** | A_begin | Let's combine our numerical command and clear thinking... | 74.5 |
| text-bison | 人工 [Kojima] | Q_begin | Let's think step by step. | 64.4 |
| text-bison | **OPRO / text-bison** | Q_end | Let's work through this problem step-by-step: | **68.5** |
| text-bison | **OPRO / gpt-3.5-turbo** | Q_end | Analyze the given information, break down the problem... | 66.5 |

> 提升：相对人工最佳 71.8% → OPRO 80.2%，**+8.4%**（绝对），与论文宣称的 "up to 8%" 一致

#### 主实验结果：BBH
- 在 23 个 BBH 任务上，OPRO 指令几乎全面超越 "Let's think step by step."
- PaLM 2-L scorer：19/23 任务超越 5%+；text-bison scorer：15/23 任务超越 5%+
- 相对空指令：20/23（PaLM 2-L）、15/23（text-bison）任务超越 5%+
- 最大提升达 **50%**（论文摘要）

#### BBH 代表性 Top 指令（Table 5 节选）

| 任务 | Scorer | Optimizer | 指令 | Acc |
|------|--------|-----------|------|-----|
| movie_recommendation | text-bison | PaLM 2-L-IT | What is the highest-rated movie similar to the given movies, with a similar IMDb rating and released in the same year? | 91.6 |
| ruin_names | PaLM 2-L | PaLM 2-L-IT | Which is the funniest pun on the artist or movie name? | 88.0 |
| temporal_sequences | text-bison | PaLM 2-L-IT | To determine the time period when a person went to a place, first identify... | 80.4 |

#### 迁移性（Table 6）

| Scorer | 指令来源 | 指令 | MultiArith | AQuA |
|--------|---------|------|------------|------|
| PaLM 2-L | 人工 step-by-step | Let's think step by step. | 85.7 | 44.9 |
| PaLM 2-L | **OPRO on GSM8K** | Take a deep breath and work on this problem step-by-step. | **95.3** | **54.3** |
| text-bison | 人工 step-by-step | Let's think step by step. | 92.5 | 31.9 |
| text-bison | **OPRO on GSM8K** | Let's work together to solve math word problems!... | **96.8** | 37.8 |

> GSM8K 上优化的指令迁移到 MultiArith / AQuA 仍优于基线，表明 OPRO 找到的指令具有一定跨数据集泛化性

#### 数学优化案例
- **线性回归**：LLM 可在黑盒设置下（不暴露解析式）沿下降方向迭代；gpt-4 收敛最快、探索最少；当真值远离起点时所有模型变差
- **TSP**：n=10 时所有 LLM 均能找到最优；n=50 时 gpt-4 仍与启发式相当（gap 11%），text-bison/gpt-3.5-turbo 严重退化（gap 达 220%）
- **重要局限**：OPRO 并非为超越梯度算法或专用求解器，仅证明 LLM 能"通过 prompting 优化"

### 消融实验

#### Meta-prompt 设计（text-bison scorer + PaLM 2-L optimizer）
1. **历史指令排序**：升序（默认）> 降序 > 随机。升序下 LLM 输出更受末尾高分解影响（recency bias）
2. **是否显示分数**：显示整数分数（默认）> 分桶到 20 桶 > 仅升序不显分数。分数帮助 LLM 识别质量差异
3. **示例数量**：3 个（默认）> 10 个 > 0 个。少量示例已足；过多示例会喧宾夺主、分散对轨迹的注意力

#### 每步生成数
1 / 2 / 4 / **8（默认）** / 16：8 综合最佳，平衡方差与迭代深度

#### 温度
0.0 / 0.5 / **1.0（默认）** / 1.5 / 2.0：低温卡同解、高温忽略轨迹，1.0 最佳

#### 起点依赖
- text-bison scorer：不同起点最终差异小
- 预训练 PaLM 2-L scorer：起点差异显著——从 "Let's think step by step." 起步全程领先于空指令或 "Let's solve the problem."，预训练模型对起点更敏感

#### 与单步生成对比
- 单步一次性生成 50 个指令远逊于迭代优化
- GSM8K：单步最佳仍是 "Let's solve the problem."（60.8% test）vs OPRO 第 5 步即得 "Let's do the math!"（76.3% test）

#### 过拟合分析
- 不设验证集；当设置与训练集等大的验证集时，验证曲线与训练曲线同向上趋势
- 各候选指令过拟合程度相似，故"选训练准确率最高者"仍是合理策略

#### 与 EvoPrompt 对比
- OPRO 在 GSM8K 与 BBH sports 上优于 EvoPrompt（论文 Section 5.5，图 compare_with_evoprompt_*）

![[gsm8k_text_bison_o_finetuned_palm_2_l.pdf|600]]

> 图1(a)：GSM8K 上的 prompt 优化曲线（PaLM 2-L scorer + PaLM 2-L-IT optimizer）。训练准确率随步数整体上升，伴随若干跃变；方差逐步收敛。

## 深度分析

### 研究价值评估

#### 理论贡献
- **贡献1**：首次系统地把 LLM 定位为通用黑盒优化器，用自然语言描述 + 历史轨迹取代形式化目标与更新规则
  - 创新点：把"优化"问题转化为"读历史解+分数→生成新解"的 LLM 迭代
  - 学术价值：开辟 "LLM as optimizer" 路线，后续 Auto-Evo、Promptbreeder、LLM4OPT 等沿此延伸
  - 影响范围：黑盒优化、prompt 工程、演化计算

- **贡献2**：揭示 prompt 空间的反直觉现象——语义相近的指令准确率可相差 20%+（"Let's work together to solve this problem step by step." 49.4% < "Let's think step by step." 71.8%）
  - 学术价值：为 prompt 敏感性提供新实证，强化离散 prompt 优化的必要性

#### 实际应用价值
- **应用场景1**：自动 prompt 工程。仅用 3.5%–20% 训练集即可找到超越人工的 zero-shot 指令，对 API 闭源模型友好
- **应用场景2**：小规模组合/连续优化原型的快速求解（n≤20 TSP、低维线性回归）

#### 领域影响
- **短期影响**：prompt 工程自动化成为可复制流程，CoT 类指令可被 OPRO 自动发现
- **中期影响**：催生种群式、自指式 prompt 进化（Promptbreeder、EvoPrompt）
- **长期影响**：推动 LLM 作为通用优化器的范式，与演化计算、贝叶斯优化融合
- **潜在变革**：当 LLM 上下文足够长时，"优化即提示"或成为黑盒优化的默认起点

### 方法优势详解

#### 优势1：通用性
- **描述**：仅需自然语言描述目标，无需梯度或形式化更新规则
- **技术基础**：LLM 的自然语言理解 + in-context pattern recognition
- **实验验证**：同一框架覆盖线性回归、TSP、prompt 优化三大异质任务
- **对比分析**：传统方法需为每类任务定制求解器；OPRO 改提示即可

#### 优势2：闭源 API 友好
- **描述**：仅需黑盒访问 LLM，不要求参数梯度
- **技术基础**：评估器也是 LLM 调用，不依赖可微 forward
- **实验验证**：gpt-3.5-turbo、gpt-4 作为 optimizer 在 GSM8K 上分别达 78.5%、74.5%

#### 优势3：稳定性设计
- **描述**：每步多样本 + 温度调参 + 轨迹升序，缓解 LLM 输出方差
- **实验验证**：8 个/步 + 温度 1.0 显著优于其他设置；单步 50 个一次性生成远逊于迭代

### 局限性分析

#### 局限1：规模可扩展性差
- **描述**：上下文窗口限制使大尺度问题（高维回归、大 n TSP）难以装入 prompt
- **表现**：n=50 TSP 上 text-bison/gpt-3.5-turbo gap 达 220%；高维线性回归无法表示
- **原因**：LLM 上下文长度有限；无显式记忆/状态压缩
- **影响**：仅适用于小规模优化或 prompt 这种"短解"空间
- **可能的解决方案**：分层记忆、外部状态向量、与经典启发式混合

#### 局限2：优化景观崎岖时易卡局部最优
- **描述**：LLM 难以在 bumpy landscape 上稳定提出下降方向
- **表现**：真值远离起点时线性回归收敛步数爆炸（如 w=36,b=-1 时 gpt-4 需 50 步）
- **原因**：LLM 推理依赖模式匹配，缺乏数值精确性
- **可能的解决方案**：引入显式数值工具调用、混合梯度提示

#### 局限3：成本与效率
- **描述**：每步 8 个样本 × 200 步 = 1600+ 次 LLM 调用，代价高
- **原因**：纯黑盒采样、无 warm-start 复用
- **可能的解决方案**：早停、轨迹压缩、迁移历史优化结果

#### 局限4：起点敏感（预训练模型）
- **描述**：预训练 PaLM 2-L 作为 scorer 时起点强烈影响全程表现
- **原因**：预训练模型对 prompt 前缀的统计偏好更强

### 适用性与场景分析

#### 适用场景
- **场景1**：闭源 LLM 上的 zero-shot prompt 自动优化（主应用）
  - 适用原因：仅需 API、少量训练样本即可
  - 预期效果：+5–8% 准确率，跨数据集可迁移
  - 注意事项：3–20% 训练集子样本即可，过多无益
- **场景2**：小规模组合优化原型的快速探索（n≤20 TSP、低维回归）
  - 注意事项：仅作概念验证，勿替代专用求解器

#### 不适用场景
- **场景1**：高维连续优化 / 大规模组合优化
  - 不适用原因：上下文装不下、LLM 数值推理弱
  - 替代方案：Gurobi、梯度方法、神经组合优化
- **场景2**：需要理论收敛保证的场景
  - 替代方案：贝叶斯优化、CMA-ES

## 与相关论文对比

### [[Promptbreeder]] - Self-Referential Self-Improvement

#### 基本信息
- **作者**：Samuel Bell 等（Google DeepMind）
- **发表时间**：2024
- **核心方法**：种群进化 + 自指变异算子

#### 方法对比
| 对比维度 | OPRO | Promptbreeder |
|----------|------|---------------|
| 进化结构 | 单点迭代（每轮从历史选最优） | 种群进化（维护多个个体） |
| 变异算子 | LLM 读轨迹直接生成新解 | 自指——prompt 自身修改自己的变异 prompt |
| 历史利用 | 完整解-分数轨迹升序 | 种群 + 适应度排序 |
| 多样性 | 每步 8 样本 + 温度 | 种群 + tournament 选择 |
| 可控性 | 高（meta-prompt 显式） | 中（自指涌现） |
| 泛化性 | 弱（任务/prompt 空间有限） | 中（种群多样性更强） |

#### 关系分析
- **关系类型**：对比/后续改进
- **本文定位**：单点迭代的 L1 提示词进化代表
- **Promptbreeder 优势**：种群多样性、自指突变能跳出 OPRO 的局部模式
- **OPRO 优势**：实现简单、可控性高、单任务收敛快
- **互补性**：OPRO 适合快速单任务优化；Promptbreeder 适合复杂任务与跨任务进化

### [[EvoPrompt]] - Evolutionary Prompt Optimization

#### 方法对比
| 对比维度 | OPRO | EvoPrompt |
|----------|------|-----------|
| 搜索范式 | LLM 迭代读轨迹 | 遗传算法（交叉/变异） |
| 历史利用 | 解-分数对升序 | 种群 + 适应度 |
| LLM 角色 | 优化器 | 变异/交叉算子 |

#### 关系分析
- **关系类型**：同期对比基线
- **本文改进**：OPRO 在 GSM8K 与 BBH 上均优于 EvoPrompt（Section 5.5）

### [[APE]] - Large Language Models Are Human-Level Prompt Engineers

#### 关系分析
- **关系类型**：前身 / 改进
- **APE**：一次性生成大量候选、按分数选最优，不迭代
- **OPRO 改进**：充分利用优化轨迹迭代生成，性能显著优于单步生成（消融验证）

### [[Chain-of-Thought]] - "Let's think step by step."

#### 关系分析
- **关系类型**：被优化的经典基线
- OPRO 自动发现的 "Take a deep breath..." 在 GSM8K 上超越 CoT 始祖 8.4%，证明自动优化可超越人工直觉

## 技术路线定位

### 所属技术路线
本文属于 **L1 提示词进化** 技术路线，主要关注**用 LLM 迭代优化自然语言指令**。

L1 层级核心特征：
- **优化空间有限**：仅在自然语言 prompt 空间内搜索，不修改模型参数
- **可控性高**：meta-prompt 显式定义搜索方向与约束，过程可解释、可干预
- **泛化性弱**：优化的指令通常任务/模型相关，跨域迁移有限（GSM8K→MultiArith 可迁移，但 GSM8K→BBH 一般不可迁移）

### 技术路线发展历程
```
人工 prompt 工程 → APE（一次性生成） → OPRO（单点迭代） → Promptbreeder（种群进化） → 自指进化 / 跨任务进化
       ↑                ↑                  ↑                     ↑                          ↑
   [Kojima 2022]   [Zhou 2022]        [本文 2023]          [Bell 2024]                [未来方向]
```

### 本文在技术路线中的位置
- **承上**：继承 APE 的"LLM 生成 prompt"思路 + CoT 的零样本指令基线
- **启下**：为 Promptbreeder 等种群式方法提供"单点迭代"对照基线；为 LLM4OPT 等"LLM 优化器"应用铺路
- **关键节点**：首次把 LLM 系统化为通用优化器（不止 prompt 优化），把优化问题统一映射为自然语言提示迭代

### 与 Promptbreeder 的"单点迭代 vs 种群进化"对比
| 维度 | OPRO（单点迭代） | Promptbreeder（种群进化） |
|------|------------------|--------------------------|
| 维护状态 | 单条历史轨迹（前 20 个最优解） | 多个体种群 |
| 选择压力 | 取最高分作为下一步参考 | tournament 选择 |
| 变异 | LLM 读轨迹直接生成 | 自指变异 prompt 生成 |
| 多样性机制 | 每步 8 样本 + 温度 | 种群 + 多变异算子 |
| 收敛速度 | 快（单任务） | 慢但更易跳出局部 |
| 适合场景 | 单任务快速优化 | 复杂任务、跨任务进化 |
| L1 特征 | 优化空间有限、可控性高、泛化性弱 | 多样性更强，泛化性略好但仍在 L1 |

## 未来工作建议

1. **加速从弱起点收敛**：论文观察到预训练 PaLM 2-L 从弱起点收敛慢，可设计起点无关的 meta-prompt 或 warm-start 机制
2. **轨迹压缩与分层记忆**：突破上下窗长限制，扩展到更大规模优化（高维回归、大 n TSP）
3. **与经典启发式混合**：在 LLM 提议方向上叠加数值求解器精修，兼顾通用性与精度
4. **跨任务/跨模型迁移**：系统研究 OPRO 优化指令在不同模型族、不同任务族上的迁移规律
5. **种群化扩展**：把单点迭代扩展为种群进化（Promptbreeder 方向），增强跳出局部最优能力
6. **理论分析**：在简化假设下分析 LLM 优化器的收敛性与样本复杂度

## 我的综合评价

### 价值评分
- **总体评分**：7.5/10
- **分项评分**：
  - 创新性：8/10（首次系统化 LLM as optimizer）
  - 技术质量：7/10（方法简洁清晰，但理论分析薄）
  - 实验充分性：8/10（多 LLM、多任务、多消融、迁移、过拟合分析齐全）
  - 写作质量：8/10（结构清晰、案例丰富）
  - 实用性：8/10（闭源 API 友好、落地价值高）

### 突出亮点
- "Take a deep breath and work on this problem step-by-step." 在 GSM8K 上 80.2%，超越 CoT 8%+——自动优化击败人工直觉
- 同一框架覆盖数学优化与 prompt 优化，体现"LLM as optimizer"的通用性
- 消融设计严谨：排序、分数显示、示例数、每步生成数、温度、起点、单步对比逐一验证

### 重点关注
- Meta-prompt 设计的三大要素（轨迹升序、显示分数、少量示例）是 OPRO 成功的关键，迁移到其他 LLM 优化任务时应保留
- 预训练 vs 指令微调模型对起点的敏感性差异，提示在实际应用中需根据 scorer 类型选起点
- OPRO 找到的指令在 GSM8K→MultiArith/AQuA 上可迁移，但在 BBH 跨任务上不一定，需评估迁移边界

### 可借鉴点
- 把优化轨迹作为 in-context demonstrations 升序喂给 LLM——可推广到任何"LLM 迭代改进"场景（如代码优化、策略改进）
- 每步多样本 + 温度调参平衡探索/利用，是 LLM 黑盒搜索的通用调参范式
- 用 LLM 作为评估器（scorer）算训练准确率，可适配任何有标注的离散空间优化

### 批判性思考
- **规模天花板**：上下文窗口 + LLM 数值推理弱，使 OPRO 难以胜任真实大尺度优化，"LLM as optimizer" 的适用域需谨慎界定
- **成本未充分讨论**：1600+ 次 LLM 调用 × 多模型实验，总成本可观但论文未做效率分析
- **与演化计算的关系**：OPRO 本质是 (1+8)-ES 风格的黑盒进化策略，但论文未与演化计算理论对接，错失深入定位机会
- **prompt 优化的"过拟合"被轻描淡写**：虽然验证曲线随训练上升，但 3.5% 训练子样本上的过拟合风险仍需更系统的鲁棒性分析

## 我的笔记

- OPRO 的核心可一句话概括：**把优化问题翻译成自然语言，让 LLM 看历史解+分数，迭代生成更优解**
- 在"自进化智能体"语境下，OPRO 属于 **L1 提示词进化**：优化对象是 prompt 本身，不触及模型参数；与 Promptbreeder 的"种群+自指"形成"单点迭代 vs 种群进化"的清晰对照
- 实务建议：把 OPRO 作为闭源 LLM 上 prompt 优化的**默认起点**——简单、稳定、可解释；若任务复杂或需跨任务迁移，再升级到 Promptbreeder 式种群进化
- 启发：meta-prompt 的"轨迹升序 + 分数 + 少量示例"三件套是 LLM 迭代优化的通用模式，可迁移到 agent 策略优化、代码生成迭代等场景

## 相关论文
- [[Promptbreeder]] - 种群进化 + 自指变异（L1 提示词进化，与本文形成单点 vs 种群对比）
- [[EvoPrompt]] - 遗传算法式 prompt 优化（OPRO 在主实验中超越之）
- [[APE]] - 一次性 LLM prompt 生成（OPRO 的迭代改进前身）
- [[Chain-of-Thought]] - "Let's think step by step."（OPRO 的主要被超越基线）
- [[Self-Refine]] - 基于自然语言反馈的单点编辑（对比方向）

## 外部资源
- 论文：https://arxiv.org/abs/2309.03409
- HTML 全文：https://arxiv.org/html/2309.03409v3
- 代码：https://github.com/google-deepmind/opro
- 图片索引：[[images/index|本笔记图片索引]]
