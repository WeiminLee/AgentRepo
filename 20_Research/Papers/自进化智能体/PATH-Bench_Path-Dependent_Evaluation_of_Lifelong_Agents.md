---
date: "2026-08-17"
paper_id: "arXiv:2608.01149"
title: "PATH-Bench: Path-Dependent Evaluation of Lifelong Agents"
authors: "Xidong Yang, Xingyi Zhang, Wenhao Li, Wenyan Liu, Junjie Sheng, Yun Hua, Wei Yin, Tao Fang, Chuyun Shen, Xiangfeng Wang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 智能体记忆
  - lifelong-agent
  - path-dependence
  - forward-transfer
  - backward-transfer
  - forgetting
  - selective-experience-use
  - 路径依赖
  - 终身智能体
quality_score: "8.5/10"
pdf_path: "2608.01149.pdf"
created: "2026-08-17"
updated: "2026-08-17"
status: analyzed
---

# PATH-Bench: Path-Dependent Evaluation of Lifelong Agents

## 基础信息
- **论文ID**：arXiv:2608.01149
- **作者**：Xidong Yang, Xingyi Zhang, Wenhao Li, Wenyan Liu, Junjie Sheng, Yun Hua, Wei Yin, Tao Fang, Chuyun Shen, Xiangfeng Wang
- **机构**：华东师范大学、同济大学、蚂蚁集团、上海交通大学、交通银行、上海对外经贸大学、深圳环路研究院
- **发布时间**：2026-08-02
- **会议/期刊**：arXiv preprint（cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2608.01149) | [PDF](https://arxiv.org/pdf/2608.01149) | [本地PDF](2608.01149.pdf)

## 摘要

### 英文摘要
Lifelong LLM agents increasingly adapt through external learning states that store past interactions as retrievable memories or reusable skills, yet existing benchmarks rarely account for how the path of accumulated experience shapes what agents transfer and retain. We establish PATH-Bench, a benchmark for path-dependent evaluation of lifelong agents. PATH-Bench estimates directed task relationships via multi-model in-context learning and constructs probe-centered sequences with controlled helpful and interfering histories, scoring all tasks for average performance while tracking recurring probes to measure forward transfer, backward transfer, and forgetting. We evaluate eight representative agents on single-turn code generation and multi-turn tool-use tasks under positive- and negative-dominant histories. Benchmark results show that experience utility depends jointly on how experience is represented and on the task's interaction structure, that strong transfer does not ensure retention, and that later experience can reshape gains acquired earlier in the learning path. Based on these findings, we propose Selective Experience Use (SEU), an agent harness that regulates how path-accumulated experience influences each new task, admitting helpful items while filtering out potential interference.

### 中文翻译
终身 LLM 智能体越来越多地通过**外部学习状态**（可检索记忆 / 可复用技能）来适应，但现有 benchmark 极少考虑**经验积累的"路径"如何塑造智能体的迁移与保留**。PATH-Bench 提出**路径依赖评测**：用多模型 in-context learning 估计有向任务关系，构造"probe 为中心 + 受控有益/干扰历史"的任务序列，用平均性能 + 前向迁移 + 后向迁移 + 遗忘四个指标追踪。在 8 个代表性智能体、代码生成（单轮）与工具使用（多轮）任务、正/负主导历史上评测，发现：经验效用取决于**表示方式 × 任务交互结构**；强迁移 ≠ 强保留；后期经验会重塑早期收益。据此提出 **SEU（选择性经验使用）** harness——在每个新任务处裁决已有经验，放行有用项、过滤干扰项——绝大多数场景下稳定降低遗忘、提升前向迁移。

## 1. 解决什么问题？

### 背景
业界愿景是"持久 agent"：从经验学习、建记忆、跨交互越用越强。终身 LLM agent 主流做法是**冻结骨干、通过 harness 维护外部学习状态**（记忆或技能）来实现适应。但 harness 的效果取决于：保留了什么、怎么表示、以及经验**通过什么路径**积累——而在终身学习的评测里，**路径依赖几乎没人管**：现有 benchmark 不控制 harness 更新外部状态的历史，正经验可能带来正迁移，误导性记忆/过时策略/冲突技能则可能造成持续干扰。

作者先做了一个前导实验：在 LifelongAgentBench 上，**相同的任务集、不同的任务顺序，能改变 agent 的排名**（Figure 1：AP/FWT/BWT/FGT 各指标的 rank 都在跳）。固定或随机的路径根本无法暴露"先前经验如何塑造后续表现"。

### 问题是什么
两个工程难点挡住了路径依赖分析：
1. **穷举任务历史不可行**：评估单个 agent 任务就要多步推理/工具调用/环境交互/反馈，而传统终身学习指标要求沿学习轨迹反复重估整个任务集——组合爆炸。
2. **事件序列友好但难控制**：如何高效地评测"任务路径依赖如何塑造终身性能"，尤其是**前向迁移、后向迁移、遗忘**四个传统指标？

核心理念：用**关系引导的采样**替代穷举历史，用**单 probe 的纵向追踪**替代重复全任务评估。

## 2. 用了什么方法？

### 核心思想
PATH-Bench = **关系估计** + **probe 中心序列采样** + **三类指标追踪**。先把任务间的转移关系用"多模型 ICL one-shot 增益"估计出来（低成本代理），再按正/负/中性关系采样"probe + 干预任务"的序列，通过重复出现 probe 时的表现变化读出前向/后向迁移与遗忘。发现规律后再把结论落地成 SEU harness（用的时候过滤经验）。

### 方法架构

![[2608.01149_lifelong-overview_page1.png|800]]

> 图：PATH-Bench 总览。① Task Pool：BigCodeBench（单轮代码生成）+ WildToolBench（多轮工具使用），按"可提升空间"（既不太易也不太难）各选 120 任务。② 用 3 个冻结骨干（DeepSeek-V4-Flash / GPT-5.4-mini / GLM-5.0）做 ICL 有向任务关系估计，多数投票（≥2/3）定符号，mixed 对排除。③ 按正/负主导历史构造 probe 中心序列（冷启动 → 正 warm-up → 干预任务插在 probe 之间）。④ 评估：AP/FWT/BWT/FGT，h arness 外部状态（memory/skill bank）在正/负历史下更新。

### 关键创新

1. **多模型 ICL 转移增益矩阵** — 直接估计成对任务转移太贵，改用 one-shot ICL 增益做代理：
   $$M_{i,j} = S(t_j \mid t_i) - S(t_j \mid \emptyset)$$
   每个有向对由 3 个模型各自估（5 seeds 平均），≥2 模型同符号才定论（positive/neutral/negative），mixed 对排除。Appendix B 验证了投票矩阵的跨模型一致性和 multi-task 组合下 one-shot 信号的保持。

2. **Probe 中心序列采样（正/负主导双条件）** — 选一个 probe 任务 $T_{probe}$，其余任务按投票矩阵分成正/中性/负转移集；干预任务更新外部状态，probe 重复出现只做评估（不更新）。序列结构：冷启动 baseline $p_{cold} \equiv p^{probe}_1$ → 5 个正转移 warm-up → post-warm-up 参考 $p_{warm} \equiv p^{probe}_2$ → 后续 probe 测量点。70% 干预取自主导转移集、30% 随机。

3. **四指标拆分迁移与保留**（关键设计：把传统终身学习指标搬到 LLM agent 的 probe 轨迹上）：
   $$FWT = \frac{1}{n-2}\sum_{i=3}^{n}(p^{probe}_i - p_{cold}), \quad BWT = \frac{1}{n-2}\sum_{i=3}^{n}\max(0, p^{probe}_i - p_{warm}), \quad FGT = \frac{1}{n-2}\sum_{i=3}^{n}\max(0, p_{warm} - p^{probe}_i)$$
   FWT 对冷启动为正收益，BWT 对 warm-up 为正后效，FGT 对 warm-up 为丢失。

4. **SEU（Selective Experience Use）落地诊断结论** — 在 agent 原生检索模块和推理模型之间加一个轻量裁决层：每条检索项判当前任务——直接可用（preserve，保留具体细节）/ 只有高层模式可迁移（abstract，压缩为任务相关指导）/ 不可用（ignore，过滤）。把"评测发现"闭环成"改进方案"。

## 3. 实验怎么设计的？

### 数据集
**BigCodeBench**（单轮，代码生成/复杂指令/函数调用，按任务是否完成计分）、**WildToolBench**（多轮，真实用户行为、跨工具规划执行，按子任务完成比例计分）。per task pool 各 120 任务、50 条序列 × 5 次运行；基础推理模型 DeepSeek-V4-Flash。

### 基线方法
8 个代表性终身 agent，三类：
- **RAG**：BGE-M3 RAG、HippoRAG-v2
- **Agentic Memory**：Clin（因果规则）、AWM（工作流）、SimpleMem（结构化指导）、MemRL（奖励更新记忆效用）
- **Skill**：AutoSkill、SkillClaw
记忆无关基线：DeepSeek-V4-Flash 零记忆。

### 评估指标
AP（平均性能）、FWT（前向迁移）、BWT（后向迁移）、FGT（遗忘），含正/负主导两种历史条件。

### 主要结果

| 数据集 | 方法 | 正主导 AP/FWT/BWT/FGT | 负主导 AP/FWT/BWT/FGT |
|--------|------|----------------------|----------------------|
| BigCodeBench | 记忆无关基线 | 70.18 / -- / -- / -- | 67.67 / -- / -- / -- |
| | **AutoSkill** | **73.93** / **6.67** / 6.91 / **7.04** | **71.01** / 6.73 / 7.43 / **7.90** |
| | HippoRAG-v2 | 70.52 / 4.59 / **10.31** / **5.32** | 67.85 / **7.03** / 5.99 / 16.15 |
| WildToolBench | 记忆无关基线 | 42.80 / -- / -- / -- | 43.00 / -- / -- / -- |
| | **Clin** | **46.29** / 0.73 / 3.06 / 2.63 | **46.40** / -0.63 / **3.07** / **2.30** |
| | AWM | 42.86 / 0.01 / 3.10 / 2.69 | 42.84 / **2.02** / **3.25** / 1.83 |

**三大发现**：
- **① 外部经验并不普遍提升性能**：BigCodeBench 上 BGE-M3 RAG/Clin/AWM/SimpleMem 双条件下都不如记忆无关基线；WildToolBench 上 HippoRAG-v2/AutoSkill/SkillClaw 双双垫底。瓶颈不是"存不下"，而是**"判断当前任务该不该用"**——无关、冲突或过于 task-specific 的经验会抵消复用好处。
- **② 有用的经验表示取决于任务的交互结构**：单轮 BigCodeBench 上"保留 task-specific 经验"的赢（AutoSkill AP 最高、FWT 最强）；多轮 WildToolBench 上"蒸馏成紧凑抽象"的赢（Clin 因果规则 AP 最高、AWM 工作流 FWT/BWT 最佳）。**没有任何 agent 同时在两个数据集拿最优**。
- **③ 迁移与保留分离**：HippoRAG-v2 负主导 FWT 最高（7.03）却仍大遗忘（16.15）；AutoSkill/MemRL（都带选择步骤）遗忘少得多但迁移弱。MemRL 在 WildToolBench 的高 FGT 说明"光有选择不够，表示和任务结构不匹配时保留照样崩"。

**路径动态**（Figure 3）：即使正主导历史下，8 个 agent 中 5 个还是漂到 $p_{warm}$ 之下；负主导下所有人低于 $p_{warm}$。受控路径切换（Figure 5）：最近的区间主导——Neg→Pos 时 7/8 恢复，Pos→Neg 时 5/8 丢失部分增益 → **probe 状态反映"近期历史的转移特征"多于"累积历史"**，解释持续路径的侵蚀。

## 4. 消融实验与结论

### 消融设计
路径切换对照实验（BigCodeBench）：构造 $X \to I_1 \to X \to I_2 \to X$ 匹配序列（X=probe，I 每 5 任务区间纯正/纯负），得 Pos→Pos / Pos→Neg / Neg→Pos / Neg→Neg 四个条件，30 序列 × 5 runs。
SEU 评估：在 50 条主序列中的 20 条子集上，对 HippoRAG-v2 / AWM / AutoSkill 三个代表 agent 加 SEU 前后配对比较。

### 关键结论
- **正转移区间普遍提升下一次 probe**（8/8 agent）→ 确认转移增益矩阵真是"有帮助的经验"；**负区间 agent 依赖**（RAG 系/AWM/SimpleMem 降，Clin/MemRL/AutoSkill/SkillClaw 反升）。
- **最近的经历最有用（recency effect）**：agent 受"近期经验"的影响大于"累积经验"。
- **SEU 全场景降遗忘**：Table 2 中三 agent × 两数据集 × 两历史条件下 FGT 全部下降（BigCodeBench 上 HippoRAG-v2 降 16.84 pp、AWM 降 13.07 pp），且多数设置下 AP/FWT 提升（AWM 最大 +4.77 AP / +8.39 FWT）。**BWT 无一致趋势** → SEU 主要抑制新经验的干扰，而非加强后向巩固。
- **结论闭环**：评测发现（该过滤经验）→ 设计 SEU（过滤）→ 验证（确实降遗忘）——PATH-Bench 不只是评测，还是 harness 设计的"诊断 + 处方"工具。

## 5. 借鉴价值

### 对该领域的贡献
- **第一个支持"受控历史"评测的路径依赖 benchmark**：把传统终身学习的 FWT/BWT/FGT 搬到 LLM agent 情境，且用"单 probe 纵向追踪"高效回避重复全任务评估。
- **多模型 ICL 增益矩阵**是个低成本可复用的任务关系估计法（3 模型投票去噪）。
- 三大纠偏发现直接修正直觉：**外部经验不是越多越好、表示方式要匹配任务结构、强迁移 ≠ 强保留**——对任何做终身/自进化 harness 的人都重要。
- **SEU** 给出了一个轻量、可插拔的修复：用的时候过滤，而不是攒的时候筛选。

### 横向对比
与 [[Do_Self-Evolving_Agents_Forget_Capability_Degradation_and_Preservation_in_Lifelong_LLM_Agent_Adaptation|Do Self-Evolving Agents Forget]]（自进化 agent 的能力退化与保存）同题：那篇聚焦"自进化导致能力退化"的机制研究，本文提供**可控评测工具**去测量它。与 [[EvoAgentBench_Benchmarking_Agent_Self-Evolution_via_Ability_Transfer|EvoAgentBench]]（能力迁移评测）互补：EvoAgentBench 评"能力是否迁移"，PATH-Bench 评"迁移+保留沿路径怎么变"——多了遗忘维度和路径控制。方法论上与 [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]]（奖惩记忆陷阱）呼应：两边都提示"经验选择/效用"是自进化记忆的核心问题。

