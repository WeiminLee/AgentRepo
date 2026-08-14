---
date: "2026-08-07"
paper_id: "arXiv:2607.14777"
title: "Seed: Self-Evolving On-Policy Distillation for Agentic Reinforcement Learning"
authors: "Jinyang Wu, Shuo Yang, Zhengxi Lu, Fan Zhang, Yuhao Shen, Lang Feng, Haoran Luo, Zheng Lian, Shuai Zhang, Zhengqi Wen, Jianhua Tao"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-distillation
  - on-policy-distillation
  - reinforcement-learning
  - self-evolving
  - hindsight-skill
  - 技能蒸馏
  - 技能自进化
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Seed: Self-Evolving On-Policy Distillation for Agentic Reinforcement Learning

## 基础信息
- **论文ID**：arXiv:2607.14777
- **作者**：Jinyang Wu, Shuo Yang, Zhengxi Lu, Fan Zhang, Yuhao Shen, Lang Feng, Haoran Luo, Zheng Lian, Shuai Zhang, Zhengqi Wen, Jianhua Tao
- **机构**：清华大学、浙江大学、香港中文大学、南洋理工、同济大学
- **发布时间**：2026-07-14
- **会议/期刊**：arXiv (cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2607.14777) | [GitHub](https://github.com/jinyangwu/SEED)

## 摘要

### 英文摘要
Large language models are increasingly trained as interactive agents for long-horizon tasks involving multi-turn interaction, tool use, and environment feedback. Outcome-based reinforcement learning (RL) provides a practical optimization paradigm, but its sparse trajectory-level rewards offer limited guidance on intermediate decisions, leaving a supervision gap between episode-level outcomes and token-level policy learning. We propose Seed (SElf-Evolving On-Policy Distillation), a self-evolving framework that converts completed on-policy trajectories into training-time hindsight skills and distills their behavioral effect back into the policy model. Seed first fine-tunes the policy to analyze completed trajectories and generate natural-language skills that capture reusable workflows, decisive observations, or failure-avoidance rules. During RL, the current policy both collects trajectories and serves as the analyzer that extracts hindsight skills from them. Policy updates therefore improve subsequent decision making and skill analysis together, allowing hindsight supervision to evolve with the policy. Seed then re-scores the sampled actions under ordinary and skill-augmented contexts, converting the skill-induced probability shift into a dense token-level on-policy distillation signal. This signal is jointly optimized with outcome-based RL, keeping the auxiliary supervision aligned with the current trajectory distribution. Extensive experiments on text-based and vision-based agentic tasks show that Seed consistently improves performance and sample efficiency, exhibiting robust generalization to unseen scenarios. Our code is available at [jinyangwu/Seed](https://github.com/jinyangwu/SEED).

### 中文翻译
大语言模型越来越多地被训练成执行长程任务（多轮交互、工具使用、环境反馈）的交互式 agent。**基于结果的 RL** 提供了实用优化范式，但其稀疏的**轨迹级奖励**对中间决策指导有限，在"episode 级结果"与"token 级策略学习"之间留下监督鸿沟。作者提出 **Seed**（Self-Evolving On-Policy Distillation，自进化在线策略蒸馏），一个**自进化框架**：把完成的在线策略轨迹转成**训练时 hindsight 技能**，并把其行为效应蒸馏回策略模型。Seed 先微调策略去分析完成轨迹、生成捕获可复用工作流/关键观察/避错规则的自然语言技能。RL 期间，当前策略既收集轨迹、也充当从轨迹提取 hindsight 技能的**分析器**。策略更新同时改进后续决策与技能分析，让 hindsight 监督**随策略一起进化**。Seed 再在普通与技能增强两个上下文里对采样动作重新打分，把技能引起的概率位移转成**密集 token 级在线策略蒸馏信号**，与基于结果的 RL 联合优化。在文本与视觉 agentic 任务上的大量实验显示 Seed 一致提升性能与采样效率，对未见场景鲁棒泛化。

## 1. 解决什么问题？

### 背景
LLM agent 正从单轮响应走向多轮 agentic 交互：反复推理、行动、用工具、纳入环境反馈。这种场景要求 agent 做**顺序决策**，其后果往往在多次交互后才显现。RL 因此成为 LLM agent 重要的后训练范式，因为它直接针对环境/模拟器/验证器的任务级反馈优化策略。

### 问题是什么
**基于结果的 agentic RL 只提供粗糙监督**。在长程环境里，奖励往往稀疏、延迟、在轨迹级给出：它只告诉 episode 是否成功，却不指明哪些中间观察/动作/工具调用该被强化或纠正。这留下监督鸿沟：**episode 级结果 vs token 级策略学习**。失败轨迹可能含大量正确部分、只因少数局部错误失败；成功轨迹可能含标量奖励从未识别的可复用策略。结果，纯结果优化对长交互史上细粒度、决策级信用分配指导有限。

关键观察：**完成的轨迹揭示了在线决策时不可得的 hindsight**。episode 终止后，完整交互史揭示哪些子目标达成、哪里偏离了有效策略、哪些观察决定性、哪些行为模式可迁移到未来尝试。但很多现有方法把 hindsight 当**静态经验、推理时上下文或检索记忆**，不随策略改进而适应。目标因而是：**把策略生成的 hindsight 转成参数化监督，让策略内化可复用行为指导，无需外部记忆或部署时额外 prompt**。

## 2. 用了什么方法？

### 核心思想
Seed 把"从完成轨迹提取 hindsight 技能"变成**自进化闭环**：当前策略既当 actor 收集轨迹、又当 analyzer 从轨迹提取自然语言技能，再把"技能增强上下文 vs 普通上下文对同一动作的概率位移"蒸馏回来，让策略**内化技能行为效应而不在推理时暴露技能**。一句话：**技能不是查询的，是"用完就内化进参数"的——训练时靠技能，推理时不靠。**

### 方法架构
论文框架图（Figure 2）：

![[2607.14777_x3.png|800]]

> 图2：Seed 总览。Stage 1（Hindsight Skill SFT）让策略具备从完成轨迹提取 hindsight 技能的能力。Stage 2（Self-Evolving On-Policy Distillation）在自进化 agentic 循环里联合优化基于结果的 RL 与技能条件 OPD。

工作流：

```mermaid
graph LR
    A[离线轨迹池 B] -->|外部分析器 GLM-5.2| B[hindsight 技能标注]
    B -->|SFT| C[策略 θ_sft<br/>actor + analyzer 双角色]
    C -->|Stage2 轨迹收集| D[on-policy 轨迹 G_q]
    D -->|同一快照当 analyzer| E[hindsight 技能 s]
    E -->|重打分 普通 vs 技能增强上下文| F[概率位移 Δ→置信门 g]
    F -->|OPD 损失 门控蒸馏| G[策略 θ]
    C -->|RL 损失 GRPO| G
    G -->|下一迭代快照| D
```

### 关键创新
1. **hindsight skill SFT（核心洞见）** — 先用 base 策略收集离线轨迹池（M=180 任务 × K0=8 rollout），用外部分析器（GLM-5.2）对每条完成轨迹生成技能标注 s_τ（成功轨迹捕可复用策略，失败轨迹编纠正/避错指导），格式验证后 SFT 微调策略去"从轨迹预测技能"。同一自回归模型后续同时初始化 RL actor 与同步轨迹分析器。
2. **策略同步的自进化闭环（核心洞见）** — 每轮更新冻结 π_θ_old 当快照：既收集轨迹、又参数化提取其 hindsight 技能的 analyzer。刷新 θ_old 同时改变 actor 遇到的轨迹分布与分析技能所用模型能力——**决策与 hindsight 监督共同进化**，避免固定教师/静态技能数据集/一次性蒸馏导致的过时失配。
3. **门控 token 级 OPD 信号（核心洞见）** — 保持采样动作固定，在普通上下文 h 与技能增强上下文 H(h,s) 下用当前策略重打分同一动作 token，得 `Δ = sg[ℓ^skill − ℓ^θ]`，映射到逻辑门 `g = σ(β_opd·Δ)`（正位移→技能支持该 token→门更大）。OPD 损失 `L_opd = E[m·g·(sg[ℓ^skill]−ℓ^θ)]`，梯度等价于门加权负对数似然——只强化"教师认可"的 token，负位移 token 被抑制。
4. **训练时特权、推理免猜想** — 技能只作训练时监督，推理时 `a_t ~ π_θ(·|h_t)`，无 analyzer、无技能库、无检索模块、无增强决策 prompt。让"内化"成为"免检索"的路径。

## 3. 实验怎么设计的？

### 数据集
三个长程 agentic 基准：
- **ALFWorld**：文本具身交互，6 任务族（Pick/Look/Clean/Heat/Cool/Pick2）。
- **WebShop**：Web 导航购物，128 测试任务，任务完成分 + 成功率。
- **Search-based QA**：Search-R1 协议，7 子集（NQ/TriviaQA/PopQA/HotpotQA/2Wiki/MuSiQue/Bamboogle）。
- 骨干：Qwen2.5-3B/7B-Instruct、Qwen3-1.7B-Instruct。SFT 用 1440 条完成轨迹。

### 基线方法
- **Vanilla**（指令微调骨干）、**Skill-Prompt**（仅评估时给技能）。
- **GRPO**（组归一化结果奖励）、**Skill-GRPO**（RL 时条件技能）。
- 蒸馏系：**OPSD、GRPO+OPSD、Skill-SD、RLSD、SDAR**（* 号表评估带技能）。

### 评估指标
- ALFWorld 各任务族成功率 + 宏平均；Search QA 各子集准确率 + 宏平均；WebShop 任务完成分 + 成功率。

### 主要结果
**主结果（Table 1，关键行）**：
| 骨干 | 方法 | ALFWorld Avg | SearchQA Avg | WebShop Score/Succ |
|------|------|------|------|------|
| Qwen2.5-3B | GRPO | 75.0 | 36.4 | 79.8/63.3 |
| | SDAR | 84.4 | 43.4 | 85.0/68.0 |
| | **Seed** | **91.8** | **45.7** | **88.5/78.9** |
| Qwen2.5-7B | GRPO | 81.2 | 42.0 | 80.9/72.6 |
| | SDAR | 85.9 | 49.0 | 89.4/82.8 |
| | **Seed** | **96.1** | 48.6 | 89.7/78.1 |
| Qwen3-1.7B | GRPO | 46.1 | 40.8 | 67.3/38.3 |
| | SDAR | 53.9 | 41.9 | 76.8/58.6 |
| | **Seed** | **92.0** | 42.2 | **87.1/77.3** |

- **vs GRPO**：ALFWorld 宏平均 +14.9~+45.9 点、Search QA +1.4~+9.3、WebShop 分 +8.7~+19.8、成功率 +5.5~+39.0。
- **vs Skill-GRPO**：ALFWorld +26.6~+70.9、Search QA +1.8~+11.6、WebShop 分 +9.3~+13.7、成功率 +6.2~+31.2——密集 token 级 hindsight 监督比纯结果优化信用分配更有效。
- **内化 > 插入 prompt**：Skill-Prompt（评估时给技能）在全部聚合指标落后 Seed；Seed 在 11/12 聚合对比超 Skill-GRPO*（评估时带技能）——技能**蒸馏进策略**比**作为推理上下文**更有效。
- 训练曲线（Figure 3）：Seed 相对 GRPO 更快收敛、更稳。

## 4. 消融实验与结论

### 消融设计
- 与 GRPO（纯结果）、Skill-GRPO（RL 条件技能但单一终态优势广播到所有 token）、各种蒸馏法（OPSD/Skill-SD/RLSD/SDAR）对比，拆出"结果优化 / 技能上下文 / 密集教师监督"三效应。
- 跨三种骨干 + 三领域验证鲁棒性。

### 关键结论
1. **密集监督是核心增益**：Seed 大幅超 GRPO（纯结果）与 Skill-GRPO（技能条件但广播单一优势），说明 token 级 hindsight 监督提供了比结果级更细的信用分配。
2. **内化 > 推理时技能**：Skill-Prompt（评估时给技能）反而常低于基线，Seed 无技能上下文仍超 Skill-GRPO*（带技能）——证明把技能蒸馏进参数比插入 prompt 更有效、更稳。
3. **自进化避免过时失配**：当前策略同时当 actor 与 analyzer，hindsight 监督随策略演进，避免固定教师/静态技能在策略改进后失配。
4. **小模型也能自进化**：Qwen3-1.7B 上 Seed 达 92.0（vs GRPO 46.1），自进化蒸馏对小模型提升尤其大。

## 5. 借鉴价值

### 对该领域的贡献
把"技能"从"外部生成 + 推理时检索/上下文"推进到"**策略自身在线提取 + 门控 token 级内化进参数（推理免技能）**"。对用户研究的 skill 生命周期，这是**技能获取/内化侧在 RL 训练场景**的强代表——直接演示了"hindsight 技能 → 参数内化"的闭环，且与 Siri 的"技能进参数"互为印证（两个独立团队达同一结论：技能最终归宿是模型参数而非外部库）。

### 横向对比
- 相比 **Skill-SD / SDAR / OPSD**（技能/反馈条件蒸馏）：Seed 的教师不是静态外部生成，而是**当前策略自身**同时当 actor 与 analyzer，监督随策略自进化。
- 相比 **Voyager**（成功记忆为技能库 + 推理时检索）：Seed 把技能蒸馏进参数，推理时无技能库/检索。
- 相比 **Siri**（GiGPO 预热 + 配对验证 + 优势加权内化）：Seed 用 GRPO + 门控 OPD 蒸馏，且强调"策略同步自进化"（actor 与分析器共享参数随策略刷新），Siri 的技能来源是成功无技能轨迹自挖掘、Seed 的成功失败轨迹都分析。

### 局限性
- SFT 阶段仍依赖外部分析器（GLM-5.2）生成初始技能标注，非完全自给。
- 技能格式验证/门控阈值依赖超参（β_opd、λ_opd）。
- 主要在文本/搜索 agent 评估，视觉 agent 提及但覆盖有限。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化（同簇）
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — RL 技能蒸馏
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans (SPARK)]] — 轨迹验证/蒸馏
- [[Skill-SD]] — 技能蒸馏（Seed 基线）

