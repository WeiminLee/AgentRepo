---
date: "2026-08-07"
paper_id: "arXiv:2607.01480"
title: "PMD: Procedural Memory Distillation — Online Reflection for Self-Improving Language Models"
authors: "Ye Liu, Srijan Bansal, Bo Pang, Yang Li, Zeyu Leo Liu, Yifei Ming, Zixuan Ke, Shafiq Joty, Semih Yavuz"
institution: "Salesforce AI Research"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - procedural-memory
  - self-distillation
  - memory-to-skill
  - trace-to-skill
  - on-policy
  - self-improving
  - co-evolution
  - memory-internalization
  - 程序性记忆
  - 技能蒸馏
  - 自进化
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Procedural Memory Distillation (PMD)

## 基础信息
- **论文ID**：arXiv:2607.01480
- **作者**：Ye Liu, Srijan Bansal, Bo Pang, Yang Li, Zeyu Leo Liu, Yifei Ming, Zixuan Ke, Shafiq Joty, Semih Yavuz
- **机构**：Salesforce AI Research
- **发布时间**：2026-07-01
- **会议/期刊**：arXiv (cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2607.01480)

## 摘要

### 英文摘要
Reinforcement learning with verifiable rewards (RLVR), along with recent self-distillation variants such as SDPO, evaluates each rollout against a verifier and updates the policy from that episode-level signal. However, the richer procedural information in the rollout is rarely retained or reused. Across episodes and epochs, the model repeatedly encounters related problems under a changing policy, producing cross-episode signals that episode-local updates cannot capture. We propose Procedural Memory Distillation (PMD), which converts these cross-episode signals into reusable procedural memory and distills it into the policy's weights during training. PMD organizes the memory at three levels of abstraction: raw trajectories, self-reflected strategies and lessons, and higher-level behavioral patterns that recur across problems, all extracted online from the model's own trajectories. A memory-conditioned self-teacher draws on the accumulated experience to supervise the student on its own rollouts. The central design principle is co-evolution: the policy generates rollouts that update the memory, and memory shapes the supervision that updates the policy. Across Qwen3-8B and OLMo3-Instruct-7B, PMD improves over SDPO by 3.8-5.5% on SciKnowEval and 7.9-13.6% on LiveCodeBench. Co-evolution powers these gains: freezing either the memory or the policy trails PMD by more than 10% across SciKnowEval domains.

### 中文翻译
可验证奖励强化学习（RLVR）与近期自蒸馏变体（如 SDPO）对每条 rollout 用验证器打分、从该 episode 级信号更新策略，但 rollout 中**更丰富的程序性信息很少被保留或复用**。跨 episode 与 epoch 时，模型在不断变化的策略下反复遇相关题目，产生**单步更新抓不到的跨 episode 信号**：哪些策略稳定通过验证、哪些失败模式持续、哪些模式反复出现。作者提出 **PMD（程序性记忆蒸馏）**，把这些跨 episode 信号转成**可复用的程序性记忆**并在训练中蒸馏进策略权重。记忆在**三个抽象层级**组织：原始轨迹、自反思的策略与教训、跨题目反复出现的高层行为模式，全部**在线**从模型自身轨迹提取。**记忆条件化的 self-teacher** 用累积经验监督学生自己的 rollout。核心设计原则是**共进化**：策略产 rollout 更新记忆，记忆塑造监督再更新策略。在 Qwen3-8B 与 OLMo3-Instruct-7B 上，PMD 相对 SDPO 在 SciKnowEval 提升 3.8–5.5%、LiveCodeBench 提升 7.9–13.6%。共进化驱动这些增益：冻结记忆或策略任一，在 SciKnowEval 各域都落后 PMD 超 10%。

## 1. 解决什么问题？

### 背景
主流偏好优化与 RLVR（PPO/DPO/GRPO）都在**单 episode 粒度**工作：每条 rollout 拿一个奖励/反馈/hindsight 纠正，更新策略，然后**丢弃经验**。当 episode 独立时这样很自然。但在实践中，模型在**不断演化的策略**下跨 epoch 反复遇到相同或相关问题，这些重复交互携带**跨 episode 信号**——单步更新无法捕获"哪些策略稳定通过验证、哪些失败模式持续、哪些模式反复出现"。

