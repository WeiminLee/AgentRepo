---
date: "2026-08-07"
paper_id: "arXiv:2603.28716"
title: "D2Skill: Dynamic Dual-Granularity Skill Bank for Agentic RL"
authors: "Songjun Tu, Chengdong Xu, Qichao Zhang, Yaocheng Zhang, Xiangyuan Lan, Linjing Li, Dongbin Zhao"
institution: "中国科学院自动化研究所、鹏城实验室、中山大学"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-bank
  - skill-maintenance
  - dual-granularity
  - reinforcement-learning
  - hindsight
  - task-skill
  - step-skill
  - 技能获取
  - 技能库
quality_score: "8.1/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# D2Skill: Dynamic Dual-Granularity Skill Bank for Agentic RL

## 基础信息
- **论文ID**：arXiv:2603.28716
- **作者**：Songjun Tu, Chengdong Xu, Qichao Zhang, Yaocheng Zhang, Xiangyuan Lan, Linjing Li, Dongbin Zhao
- **机构**：中国科学院自动化研究所、鹏城实验室、中山大学
- **发布时间**：2026-03-28
- **会议/期刊**：arXiv (cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2603.28716) | [GitHub](https://github.com/TU2021/D2Skill-AgenticRL)

## 摘要

### 英文摘要
Agentic reinforcement learning (RL) can benefit substantially from reusable experience, yet existing skill-based methods mainly extract trajectory-level guidance and often lack principled mechanisms for maintaining an evolving skill memory. We propose D2Skill, a dynamic dual-granularity skill bank for agentic RL that organizes reusable experience into task skills for high-level guidance and step skills for fine-grained decision support and error correction. D2Skill jointly trains the policy and skill bank through paired baseline and skill-injected rollouts under the same policy, using their performance gap to derive hindsight utility signals for both skill updating and policy optimization. Built entirely from training-time experience, the skill bank is continuously expanded through reflection and maintained with utility-aware retrieval and pruning. Experiments on ALFWorld and WebShop with Qwen2.5-7B-Instruct and Qwen3-4B-Instruct-2507 show that D2Skill consistently improves success rates over skill-free baselines by 10–20 points. Further ablations and analyses show that both dual-granularity skill modeling and dynamic skill maintenance are critical to these gains, while the learned skills exhibit higher utility, transfer across evaluation settings, and introduce only modest training overhead.

### 中文翻译
Agentic RL 能从可复用经验中大受裨益，但现有基于技能的方法主要提取**轨迹级指导**，且常缺乏维护**不断进化的技能记忆**的原则性机制。作者提出 **D2Skill**，一个用于 agentic RL 的动态**双粒度技能库**，把可复用经验组织成**任务技能**（高层指导）与**步骤技能**（细粒度决策支持与错误纠正）。D2Skill 通过**同一策略下的配对基线 rollout 与技能注入 rollout** 联合训练策略与技能库，用它们的**性能差**派生 hindsight 效用信号，同时用于技能更新与策略优化。技能库完全由**训练时经验**构建，通过 reflection 持续扩展、用**效用感知检索与剪枝**维护。在 ALFWorld 与 WebShop、Qwen2.5-7B-Instruct 与 Qwen3-4B-Instruct-2507 上，D2Skill 相对无技能基线成功率稳定提升 10–20 点。消融与分析显示**双粒度技能建模**与**动态技能维护**对增益都关键，学到的技能效用更高、跨评估设置可迁移，且训练开销适中。

## 1. 解决什么问题？

### 背景
Agentic RL 用语言 agent 解决长程决策任务（交互环境、网页搜索、研究场景）。策略通过文本界面与任务描述 + 有限历史观察动作交互。但这种历史窗口**不是状态的充分统计量**，造成严重部分可观测性，决策跨度越长信用分配越难。在稀疏奖励 + 大动作空间下，孤立学每个任务极低效，策略需要**可跨任务传递的可复用知识**。技能已成为 agentic RL 中一种有效的经验形式（如 SkillRL 从轨迹建技能库、检索引导策略）。

### 问题是什么
现有技能/反思框架有两处局限：
1. **粒度单一，难以纠正局部错误**：多数方法从完整轨迹提取**任务级反思**，提供高层指导，但对**单个交互步骤的细粒度错误**纠正无效。SkillRL 的"两种任务类型"只是任务分类而非技能粒度，且指导停留在任务级——每个任务检索一次技能、全程使用。
2. **技能库无原则性维护**：训练推进中技能库不断膨胀，检索与管理越来越难。没有技能评估与剪枝机制，冗余/无效技能会**污染检索到的指导、阻碍策略优化**。

核心问题：**能否在 agentic RL 中同时提供"任务级高层指导"与"步骤级细粒度纠错"两种粒度技能，并让技能库在训练中可控地进化（不膨胀）？**

## 2. 用了什么方法？

### 核心思想
D2Skill 用**双粒度技能库**组织可复用经验：任务技能给高层指导、步骤技能给细粒度决策支持与局部纠错。训练时把同一策略的 rollout 分成**基线组**与**技能注入组**，用两组**性能差**派生 hindsight 效用信号（同时更新技能效用与策略优化），再叠加**内部奖励重塑**引导有效技能使用。技能库完全由训练经验经 reflection 生成、用 UCB 式效用感知检索 + 效用剪枝维护。一句话：**用一个"基线对照"测出每个技能的因果效用，让技能库在训练中既长大又被剪得紧凑。**

### 方法架构
论文框架图（Figure 1a, Figure 2）：

![[2603.28716_x1.png|800]]

> 图1(a)：D2Skill 框架。任务技能 + 步骤技能双粒度技能库，配对基线/技能注入 rollout 派生 hindsight 信号。

![[2603.28716_x5.png|800]]

> 图2：D2Skill 总体框架。RL 与动态双粒度技能库耦合：每任务 rollout 分成 baseline 组与 skill 组，性能差派生策略优化与技能效用估计的 hindsight 信号。性能差时对代表性失败轨迹 reflection，产出任务技能（高层指导）与步骤技能（局部纠正）。技能带检索键存储、后续交互复用、周期性按效用剪枝管理。

训练流程：

```mermaid
graph LR
    A[任务 g 采样 N rollout] -->|等分| B[baseline 组 N/2<br/>无技能注入]
    A -->|等分| C[skill 组 N/2<br/>检索注入技能]
    B --> D[Δtask = Ȳskill − Ȳbase<br/>hindsight 信号]
    C --> D
    D -->|任务技能共享 Δtask / 步骤技能用轨迹信用| E[技能效用更新 EMA]
    D -->|内部奖励 Rint=λ(Yi−Ȳbase)| F[GRPO 策略优化]
    C -->|性能差 Ȳskill<τref| G[Reflection 外部 LLM<br/>失败+成功轨迹]
    G -->|任务技能 m_task / 步骤技能 m_step| H[技能库 检索键]
    H -->|UCB 效用检索 score=α·sim+(1-α)(u+η√(log/N))| C
    H -->|效用剪枝 evict=u+η√ 保容量| H
```

### 关键创新
1. **双粒度技能（核心洞见）** — 任务技能（retrieval key = 任务 g）给高层指导；步骤技能（key = (g, o_j)）针对最早失败步骤 o_j 给局部纠错。区分"整体怎么打"与"这一步怎么改"，补上现有方法"只给轨迹级指导、难以纠正单步错误"的空白。
2. **配对 rollout 的 hindsight 效用（核心洞见）** — 同一策略下基线组 vs 技能注入组，`Δtask=Ȳskill−Ȳbase`（任务技能共享）与轨迹信用 `c_i=Y_i−Ȳbase`（步骤技能按所在轨迹）更新技能效用 EMA。**用"有无技能的性能差"做因果效用归因**——这正是 Siri 配对 rollout 治疗效应的思想，但 D2Skill 把它并入 RL 训练循环。技能库完全由训练经验构建，不依赖 SkillRL 那种来自验证轨迹的特权信息。
3. **Hindsight 内部奖励重塑** — 技能注入轨迹末端加 `R_int=λ(Y_i−Ȳbase)`，把"技能是否带来超越基线的增益"编码进策略奖励，鼓励策略有效使用检索到的技能，而非只被动接收技能。
4. **UCB 式效用检索 + 效用剪枝维护** — 检索分 `score(m)=α·sim+(1−α)(u_m+η√(log(1+N_r)/(1+n_m)))`（语义相似度 + 效用 + 低检索次数的探索奖励）；剪枝 `evict(m)=u_m+η√(...)`，超容量 N_max 时按 evict 升序淘汰，新技能有 T_prot 保护期。**让技能库在训练中既持续扩展又保持紧凑高效用**。

## 3. 实验怎么设计的？

### 数据集
两个 LLM agentic 基准：
- **ALFWorld**：6 子任务（Pick/Clean/Cool/Look/Heat/Pick2），平均成功率。
- **WebShop**：网页商品搜索购买，平均分 + 成功率。
- 基座：Qwen2.5-7B-Instruct（SFT 初始化）、Qwen3-4B-Instruct-2507（直接用 instruct 模型，WebShop 上两者都近 0 故省略）。外部 reflector：Gemini-3-Flash / O3。

### 基线方法
- 无技能 RL：**GRPO**（核心参照）。
- 记忆增强 GRPO：**Mem0+GRPO、SimpleMem+GRPO**。
- 技能方法：**SkillRL(O3)**（从验证轨迹建库，有特权信息）。
- 闭源 LLM 直接 rollout：Gemini-3-Flash、O3。
- 教师初始化：O3/Gemini 采 300 成功轨迹后 SFT 的强初始化策略。

### 评估指标
各子任务与总体成功率（ALFWorld）、平均分 + 成功率（WebShop）；训练 160 步、每 5 步在 128 验证任务评估、取全程最优。验证阶段技能库固定、只检索不反思不更新。

### 主要结果
**主结果（Table 1，关键行）**：
| 方法 | ALFWorld All | WebShop Score/Succ |
|------|------|------|
| GRPO (Qwen2.5-7B) | 75.0 | 86.0/72.6 |
| SkillRL(O3) | 89.1 | 85.2/72.7 |
| **D2Skill(G3F)** | **90.6** | **91.1/80.5** |
| **D2Skill(O3)** | 87.8 | 90.1/**84.4** |
| GRPO (Qwen3-4B) | 53.9 | -- |
| **D2Skill(O3) (Qwen3-4B)** | **72.7** | -- |

- **vs GRPO 稳定 +10~20 点**：Qwen2.5-7B ALFWorld 75.0→90.6（+15.6 vs GRPO、+1.5 vs SkillRL）；Qwen3-4B ALFWorld 53.9→72.7（+18.8）。WebShop 也全面超 GRPO 与 SkillRL。
- **更受限设置仍胜特权基线**：SkillRL 用验证轨迹建库（特权信息），D2Skill 只用训练经验却取得更好整体性能。
- **教师初始化强设置仍增益**：SFT 后 D2Skill 40 步达 92.2（接近 GRPO 120 步的 92.9）、120 步到 95.3，训练效率与最终性能双提升。
- **reflection 模型的价值来源**：闭源教师直接 rollout 常远低于 RL 训练后的策略，但做 reflector 提炼技能仍带来清晰增益——价值在于**轨迹级诊断与技能抽象**而非直接动作生成。

## 4. 消融实验与结论

### 消融设计
Table 2（ALFWorld, Qwen3-4B）：七变体——w/o task skills / w/o step skills / w/o skill management（不剪枝）/ w/o baseline group（绝对奖励）/ w/o utility retrieval（仅相似度）/ w/o utility module（去掉效用机制）/ w/o skills (GRPO)。

### 关键结论
| 变体 | Train Skill | Train Baseline | Val |
|------|------|------|------|
| D2Skill | 70.9 | 65.8 | **72.7** |
| w/o task skills | 59.1 | 53.7 | 62.7 |
| w/o step skills | 57.8 | 55.8 | 60.2 |
| w/o skill management | 60.0 | 57.4 | 57.8 |
| w/o baseline group | 63.9 | -- | 68.8 |
| w/o utility retrieval | 61.4 | 51.8 | 64.8 |
| w/o utility module | 60.3 | -- | 62.5 |

1. **双粒度都必要**：去掉任务技能或步骤技能都显著降（Val −10.0/−12.5），高层任务指导与细粒度步骤支持互补。
2. **技能管理最关键（核心）**：w/o skill management Val 降到 57.8（比 D2Skill 72.7 低 14.9），是最大退化——**动态维护丢弃无效技能、保留紧凑高效用知识**是增益核心。
3. **基线组/效用估计是辅助**：去掉后降幅较小但清晰，主要在信用分配与技能估值上增益，非直接驱动。
4. **技能可迁移 + 成本低**：去技能库评估时 D2Skill 训练的策略仍与 GRPO 相当或更优——**部分技能增益已内化进策略**；训练 25.6h vs GRPO 20.8h、SkillRL 49.2h（约 1.7× 快于 SkillRL），增量嵌入 + 分批检索降开销。

## 5. 借鉴价值

### 对该领域的贡献
在 agentic RL 中提出**双粒度技能库**（任务 + 步骤），用**配对 rollout 性能差**做 hindsight 效用归因并融入 GRPO（效用更新 + 内部奖励重塑），配 UCB 检索 + 效用剪枝让技能库在训练中可控进化。对用户研究的 skill 生命周期，这是**技能建库/维护侧 + RL 训练内化交汇**的强代表——直接演示了"技能库怎么在 RL 中联合训练、怎么用因果信号测技能效用、怎么剪枝不膨胀"。

### 横向对比
- 相比 **SkillRL**（最相关工作）：SkillRL 的"两种任务"是任务分类而非粒度，指导停留在任务级（每任务检索一次）；D2Skill 用任务+步骤双粒度、逐步检索，且技能生成维护在训练中而非靠验证特权信息。
- 相比 **Siri / Seed**（技能内化进参数、推理免技能库）：D2Skill 训练中外置技能库、评估时也用它（固定），但**部分增益已内化进策略**（去库仍胜 GRPO）——在"外置库"与"内化"之间取中间态，与 Siri 的"内化消依赖"、Seed 的"门控蒸馏"形成互补。
- 相比 **CODESKILL**（技能管理可学习化）：D2Skill 用配对 rollout 差 + UCB 效用做原则性维护，CODESKILL 用 RL 学管理策略——同为"技能库怎么维护"的两种路径。
- 相比 **ASPIRE / ComfyClaw**（失败归因→技能）：D2Skill 的 reflection 也用失败轨迹提炼技能，但按"任务/步骤"双粒度组织而非按技能库进化簇。

### 局限性
- 评估仅两个基准（ALFWorld/WebShop），泛化未验证。
- 依赖外部 reflector LLM（Gemini/O3）做技能生成，未完全自给。
- 任务是文本交互 agentic，3D/视觉/长程专业任务未覆盖。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化（配对 rollout 治疗效应）
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — RL 技能蒸馏内化
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准

### 对比分析
| 对比维度 | 本文 (D2Skill) | Siri | CODESKILL | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 双粒度技能库 + RL 联合训练 | 技能内化进参数免检索 | 技能管理策略可学习化 | **D2Skill 用基线对照给技能测因果效用** |
| 方法范式 | 配对 rollout 差 + UCB 检索 + 效用剪枝 + GRPO | 三阶段 RL + 优势加权蒸馏 | 管理策略 + GRPO + 混合奖励 | 因果对照 vs 治疗效应 vs RL 管理 |
| 技能粒度 | **任务+步骤双粒度** | 单一技能 | 多粒度（任务级+事件驱动） | D2Skill 显式"步骤级纠错" |
| 推理依赖 | 评估用外置技能库 | 无库 | 检索注入 | D2Skill 部分增益已内化 |
| 维护 | 效用剪枝 UCB | 动态 SkillBank | 显式 add/merge/drop 学习 | 三种维护路径互补 |

### 位置定位
- **本文在领域中的位置**：技能**建库/维护 + RL 内化交汇**的代表（双粒度 + 因果效用维护）。
- **演进关系**：技能形成（trace→skill）→ 建库检索（SkillCenter/SkillTrace）→ **RL 联合训练与维护（D2Skill 双粒度 / Siri 内化 / Seed 蒸馏 / CODESKILL 可学习管理）** → 演化维护（GSE）。D2Skill 补上"技能库怎么在 RL 训练中联合优化、用基线对照测效用"这一环。
- **后续研究方向**：① 把 D2Skill 的配对 rollout 效用与 Siri 的配对治疗效应结合，统一"技能因果效用"度量；② 把 CODESKILL 的可学习维护策略接到 D2Skill 的 UCB 剪枝上，学剪枝阈值；③ 把双粒度（任务/步骤）推广到步骤技能更细的"事件驱动"粒度（如 CODESKILL 的事件驱动技能）。

## 我的评价

**8.1/10** — 以"任务+步骤双粒度技能库 + 配对 rollout 差做 hindsight 效用 + UCB 检索与效用剪枝"让技能库与 agentic RL 联合训练，成功率稳定 +10~20 点、且只用训练经验就胜过用验证特权的 SkillRL；消融证明动态维护是关键（w/o 降 14.9）、部分增益已内化进策略。局限是仅两基准、依赖外部 reflector。

## 相关论文
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化，配对 rollout 机制对照
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — RL 技能蒸馏，内化路线对照
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护，维护侧互补
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断，对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2603.28716)
- [GitHub](https://github.com/TU2021/D2Skill-AgenticRL)