### 局限性
- 任务关系用 ICL 代理估计，"one-shot 演示的迁移"与"真正累积经验后的迁移"可能不等价（作者自己也注明）。
- 推理成本高：50 序列 × 5 runs × 120 任务级 × 8 agent，靠 DeepSeek-V4-Flash 撑，量表有限。
- SEU 的三个动作（preserve/abstract/ignore）依赖 LLM 判断，判断质量没有独立校验（与 [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|Blind Curator]] 的评委偏差问题同源）。
- 只测了 8 个 agent、2 个数据集，"任务结构决定表示偏好"这个发现需要更多域验证。

## 6. 与已有笔记的对比分析

### 同领域已有笔记（检索自 `20_Research/Papers/自进化智能体/` 与相关）
- [[Do_Self-Evolving_Agents_Forget_Capability_Degradation_and_Preservation_in_Lifelong_LLM_Agent_Adaptation|Do Self-Evolving Agents Forget]] — 自进化能力退化机制
- [[EvoAgentBench_Benchmarking_Agent_Self-Evolution_via_Ability_Transfer|EvoAgentBench]] — ability transfer 评测
- [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] — 记忆-奖励陷阱、记忆效用
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — episodic→procedural 进化评测

### 对比分析

| 对比维度 | 本文 PATH-Bench | Do Agents Forget | EvoAgentBench | RoMeRL |
|----------|----------------|------------------|---------------|--------|
| 核心问题 | 路径如何塑造迁移与保留 | 自进化是否导致能力退化 | 能力能否跨任务迁移 | 奖惩反馈是否误导记忆 |
| 评测/方法 | 受控序列 + FWT/BWT/FGT + SEU | 能力退化测量 | ability transfer 基准 | 降阶效用状态 |
| 遗忘维度 | ✅ 显式 FGT + path-transition | ✅ 核心主题 | 弱 | 隐含 |
| 产出 | 评测工具 + 三大经验规律 + 修复 harness | 机制洞见 | 评测框架 | 缓解方法 |
| 关系 | ⭐ 综合诊断工具 | 机制同题 | 迁移评测互补 | 记忆效用同源 |