### 问题是什么
近期工作（如 SDPO、on-policy 蒸馏）比纯标量奖励利用了更丰富的信号：当前策略可当 self-teacher，用训练时上下文（文本反馈或同组成功 sibling rollout）重新评估自己的 rollout。这缓解了稀疏奖励与离线蒸馏的分布失配，但**更新仍是 episode 局部的**：它们没有系统保留模型在早期尝试中发现了什么。核心问题：**能否把反复训练经验转成可复用的程序性记忆、并蒸馏进策略权重，让模型在推理时"原生"保有这些程序性知识（无需外部检索）？**

## 2. 用了什么方法？

### 核心思想
PMD 把"跨 episode 的程序性知识"建成**在线三级记忆**（原始轨迹 → 反思策略/教训 → 跨题目行为模式），用一个**记忆条件化的 self-teacher** 在学生自己的 rollout 上监督它，把记忆逐步蒸馏（internalize）进策略权重。一句话：**记忆只当训练脚手架，锻炼完就"融入"策略本体——推理时零记忆依赖。**

### 方法架构
论文框架图（Figure 1）：

![[2607.01480_fig_overview.png|800]]

> 图1：PMD 总览。(1) 学生反复尝试并收到验证器反馈；(2) 自反思把成功/失败总结进在线记忆；(3) teacher 以 experience/insight/behavior 形式检索相关记忆提供记忆条件化监督；(4) 该指导蒸馏进下一 epoch 的学生。底部是记忆层级：从原始轨迹到越来越抽象、可复用的程序性知识。

记忆条件化 teacher 与蒸馏损失（关键公式）：

`$$q_{\theta_t}(\cdot \mid x_i,m_{i,t},g_{i,t}) := \pi_{\theta_t}\left(\cdot \mid \mathrm{reprompt}(x_i,m_{i,t},g_{i,t})\right)$$`

`$$\mathcal{L}_{\mathrm{PMD}}(\theta;\theta_t,M_t)=\mathbb{E}_{x_i,y_i}\left[\sum_{s=1}^{|y_i|} \mathrm{KL}\!\left(\pi_{\theta}(\cdot\mid x_i,y_{i,<s})\;\middle\|\;\mathrm{stopgrad}\left(q_{\theta_t}(\cdot\mid x_i,m_{i,t},g_{i,t},y_{i,<s})\right)\right)\right]$$`

### 关键创新
1. **三级程序性记忆层级（核心洞见）** — **Experience 记忆**（L0，每题原始轨迹/奖励/反馈，最忠实但局部）；**Insight 记忆**（L1，对每题反思出策略+教训，有成功与失败时做**对比式**提炼"什么区分正确与错误推理"，并用成功比例做置信信号）；**Behavior 记忆**（L2，对语义相近题目聚类、把它们的经验与 insight 抽象成跨题目可复用推理模式，全局银行 + 稠密检索 top-K）。三级暴露**忠实度-迁移度**权衡，insight 是折中。
2. **共进化（corew 增益来源，核心洞见）** — 四阶段循环：学生解题收到验证反馈 → 自反思写记忆 → teacher 用记忆条件化监督 → 蒸馏回学生。**策略产 rollout 更新记忆，记忆塑造监督更新策略**。冻结记忆或策略任一都掉 >10%，证明增益来自"记忆与策略在线耦合"而非任一单独组件。
3. **记忆只在训练时用（memory-free inference）** — 记忆只走 teacher 路径，学生推理时**不需要外部检索**。这区别于 RAG/MemGPT/Memento 等推理时记忆 agent，也区别于把技能外置、推理时注入的 skill 库方法——PMD 是"技能进参数"路线，蒸馏后模型原生推理。
4. **保覆盖面（test-time 可扩展性红利）** — PMD 保留 SDPO 会塌缩的答案空间覆盖面：`maj@k→best@k` 的 verifier headroom 宽 2–4×，随 rollout 预算增加而持续提升（SDPO 早饱和）；PMD 解决的问题集比 SDPO 大 9–14%，是"扩覆盖"而非"平移已解集"。

## 3. 实验怎么设计的？

### 数据集
- **SciKnowEval**：科学多选推理基准（生物/化学/物理/材料），报告 avg@16（每条 rollout 答案字母匹配真值得 1.0）。
- **LiveCodeBench**：防污染代码生成基准，执行级单元测试反馈，报告 score@4（稀疏奖励，全单元测试通过才 1.0）。
- 模型：Qwen3-8B、OLMo3-Instruct-7B，think-off 模式（同 SDPO 公平对比），每 prompt 采样 n=8 on-policy rollout。

