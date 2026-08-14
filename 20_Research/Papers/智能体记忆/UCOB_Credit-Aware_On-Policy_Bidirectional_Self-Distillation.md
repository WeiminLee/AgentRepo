---
date: "2026-08-07"
paper_id: "arXiv:2606.29502"
title: "UCOB: Learning to Utilize and Evolve Agentic Skills via Credit-Aware On-Policy Bidirectional Self-Distillation"
authors: "Songjun Tu, Chengdong Xu, Qichao Zhang, Yiwen Ma, Yaocheng Zhang, Linjing Li, Dong Li, Xiangyuan Lan, Dongbin Zhao"
institution: "中国科学院自动化研究所、鹏城实验室、Memorax AI"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-bank
  - self-distillation
  - credit-aware
  - bidirectional
  - reinforcement-learning
  - on-policy
  - 技能获取
  - 技能库
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# UCOB: Learning to Utilize and Evolve Agentic Skills via Credit-Aware On-Policy Bidirectional Self-Distillation

## 基础信息
- **论文ID**：arXiv:2606.29502
- **作者**：Songjun Tu, Chengdong Xu, Qichao Zhang, Yiwen Ma, Yaocheng Zhang, Linjing Li, Dong Li, Xiangyuan Lan, Dongbin Zhao
- **机构**：中国科学院自动化研究所、鹏城实验室、Memorax AI
- **发布时间**：2026-06-28
- **会议/期刊**：arXiv (cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2606.29502) | [GitHub](https://github.com/TU2021/UCOB)

## 摘要

### 英文摘要
Skill memories can improve agentic reinforcement learning by reusing past experience as textual guidance, but retrieved skills are not oracular: they may help in one state while misleading the same policy in another. This makes the common privileged-teacher assumption fragile, namely that a skill-conditioned prompt can be treated as a fixed teacher for the no-skill prompt. We introduce UCOB, a framework for learning to utilize and evolve agentic skills via credit-aware on-policy bidirectional self-distillation. UCOB treats skill-conditioned and no-skill prompts as two on-policy context views of the same model, compares their return-to-go within the same task and anchor state, and uses the higher-return view as the local teacher. This local credit signal internalizes useful skill-conditioned behavior, corrects misleading skill usage, and guides task/state skill memory updates, utility-aware retrieval, and reflection self-training. Experiments on agentic tasks, including ALFWorld, WebShop, and Search-QA, show that UCOB outperforms skill-free RL, skill-memory baselines, and self-distillation methods across model scales, with up to 23.5 and 18.0 point gains over SOTA baselines on ALFWorld and WebShop.

### 中文翻译
Skill memory 能通过把过往经验当文本指导复用来改进 agentic RL，但检索到的技能**并非 oracular（全知）**：它们可能在某个状态有用、却在另一个状态误导同一策略。这让常见的**特权教师假设**变得脆弱——即"技能条件的 prompt 可被当作无技能 prompt 的固定教师"。作者提出 **UCOB**，一个通过**信用感知的 on-policy 双向自蒸馏**学习利用与进化 agentic 技能的框架。UCOB 把技能条件 prompt 与无技能 prompt 当作同一模型的两个 on-policy 上下文视角，在同一任务与 anchor state 内比较它们的 return-to-go，用**高回报视角作局部教师**。这个局部信用信号内化有用的技能条件行为、纠正误导性的技能使用，并指导任务/状态技能记忆更新、效用感知检索与 reflection 自训练。在 ALFWorld、WebShop、Search-QA 等 agentic 任务上，UCOB 跨模型规模超越无技能 RL、技能记忆基线、自蒸馏方法，在 ALFWorld 与 WebShop 上相对 SOTA 基线最高提升 23.5 与 18.0 点。

## 1. 解决什么问题？

### 背景
Agentic RL 让语言 agent 在长程交互任务里行动。与单轮推理不同，这些环境要求 agent 在部分可观测下行动、从局部错误恢复、把稀疏结果奖励分配到很多中间决策。一个自然的降难度方式是**复用过往经验**：agent 反思轨迹、存可复用的文本技能、在后续状态检索相关技能、用外部记忆条件化未来动作。技能增强的 agent 方法已显示这种记忆能提升探索与样本效率。

### 问题是什么
当这些检索技能进一步用于**训练**时，一个更强的假设常隐式进入：**技能条件行为被当作更好的监督来源**。但作者指出这个假设**脆弱**：检索到的技能可能无关、过期、过于通用、或与当前状态局部错配，agent 甚至可能无法把有用技能 grounding 到当前观察。于是**技能条件 prompt 可能在某个状态帮助、却在另一个状态误导同一策略**。此前方法改进技能构建/策展/技能条件自蒸馏，但监督方向常**固定**从技能条件视角到无技能视角。作者诊断（Section 2）挑战这个固定教师观：技能条件分支并不一致地优于无技能分支，且让技能条件 rollout 变 on-policy 也不消除这种歧义。核心问题：**当技能与无技能视角在同一状态分歧时，哪个视角该教另一个？**

## 2. 用了什么方法？

### 核心思想
UCOB 把检索技能当作**候选上下文**而非特权标签：把技能条件与无技能 prompt 看作同一在线模型的两个 on-policy 视角，在同一任务+anchor state 内比较 return-to-go，**让高回报视角当局部教师**去蒸馏另一视角——技能有用就内化、技能误导就用无技能视角纠正。同一局部回报差再复用去更新任务/状态技能记忆、做效用感知检索、训练 reflection 技能写入器，闭环连接策略学习与技能进化。一句话：**"技能是不是好老师"由同一状态下的回报对比说了算，而不是预先假定技能一定更好。**

### 方法架构
论文框架图（Figure 1, Figure 6）：

![[2606.29502_x2.png|800]]

> 图1：UCOB 框架总览 + 经验总结：混合技能/无技能 rollout、anchor-state 分组、信用感知双向自蒸馏、技能记忆在线进化。

![[2606.29502_x9.png|800]]

> 图2：UCOB 完整管线。双级技能检索（任务+状态）→ 混合技能/无技能 rollout → 信用感知双向自蒸馏（CBSD）→ 在线技能记忆进化。

诊断观察（Section 2）：

![[2606.29502_x5.png|800]]

> 图3：SDAR 评估（训练时带技能 vs 不带技能）。技能条件下评估不总占优（WebShop 上全程更弱）——技能条件教师**不可靠且不自纠**。

![[2606.29502_x6.png|800]]

> 图4：双 rollout 固定方向 SDAR。把技能放进 rollout 本身（on-policy）缩小视角差距，但仍不使技能条件视角一致更好——on-policy 不解决教师歧义。

![[2606.29502_x7.png|800]]

> 图5：状态分组与轨迹步诊断。技能减去无技能的价值差在状态组里**混合符号**，且更好分支会在轨迹内切换——教师方向应依赖每状态组的局部价值差。

CBSD 训练目标（关键公式）：

`$$\mathcal{L}=\mathcal{L}_{\mathrm{RL}}+\lambda_{\mathrm{CBSD}}\mathcal{L}_{\mathrm{CBSD}}+\lambda_{\mathrm{refl}}\mathcal{L}_{\mathrm{refl}}+\beta_{\mathrm{KL}}\mathcal{L}_{\mathrm{KL}}$$`

其中 CBSD 用同一任务+anchor state 组内最高回报记录作参考视角，反向蒸馏到对立视角，并叠加回报差权重 `w_e` 与置信门 `g_e,j`：

`$$\mathcal{L}_{\mathrm{CBSD}}=\frac{1}{Z_{\mathrm{CBSD}}}\sum_{e\in\mathcal{P}_{\mathrm{CBSD}}}\sum_j \chi_{e,j}D_{e,j}^{\mathrm{topK}},\quad \chi_{e,j}=m_{e,j}w_e g_{e,j}$$`

### 关键创新
1. **诊断：技能条件教师不可靠（核心洞见）** — 三个诊断实验揭示：①固定方向技能→无技能蒸馏评估不占优（WebShop 上技能分支全程更弱）；②把技能条件 rollout 变 on-policy（双 rollout）只缩小差距、不消除歧义；③同一任务+anchor state 内技能减无技能的**价值差混合符号**，且更好分支可在轨迹内切换。结论：教师方向必须由局部价值差决定，而非预设技能更好。
2. **Credit-Aware Bidirectional Self-Distillation（CBSD，核心洞见）** — 在同一任务+anchor state 组内选出最高 return-to-go 记录作局部胜者，把它的响应分布蒸馏到**对立**上下文视角（技能胜则技能教无技能、无技能胜则无技能教技能）。用回报差 `Δ_e` 加权、加回报差阈值 `ε_CBSD` 过滤、加基于对数似然差的置信门 `g_e,j` 抑制参考不可靠位置。理论（Proposition 1）证明这是低值分支向高值分支移动的局部优势改进。
3. **双级技能记忆 + 效用感知 UCB 检索** — 维护任务级（episode 级策略）与状态级（局部决策规则，从同一 anchor-state 对比 grounding）两个技能池。技能带文本原则/适用条件/检索键/效用/使用次数，用 `R_p(m;s_t)=α·sim+(1−α)(U(m)+η√(log(N_p+1)/(n_m+1)))` 检索，效用用 EMA 更新——反复帮助的技能更容易被检索。
4. **Reflection 技能写入器自训练** — 用技能效用的池归一化优势 `A_m^{refl}=(U(m)−μ_pool)/max(σ_pool,ε)` 重放自己的 reflection 提示-响应对做 clipped policy-gradient 训练：**高效用记忆提高其 reflection 响应似然、低效用被降权或抑制**，让技能生成本身也进化。

## 3. 实验怎么设计的？

### 数据集
三个 agentic 基准：
- **ALFWorld**：6 类子任务（Pick/Look/Clean/Heat/Cool/Pick2），总体成功率。
- **WebShop**：128 任务评估集，Score/Succ。
- **Search-QA**：7 数据集（NQ/TriviaQA/PopQA 单跳 + HotpotQA/2Wiki/MuSiQue/Bamboogle 多跳），平均准确率。
- 骨干：Qwen2.5-7B-Instruct、Qwen2.5-3B-Instruct、Qwen3-1.7B（跨三模型规模）。

### 基线方法
- 无技能 RL：**GRPO**。
- 逐步信用 RL：**GiGPO**（作者 RL 骨干）。
- 技能记忆：**SkillRL、D2Skill、Skill1、SAPO、SkillC**。
- 自蒸馏：**SDAR、Skill-SD、RLSD、StepOPSD**（部分带 token 级门控）。

### 评估指标
ALFWorld 成功率、WebShop 分数/成功率、Search-QA 准确率。

### 主要结果
**主结果（Table 2，关键模型）**：
| 方法 | ALFWorld Succ | WebShop Succ | Search-QA Avg |
|------|------|------|------|
| GRPO (Qwen2.5-7B) | 81.2 | 72.6 | 42.0 |
| GiGPO | 90.8 | 72.8 | 47.2 |
| SkillRL | 89.9 | 72.7 | 47.5 |
| D2Skill | 87.8 | 80.5 | 48.1 |
| SDAR | 85.9 | 82.8 | 49.0 |
| **UCOB (Qwen2.5-7B)** | **93.0** | **85.9** | 48.2 |
| GiGPO (Qwen3-1.7B) | 79.7 | 45.3 | 41.0 |
| Skill1 (Qwen3-1.7B) | 65.6 | 61.7 | 42.3 |
| **UCOB (Qwen3-1.7B)** | **89.1** | **79.7** | 42.1 |

- **跨三模型规模全面领先**：Qwen2.5-7B ALFWorld 93.0（超 SDAR 85.9）、WebShop Succ 85.9（超 SDAR 82.8）；Qwen3-1.7B ALFWorld 89.1（vs GiGPO 79.7、超 SOTA 基线最高 23.5 点）、WebShop 79.7（超 18.0 点）。
- **小模型收益最大**：3B/1.7B 上相对无技能/自蒸馏基线提升尤其显著，说明信用感知双向蒸馏对小模型纠正误导技能使用特别有效。
- **Search-QA 与 SDAR 持平最优**（48.2 vs 49.0），主要增益在 WebShop/ALFWorld 的交互决策。

## 4. 消融实验与结论

### 消融设计
拆 CBSD 各机制与设计选择：教师方向路由、技能记忆进化、训练成本分析。

### 关键结论
1. **教师方向必须局部自适应**：固定技能→无技能方向在负回报差（技能误导）时局部有害；CBSD 翻转教师方向、保持局部更新为正。这是相对 SDAR 的核心增益。
2. **双级技能（任务+状态）互补**：状态级技能从 anchor-state 价值对比 grounding（优于 D2Skill 从轨迹/片段总结），补上轨迹级总结"全局方向对、局部更新错"的缺口。
3. **效用感知检索 + reflection 自训练闭环有效**：技能库既长大又被效用剪得紧凑，技能写入器随效用进化。
4. **训练成本可控**：消融与分析确认各模块贡献与效率，CBSD 作为辅助损失叠加在在线 RL 上。

## 5. 借鉴价值

### 对该领域的贡献
把"技能条件上下文"从**特权教师标签**重新定位为**候选上下文**，用同任务同 anchor-state 的 return-to-go 对比做**信用感知双向自蒸馏**决定教师方向，并把同一局部信用信号复用到技能记忆更新、效用检索、reflection 自训练，形成策略学习与技能进化闭环。对用户研究的 skill 生命周期，这是**技能利用/内化 + RL 训练交汇**的强代表——直接回答了"技能该不该被当作教师、什么时候技能误导策略、怎么用因果信用信号决定蒸馏方向"。

### 横向对比
- 相比 **D2Skill**（同团队前作，双粒度技能库 + 配对 rollout 效用）：D2Skill 用配对基线对照测技能效用，UCOB 用同 anchor-state 的**双向** return 对比做蒸馏方向选择——UCOB 把"配对 rollout 差"从单向效用归因推进到**双向教师选择**，且状态级技能从 anchor-state 对比 grounding 而非轨迹总结。
- 相比 **SDAR / Skill-SD**（固定技能→无技能自蒸馏）：UCOB 诊断证明固定方向不可靠，改双向按局部价值差选方向；SDAR 的 token 级门控被 UCOB 保留为置信门并配回报差权重。
- 相比 **Siri / Seed**（技能内化进参数）：UCOB 也把有用技能行为蒸馏进无技能上下文（内化），但用**局部价值差**而非优势加权/门控蒸馏，并保留外部双级技能库供检索。
- 相比 **Skill1 / SkillRL**（技能库进化）：UCOB 增加状态级技能 + 信用感知监督 + 技能写入器自训练，是技能库"利用 + 进化"更完整的耦合。

### 局限性
- 评估聚焦文本交互 agentic（ALFWorld/WebShop/Search-QA），3D/视觉/长程专业任务未覆盖。
- 依赖 anchor-state 分组的良好定义，复杂状态空间的分组质量可能影响教师选择。
- 双向蒸馏的局部理论保证（Proposition 1）是单步局部解释，非全非平稳系统的全局收敛证明。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] — 双粒度技能库 + 配对 rollout 效用（同团队前作）
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化（配对 rollout 治疗效应）
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — 技能蒸馏内化
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准