### 位置定位
- **本文在领域中的位置**：评测基础设施的开创者（终身/自进化 agent 的"受控实验台"）——不是又一个自进化方法，而是给该领域提供"可控制的显微镜"。
- **与已有论文的演进关系**：`Do Agents Forget（症状报告）→ RoMeRL（缓解）+ PATH-Bench（测量 + SEU 缓解）`——从"发现问题"走向"可复现地测量 + 可插拔地修复"。与 EvoAgentBench/SkillEvolBench 一起构成"自进化能力评测三件套"：能力迁移（Evo）、技能进化（SkillEvol）、路径/遗忘（PATH）。
- **后续研究方向**：PATH-Bench 的关系矩阵能否被 [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]]/[[ERSkill_Evolving_for_Skill-Guided_Adaptive_Memory_Retrieval|ERSkill]] 的检索技能消费（"该检索正关联经验还是规避负关联经验"）？SEU 的 LLM 裁决换成 [[Learning_What_to_Remember_and_What_to_Internalize_in_LLM_Self-Evolution_via_Adaptive_Memory-Parameter_Coordination|COVE]] 的挥发性路由，"用的时候过滤"可以升级为"存的时候分流"。

## 我的评价

**8.5/10** — 把"路径依赖"这个终身学习的老概念第一次系统地装进 LLM agent 评测，三大经验规律（经验非越多越好、表示匹配结构、迁移≠保留）每一条都有实际设计含义；SEU 是难得的"评测直接产出修复工具"的闭环。多模型 ICL 关系矩阵是巧思，但对 judge/ICL 代理的依赖是固有局限。

## 相关论文
- [[Do_Self-Evolving_Agents_Forget_Capability_Degradation_and_Preservation_in_Lifelong_LLM_Agent_Adaptation|Do Self-Evolving Agents Forget]] — 同题：能力退化与保存机制
- [[EvoAgentBench_Benchmarking_Agent_Self-Evolution_via_Ability_Transfer|EvoAgentBench]] — 互补：ability transfer 评测
- [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] — 相关：记忆-奖励陷阱与效用
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 相关：技能进化评测
- [[ERSkill_Evolving_for_Skill-Guided_Adaptive_Memory_Retrieval|ERSkill]] — 相关：检索侧技能化（今日同批精读）

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2608.01149)
- [PDF](https://arxiv.org/pdf/2608.01149)