### 基线方法
- Base Policy、**GRPO**（稀疏奖励优化）、**SDPO**（反馈条件化自蒸馏，无显式程序性记忆）。PMD 与 SDPO 同自蒸馏骨干，只是 teacher 额外条件化在线程序性记忆。

### 评估指标
SciKnowEval avg@16、LiveCodeBench score@4；消融用受控变体；test-time 用 maj@k/best@k 与覆盖 Venn。

### 主要结果
**主结果（Table 1）**：
| 模型 | 方法 | Bio | Chem | Phys | Mat | SciKnow AVG | LiveCode v6 |
|------|------|------|------|------|------|------|------|
| Qwen3-8B | Base | 32.4 | 41.6 | 58.5 | 59.2 | 47.9 | 27.1 |
| | GRPO | 63.2 | 73.2 | 70.6 | 70.7 | 69.4 | 41.2 |
| | SDPO | 63.6 | 80.6 | 72.8 | 80.4 | 74.4 | 47.9 |
| | **PMD** | **68.5** | **82.8** | **74.7** | **82.9** | **77.2** | **51.7** |
| OLMo3-7B | SDPO | 54.1 | 79.0 | 66.1 | 76.8 | 69.5 | 45.0 |
| | **PMD** | **66.1** | **81.3** | **68.2** | **77.4** | **73.3** | **51.1** |

- PMD 相对 SDPO：SciKnowEval +3.8%（Qwen3-8B）/+5.5%（OLMo3-7B）、LiveCodeBench +7.9%/+13.6%。代码域增益更大（成功模式稀缺、需跨多次尝试整合）。

## 4. 消融实验与结论

### 消融设计
**消融（Table 2）**：PMD-Transient（每步后丢弃记忆，隔离"跨步持久性"）、Evolving Memory + Frozen Policy、Frozen Memory + Evolving Policy。

### 关键结论
1. **共进化是增益主因（核心）**：Evolving Memory + Frozen Policy 仅 54.0/35.9（无蒸馏、只是更丰富 prompt，模型从不内化）；Frozen Memory + Evolving Policy 65.0/47.5（比固定好但教师信号随策略演进而过时）。两者都远落后 PMD（77.2/51.7），冻结任一掉 >10%。
2. **反思本身有增益（即使不持久）**：PMD-Transient 仍超 SDPO（+1.3pp SciKnow / +0.2pp LiveCode）——单批结构化 insight 就比原始上下文强。
3. **持久性驱动大部分增益**：PMD 比 Transient 再 +1.5pp SciKnow / +3.6pp LiveCode。任务结构决定权重：科学 MCQ 单批常够、反思与持久约等；代码生成成功模式稀、需跨多次整合，持久性几乎贡献全部增益。
4. **记忆层级（Appendix Table）**：PMD 下 Experience Only 74.3 < Experience+Insight 75.7 < 全层级(含 Behavior) 77.2——**insight + behavior 一起蒸馏最强**；而 Frozen Policy 下 Experience+Insight 58.3 略胜全层级 57.2（外部 prompt 太抽象反而没用）。
5. **内化有表面证据**：无记忆解码时 PMD 比 SDPO 更常出现 strategy/lesson/behavior 词、响应更长（median 185→474 token）但远短于 GRPO 1306——口语化证明程序性指导被吸收进权重而非记忆依赖。

## 5. 借鉴价值

### 对该领域的贡献
把"跨 episode 程序性知识"建成**三级在线记忆**并蒸馏进策略权重，推动从 episode 局部更新到**跨 episode 记忆增强自进化**的转变。对用户研究的 skill 生命周期，这是**"技能/记忆内化进参数"路线在 trace→skill 上的强代表**——直接回答了"怎么把反复训练轨迹转成可复用程序性知识、并在推理时零开销内化"。