### 对比分析
| 对比维度 | 本文 (Seed) | Siri | Search2Skill | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 在线轨迹→hindsight 技能→参数内化 | 技能自挖掘+内化免检索 | 越界知识→技能 | **Seed 强调"自进化"监督随策略演进** |
| 方法范式 | GRPO + 门控 OPD 蒸馏 | 三阶段 RL + 优势加权蒸馏 | 能力缺口+外部搜索+rubric RL | 门控蒸馏 vs 优势加权 vs rubric |
| 技能来源 | 完成轨迹（成功+失败） | 成功无技能轨迹 | 越界来源 | 自进化 vs 自挖掘 vs 外部 |
| 推理依赖 | **无技能库/检索** | 无（同结论） | 技能库 | **两篇都"内化消依赖"** |
| 结论一致性 | 内化 > 推理时技能 | 内化消依赖 | 抽象+RL 校准 | **Seed 与 Siri 互为印证** |

### 位置定位
- **本文在领域中的位置**：技能**获取/内化侧**（RL 训练视角，自进化 distill）。
- **演进关系**：技能形成（trace→skill）→ **RL 内化（Siri / Seed / Search2Skill 技能进参数）** → 建库检索（SkillCenter/SkillTrace）。Seed 与 Siri 代表"技能归宿是模型参数而非外部库"的一条独立汇合路线。
- **后续研究方向**：① 把 Seed 的"策略同步自进化"与 Siri 的"配对 rollout 治疗效应验证"结合，为内化加在线效用门控；② 把 Seed 的成功/失败都分析技能与 MMG2Skill 的轨迹根因修订结合；③ 把门控 OPD 用于非 RL 技能库建设的参数内化。

## 我的评价

**8.2/10** — 以"hindsight skill SFT + 策略同步自进化 + 门控 token 级 OPD"把"轨迹→技能→参数内化"做成自进化闭环，密集监督跨三骨干三域一致超 GRPO/Skill-GRPO/蒸馏基线，且"内化>推理时技能"的结论与 Siri 独立印证"技能归宿是参数"。局限是初始技能标注依赖外部分析器、视觉覆盖有限。

## 相关论文
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化，同簇互证
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — RL 技能蒸馏，互补
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans (SPARK)]] — 轨迹验证/蒸馏，同簇
- [[Skill-SD]] — 技能蒸馏基线，Seed 对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2607.14777)
- [GitHub](https://github.com/jinyangwu/SEED)