### 对比分析
| 对比维度 | 本文 (UCOB) | D2Skill | Siri | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能条件教师不可靠，双向选方向 | 双粒度技能库 + RL 联合训练 | 技能内化进参数免检索 | **UCOB 用局部价值差决定谁教谁** |
| 方法范式 | 信用感知双向自蒸馏 + UCB 检索 + reflection 自训练 | 配对 rollout 差 + UCB 检索 + 效用剪枝 + GRPO | 三阶段 RL + 优势加权蒸馏 | 双向教师 vs 单向效用 vs 治疗效应 |
| 教师方向 | **双向，按 anchor-state 回报差** | 固定技能导向（检索注入指导） | 固定技能→策略 | UCOB 是首个显式挑战固定教师方向 |
| 状态级技能 | 从 anchor-state 价值对比 grounding | 从轨迹/片段总结 | 单一技能 | UCOB 更细粒度、更因果 |
| 结论一致性 | 技能既可利用又可误导，需按状态信用 | 配对对照测因果效用 | 技能进参数 | 都走"因果信用"路线，UCOB 补双向 |

### 位置定位
- **本文在领域中的位置**：技能**利用 + 训练内化**交汇处"挑战固定教师假设"的代表（信用感知双向蒸馏）。
- **演进关系**：技能形成（trace→skill）→ 建库检索（SkillCenter/SkillTrace）→ **RL 联合训练与利用（D2Skill 双粒度 → UCOB 信用感知双向蒸馏 / Siri 内化 / Seed 蒸馏）**。UCOB 把 D2Skill 的配对 rollout 思想从"测技能效用"推进到"决定双向蒸馏方向"，补上"技能不该被无条件当老师"这一因果信用缺口。
- **后续研究方向**：① 把 UCOB 的局部价值差选方向与 Siri 的治疗效应度量统一，建立"技能因果效用"完备度量；② 把 UCOB 的反射自训练与 CODESKILL 的可学习管理策略结合，让技能写入也进化；③ 把 anchor-state 双向蒸馏推广到 3D/视觉/长程任务。

## 我的评价

**8.2/10** — 以"技能条件教师不可靠"的实证诊断 + **信用感知双向自蒸馏**（同任务同 anchor-state 回报差决定教师方向）+ 双级技能记忆/效用检索/reflection 自训练闭环，把技能利用从"固定特权教师"推进到"按状态信用自适应"，跨三模型规模超 SOTA 基线最高 23.5/18.0 点。局限是文本文互场景、anchor-state 分组依赖、局部理论保证。

## 相关论文
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] — 同团队前作，配对 rollout 效用，双向蒸馏的思想来源
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化，因果信用对照
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — 技能蒸馏内化，蒸馏路线对照
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断，对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.29502)
- [GitHub](https://github.com/TU2021/UCOB)