### 横向对比
- 相比 **SDPO / on-policy 蒸馏**（本工作直接升级对象）：SDPO 用 episode 局部反馈条件化 teacher；PMD 把跨 episode 在线记忆条件化 teacher，更新仍 episode 局部但教师信号跨 episode 累积。
- 相比 **Siri / Seed / UCOB**（技能进参数蒸馏）：Siri 用优势加权蒸馏、Seed 用门控 token 蒸馏、UCOB 用局部价值差双向选教师；PMD 用**三级程序性记忆条件化 teacher（逆向 KL on-policy 蒸馏）**，且显式研究"记忆层级抽象度 vs 内化"与"共进化必要性"。PMD 与这些形成"技能→参数"路线的多个变体。
- 相比 **GRPO/RLVR**（纯标量奖励）：PMD 用 richer teacher 信号（记忆条件化 self-teacher）替代纯奖励，缓解稀疏奖励与兴趣分布失配。
- 相比 **推理时记忆 agent（RAG/MemGPT/Memento/A-MEM）**：那些推理时依赖外部检索；PMD **只在训练时用记忆**，推理零依赖——是"记忆作为学习机制而非部署依赖"的立场。

### 局限性
- 评估限于**固定任务分布上重复训练**（问题局部经验可跨 epoch 累积），未覆盖长程 agentic 环境（记忆/工具/技能需跨异质任务进化）——作者自指局限。
- 只测两个可验证域（科学推理 + 代码生成），跨域泛化未验证。
- 依赖外部 LLM 做反思/抽象（insight/behavior 生成），与自蒸馏的模型可能不一致。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化进参数
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — on-policy 蒸馏内化技能
- [[UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]] — on-policy 双向自蒸馏（因果信用选教师）
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|SPARK]] — 轨迹级验证蒸馏
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 经验→技能诊断基准

### 对比分析
| 对比维度 | 本文 (PMD) | Siri | UCOB | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 跨 episode 程序性记忆内化 | 技能进参数免检索 | 技能教师不可靠双向选 | **PMD 显式建"三级记忆"再蒸馏** |
| 方法范式 | 三级记忆条件化 self-teacher + 逆向 KL on-policy | 三阶段 RL + 优势加权蒸馏 | 信用感知双向自蒸馏 + UCB 检索 | 记忆脚手架 vs 治疗效应 vs 价值差选教师 |
| 记忆层级 | experience/insight/behavior | 单一技能 | 双级（任务+状态） | PMD 最细的抽象层级研究 |
| 推理依赖 | **零（memory-free）** | 零（内化） | 外置双级技能库 | PMD 与 Siri 同"内化"，UCOB 保留外部库 |
| 核心增益 | 共进化（冻结任一掉 10%+） | 技能内化 | 双向方向 | PMD 强调"记忆-策略共进化"本身 |

### 位置定位
- **本文在领域中的位置**：技能**内化进参数"路线**中"程序性记忆三级蒸馏"的代表（记忆作为训练脚手架、推理零依赖）。
- **演进关系**：技能形成（trace→skill W2S / 经验→skill AutoSkill）→ **内化进参数（PMD 三级记忆蒸馏 / Siri 优势加权 / Seed 门控蒸馏 / UCOB 因果双向 / D2Skill 双粒度）**。PMD 补上"把跨 episode 轨迹建成三级抽象记忆再蒸馏进权重"这一环，与 SkillEvolBench 的"有损抽象瓶颈"呼应——但它用"蒸馏进参数"而非"外置技能库"来规避抽象损失。
- **后续研究方向**：① 把 PMD 的三级记忆与 UCOB 的因果信用度量结合，用局部价值差选"该内化哪级记忆"；② 把共进化思想推广到长程 agentic 环境（作者自指方向）；③ 与 Trace2Skill/RWSA 的轨迹表示结合，把"原始轨迹"级记忆也结构化。

## 我的评价

**8.2/10** — 以"三级程序性记忆（experience/insight/behavior）在线构建 + 记忆条件化 self-teacher 蒸馏进参数"把跨 episode 轨迹知识内化进策略权重（推理零记忆依赖），跨模型/域相对 SDPO 提升 3.8–13.6%，共进化消融证明冻结记忆或策略任一掉 >10%，并揭示 SDPO 的覆盖塌缩与 PMD 的 test-time 扩展红利。局限是固定分布重复训练、未覆盖长程 agentic。评分与 Siri/Seed 同类最强内化路线持平。

## 相关论文
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化，内化路线对照
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — on-policy 蒸馏内化，蒸馏变体对照
- [[UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]] — 因果信用双向自蒸馏，教师选择对照
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 经验→技能诊断，抽象损失对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2607.01480)