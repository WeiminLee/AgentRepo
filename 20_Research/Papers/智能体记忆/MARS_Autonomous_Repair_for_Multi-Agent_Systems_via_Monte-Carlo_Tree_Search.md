---
date: "2026-08-03"
paper_id: "2607.29055"
title: "MARS: Autonomous Repair for Multi-Agent Systems via Monte-Carlo Tree Search"
authors: "Hanxiao Lu, Tianyi Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 自进化智能体
  - MCTS
  - 多智能体系统
  - 自动修复
quality_score: "8.0/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# MARS: Autonomous Repair for Multi-Agent Systems via Monte-Carlo Tree Search

## 基础信息
- **论文ID**：2607.29055
- **作者**：Hanxiao Lu, Tianyi Zhang
- **机构**：Purdue University
- **发布时间**：2026-07-31
- **会议/期刊**：AAAI 2027 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29055) | [PDF](https://arxiv.org/pdf/2607.29055)

## 摘要

### 英文摘要
Multi-agent systems (MAS) are increasingly deployed to solve complex tasks. In case of incorrect or unsatisfactory outputs, users have to manually locate agent mistakes by inspecting agent trajectories (i.e., failure attribution) and provide feedback to refine the outputs (i.e., repair). Despite some recent work in MAS failure attribution, automated mechanisms to recover from such mistakes remain largely unexplored. We propose MARS, a Multi-Agent Repair Search framework that performs Monte Carlo Tree Search (MCTS) over the space of possible repair interventions. MARS introduces diagnosis-guided expansion with partial rollouts to efficiently explore alternative repair trajectories, and a taxonomy-augmented evaluation mechanism that provides dynamic reward signals for MCTS even before complete trajectories are available. We also introduce StateMAS, a benchmark with 1,310 replayable MAS failure trajectories spanning four agent architectures and four LLM backbones. Experiments show that MARS consistently outperforms DoVer, Reflexion, and ReAct baselines, achieving 8.5%–10.3% absolute improvement on GAIA and 6.1%–12.2% on AssistantBench, while using only 5.6% more tokens than the most economical baseline.

### 中文翻译
多智能体系统（MAS）越来越多地被部署用于解决复杂任务。当输出不正确或不令人满意时，用户需要手动检查智能体轨迹进行故障归因并提供反馈来修复输出。尽管最近有一些关于 MAS 故障归因的工作，但自动化修复机制仍基本未被探索。我们提出 MARS，一个在可能的修复干预空间上执行蒙特卡洛树搜索（MCTS）的多智能体修复搜索框架。MARS 引入了诊断引导的扩展和部分 rollout，以高效探索替代修复轨迹，并引入了一个基于分类学的评估机制，为 MCTS 提供动态奖励信号——即使在完整轨迹可用之前。我们还构建了 StateMAS 基准，包含 1,310 个可回放的 MAS 故障轨迹，涵盖四种智能体架构和四种 LLM 骨干网络。实验表明 MARS 一致优于 DoVer、Reflexion 和 ReAct 基线，在 GAIA 上取得 8.5%-10.3% 绝对提升，在 AssistantBench 上取得 6.1%-12.2% 提升，同时仅比最经济的基线多消耗 5.6% 的 token。

## 1. 解决什么问题？

### 背景
多智能体系统（MAS）由多个专门的 LLM agent 协作完成复杂任务。当 MAS 输出错误时，错误往往不是均匀分布的：可能是某个 agent 的推理错误、工具调用错误或信息传递错误。更麻烦的是，一个早期错误会沿着 agent 链条向下传播，最终导致整个系统失败。现有的工作主要关注故障归因（failure attribution），但找到错误之后如何**自动修复**仍是一片空白。

### 问题是什么
让 MAS 在失败后自动修复错误，而不需要人工介入。难点在于：(1) 搜索空间巨大——每个 agent 每一步都可能出错，修复方案组合爆炸；(2) 完整 rollout 代价极高——MAS 的完整执行需要多个 LLM 调用；(3) 没有现成的评估信号——修复进行到一半时，无法用"最终对不对"来评判。

## 2. 用了什么方法？

### 核心思想
MARS 把 MAS 修复建模为**在修复方案空间上的 MCTS 搜索**。搜索树节点代表 MAS 的一个系统状态，边代表三种修复操作（回滚、引导修复、继续执行）。通过**部分 rollout**（每次只执行 L 步）控制成本，通过**失败分类学增强的评估机制**在部分轨迹上给出有意义的奖励信号。

![[mars_page1.png|800]]

> **图1：MARS 整体框架**。MARS 将 MCTS 的四个阶段适配到 MAS 修复：(1) 选择阶段用 UCT 选择节点；(2) 扩展阶段通过诊断引导生成三种动作的子节点；(3) 评估阶段用分类学增强的 LLM-as-a-Judge 评估部分轨迹；(4) 回传阶段将分数沿路径回传。

**三种动作**：**Rollback**（回退到故障步，保留有效前缀）、**Guided Repair**（注入修复指导后继续 L 步）、**Continuation**（不加指导直接继续 L 步）。

### 关键创新
1. **部分 rollout** — 每次只执行 L=4 步而非完整轨迹，比 DoVer 节省 59.1% 的 token 消耗
2. **分类学增强的评估机制** — 基于失败分类学的 LLM 评估器，在轨迹不完整时也能给出有意义的奖励信号
3. **StateMAS 基准** — 1,310 个可回放的 MAS 失败轨迹，覆盖 4 种架构 × 4 种 LLM

## 3. 实验怎么设计的？

### 数据集与基线
- **GAIA + AssistantBench**：通用 AI 助手基准
- **StateMAS**：自制基准，1,310 个失败轨迹
- **基线**：DoVer（SOTA）、Reflexion、ReAct

### 主要结果
| 模型 | DoVer | Reflexion | ReAct | **MARS** |
|------|-------|-----------|-------|----------|
| Qwen3.5-9B | 37.0% | 31.2% | 36.4% | **44.8%** |
| GPT-5.4-mini | 47.0% | 42.4% | 45.5% | **57.6%** |

MARS 在所有架构、所有 LLM 骨干上一致最优，token 消耗仅比最经济基线多 5.6%。

## 4. 消融实验与结论
- 去掉分类学评估或 Rollback 动作 → 修复率显著下降
- 部分 rollout 步数 L=4 最优
- 方法在 4 种不同 MAS 架构上均有效

## 5. 借鉴价值

### 对该领域的贡献
1. 首次将 MCTS 应用于 MAS 自动修复，比顺序搜索更高效
2. 部分 rollout 的设计大幅降低计算成本，对实际部署有价值
3. StateMAS 基准填补了该领域缺乏可回放基准的空白

### 局限性
1. 依赖 LLM-as-a-Judge 评估器，存在误判可能
2. 搜索预算仍较高（75 次迭代）
3. 仅评估了任务完成类错误

## 我的评价

**8.0/10** — 将 MCTS 应用于 MAS 自动修复是一个有趣且实用的方向。部分 rollout 和分类学评估的设计考虑了实际部署中的计算成本。StateMAS 基准对领域有重要贡献。

## 相关论文
- [[TransMem_Transforming_Hidden_States_into_Memory_for_Large_Language_Models|TransMem]] — 智能体记忆的另一种形式：利用隐藏状态中的历史信息
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 同样关注 agent 自进化，但通过 bandit 路由控制搜索方向

## 外部资源
- [arXiv: 2607.29055](https://arxiv.org/abs/2607.29055)