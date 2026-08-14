---
aliases:
  - Trace2Skill
  - Trace to Skill
  - 轨迹到技能
tags:
  - agent-skill
  - trace-to-skill
  - agent-memory
  - self-evolving-agent
updated: 2026-08-07
---

# Trace2Skill：从轨迹到可验证程序性技能的算法体系


相关总览：
- [[Agent自进化]]
- [[Agent-Skill-能力]]
- [[20_Research/Papers/智能体记忆/Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries/Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries|Dynamic Agent Skills]]
- [[10_Daily/2026-08-07论文推荐|2026-08-07 论文推荐]]

## 快速结论
**Trace2Skill 要解决的问题很简单：agent 做任务会留下很多执行轨迹，系统要从这些轨迹里提炼出下次还能用的技能。**

定义：
> trace2skill 的关注点，从「把轨迹总结成文本」变成「从执行证据中学习可验证的程序性技能」。方法上可以按七类看：蒸馏、编译、修订、验证、多源扩展、检索组合、长期治理。真正难点不是写出 skill，而是证明它可迁移、可准入、可组合、可维护。

当前最重要的判断：
1. **trace 只是证据，不是 skill**。trace 记录的是「这次怎么做」；skill 要回答「下次遇到同类任务怎么做」。
2. **单条成功轨迹价值有限**。只看一条轨迹，很容易把任务细节、偶然路径、工具返回格式误当成通用能力。
3. **skill 的关键在边界**。一个 skill 如果说不清触发条件、禁忌条件和验证条件，很容易误调用。
4. **验证比生成更重要**。现在 LLM 已经能写出很多看似合理的 skill；难的是证明这些 skill 真能提高未来任务表现。
5. **skill Bank 需要治理**。skill 越积越多，会出现冗余、冲突、过期、误检索和安全泄露。
6. **Trace2Skill 正在变成 Evidence2Skill**。除了Trace也从外部知识、网页指南、视频、代码库、多模态资源、memory 和 policy rollout 里学 skill。
7. **这轮新补进来的高质量近邻**：`AutoSkill / Ctx2Skill / PMD / SkillRise / D2Skill / UCOB / SkillHone / SkillReducer / SigLeak / SciToolAgent-Evo`，分别补上了经验→技能、无反馈上下文→技能、训练期内化、跨任务技能整理、双粒度技能库、双向自蒸馏、持续维护、压缩瘦身和反向泄露这几条缺口。

## 1. 问题定义

学习任务：

```text
Input:
  D = {trajectory, observation, action, thought, tool call, feedback, outcome}

Learn:
  S = {trigger, procedure, constraint, verifier, recovery, provenance, lifecycle_state}

Objective:
  S improves future task performance under distribution shift,
  while remaining callable, auditable, testable, and maintainable.
```

这几个概念要对齐：

| 概念                          | 解释                                        |
| --------------------------- | ----------------------------------------- |
| trace / trajectory          | agent 这一次执行的全过程。里面有动作、观察、工具调用、失败、反馈和最终结果。 |
| lesson / patch/ policy      | 从某条轨迹里提出来的局部经验。它可能有用，但还没有证明可迁移。           |
| candidate skill             | 候选技能。它已经被抽象成过程，但还没有通过准入。                  |
| admitted skill/active skill | 已入库技能。它通过了验证，可以被未来任务检索和调用。                |
| skill library/ skill bank   | 技能库。不是简单文件夹，而是一套检索、组合、验证、版本、修订和退役机制。      |

标准可部署的 skill 至少要有 7 个字段：

| 字段                  | 要回答的问题                         |
| ------------------- | ------------------------------ |
| trigger             | 什么时候应该调用它？                     |
| procedure/sop       | 具体怎么做？                         |
| boundary            | 什么时候不该用？                       |
| verifier            | 怎么判断成功或失败？                     |
| recovery            | 失败后怎么重试、回滚或降级？                 |
| provenance/evidence | 它来自哪些 trace、resource 或 memory？ |
| lifecycle           | 它是试用、激活、过期，还是已退役？              |

## 2. 统一 Pipeline

trace2skill这条线可以简化成下面统一的pipeline：

```text
Evidence Collection
  -> Evidence Normalization
  -> Segment / Subgoal / Dependency Extraction
  -> Skill Candidate Generation
  -> Skill Representation / Compilation
  -> Verification / Replay / Reconstruction
  -> Library Admission
  -> Retrieval / Composition
  -> Revision / Pruning / Retirement
  -> Optional Policy Internalization
```

| 环节                      | 直白问题                 | 代表论文                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ----------------------- | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Evidence Collection     | 从哪里拿证据？              | [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills\|Trace2Skill]], [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills\|SkillDisCo]], [[20_Research/Papers/智能体记忆/Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents\|Anything2Skill]], [[20_Research/Papers/智能体记忆/RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources\|RESOURCE2SKILL]] |
| Extraction              | 轨迹里哪些部分真的可迁移？        | SkillDisCo, EvoSOP, TraceCompiler, W2S                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Candidate Generation    | 怎么生成候选 skill？        | Trace2Skill, MIND-Skill, SkillRevise, CODESKILL                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| Representation          | skill 最后长什么样？        | Voyager, SkillDisCo, TraceCompiler, W2S, Anything2Skill                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Verification            | 怎么证明它不是幻觉经验？         | MIND-Skill, Evidence Over Plans / SPARK, Skill Coverage, SkillEvolBench, EvoClawBench                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Admission / Maintenance | 什么能入库，什么要合并或退休？      | EvoSOP, Skill-Pro, Skill-α, Library Drift, Blind Curator                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Retrieval / Composition | 下次任务怎么找它、组合它？        | Voyager, RESOURCE2SKILL, Anything2Skill, SPyCE                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Policy Internalization  | skill 只放库里，还是进入模型策略？ | SIRI, SEED, SPyCE, MSCE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |

## 3. Skill 到底长什么样

不同 paper 说的 skill 不是同一种东西。先分清表示，后面的方法差异才好理解。

| skill 表示                    | 代表方向                                                                                                                                                                                                                                                             | 好处                 | 风险                  |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------ | ------------------- |
| 文本 lesson / rule            | Reflexion, ExpeL, Inducing Reasoning Primitives                                                                                                                                                                                                                  | 最便宜，直接塞进 prompt    | 很难知道什么时候该用，验证弱      |
| `SKILL.md` / SOP            | [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills\|Trace2Skill]], [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP\|EvoSOP]]                                                         | 人能读，agent 也能调用     | 仍依赖 LLM 自己解释，执行不够稳定 |
| 代码 skill                    | [[Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models\|Voyager]], [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills\|SkillDisCo]], ASPIRE                                                           | 可执行、可测试            | 容易绑死在某个环境或工具上       |
| workflow / dependency graph | [[20_Research/Papers/AgentSkill/TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows\|TraceCompiler]], [[20_Research/Papers/智能体记忆/Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition\|W2S]], WML                | 结构清楚，可局部修复         | 依赖抽取难，构造成本高         |
| skill contract / SkillBank  | [[20_Research/Papers/智能体记忆/Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents\|Anything2Skill]], [[20_Research/Papers/智能体记忆/RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources\|RESOURCE2SKILL]] | 把调用条件、约束、输出规格写清楚   | 入库、版本和证据管理复杂        |
| Skill-MDP / policy skill    | [[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO\|Skill-Pro]], MSCE, SPyCE                                                                                                                                              | 更像算法对象，可学习选择和保留    | 训练和评估成本高            |
| 多模态 skill                   | RESOURCE2SKILL, MMSkills, MMG2Skill, Skill-3D                                                                                                                                                                                                                    | 能带视觉状态、关键帧、代码和文本证据 | 多模态对齐、检索、验证都更难      |

## 4. 主流算法路线

### 4.1 Distillation：从轨迹蒸馏程序性知识

核心问题：从成功/失败执行中抽出未来可复用的做法，而不是复述日志。下面先放最贴近「轨迹→程序性知识」的核心样本；更偏训练侧、权重蒸馏或多模型对比的近邻工作，单独放在后面补齐。

**[[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]]**
- 不切轨迹；每条完整轨迹产出一条 patch，再层级合并成 `SKILL.md`。
- 成功轨迹和失败轨迹分开处理；失败分析员需要验证失败机制，不能解释因果则排除。
- 记住：它把 trace2skill 定义为 `trace -> patch -> skill`，不是简单 segment mining。
- 局限：验证仍偏 LLM/格式护栏，缺少强环境准入。
**算法示意图**
![[截屏2026-08-07 16.08.43 1.png]]

**[[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]**
- 将程序性技能定义为可参数化控制流子图（PFSM subgraph）。
- 五阶段：轨迹规范化 -> 子目标操作抽取 -> 跨轨迹合并 -> skill spec -> 代码合成与验证。
- 记住：收益来自跨轨迹共享结构，而不是单条轨迹总结。
- 典型结论：去掉跨轨迹合并后，技能数量膨胀且任务成功率显著下降。
![[2606.26669_fig2_pipeline.png|900]]

**[[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]**
- 轨迹中的原子动作序列 -> 标准作业流程（SOP）高阶工具。---》 （这里面涉及到约束prompt--不是让LLM自由发挥）
- Constructor / Merger / Evaluator / Reviewer 形成闭环。----》 新旧skill同时保存，测试后方可放行。
- 记住：Reviewer 剪枝非常关键，skill 管理不弱于 skill 生成。---》
![[initialization_overview_page1.png|600]]

**[[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|Inducing Reasoning Primitives from Agent Traces]]**
- 只抽成功 ReAct 轨迹里的 `Thought`，聚类成类型化推理原语。
- 记住：thought trace 也可能包含可复用策略。
- 局限是无强验证，容易把系统性偏差写成规则。
![[2606.02994_fig1_walkthrough.png|900]]

**补充样本：把蒸馏主线再铺厚一层**

**[[20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]]**：
- 用 induction + deduction 闭环和重构 / 结果 / rubric 三重损失，给 trace→skill 加上质量约束。
- 确保构造的skill质量可靠
-![[20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction/images/overview.png|800]]

**[[20_Research/Papers/智能体记忆/Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|SEED]]**：
- 把完成轨迹转成事后 skill，再把 skill 改进蒸馏回策略模型，属于训练侧的 on-policy distillation。
- 先微调策略去分析完成轨迹、生成捕获可复用工作流/关键观察/避错规则的自然语言技能
- RL 期间，当前策略既收集轨迹、也充当从轨迹提取 hindsight 技能的**分析器**
![[20_Research/Papers/智能体记忆/Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning/images/x3.png|800]]


- **[[20_Research/Papers/智能体记忆/PMD_Procedural_Memory_Distillation|PMD]]**：从 rollout 提炼三层抽象（原始轨迹 / 自反思策略与教训 / 跨问题复现的行为模式）后蒸馏进权重，产物是参数而不是可调用 skill。
- **[[20_Research/Papers/智能体记忆/AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution|AutoSkill]]**：从多轮对话/交互轨迹抽显式 `SKILL.md`，用检索式 add/merge/discard 把重复经验变成可版本化技能。
- **[[20_Research/Papers/智能体记忆/Ctx2Skill_From_Context_to_Skills|Ctx2Skill]]**：从无人工反馈的复杂上下文里 self-play 自举技能，用 cross-time replay 防止对抗崩溃和过特化。
- **MemCollab: Cross-Model Memory Collaboration via Contrastive Trajectory Distillation**：对比不同 backbone 在同一任务上的 reasoning trajectory，蒸馏出更跨模型可迁移的抽象约束。

**[[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]]**
- 虽然放在 4.4 更自然，但它本质上也是从经验中学习可复用技能，只是把蒸馏、验证和维护做成了非参数化 PPO 式闭环。

**这一层的分岔其实很清楚**
- **轨迹 → 显式技能**：Trace2Skill / SkillDisCo / EvoSOP / MIND-Skill / Skill-α
- **轨迹 → 训练信号或权重**：H²SD / SEED / PMD
- **多轨迹 / 多模型对比蒸馏**：MemCollab
- **轨迹 → 可执行原语**：Inducing Reasoning Primitives / Skill-Pro

### 4.2 Compilation：把证据编译成可执行结构

核心问题：不要只把 skill 写成一段提示词，而是尽量做成可执行、可审计、可局部修复的结构。

**[[20_Research/Papers/AgentSkill/TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows|TraceCompiler]]**
- 把重复轨迹重用重铸为编译问题。
- 核心原则：observed adjacency does not imply dependency。相邻调用不等于真实依赖。
- 只有消费者参数能唯一归因到生产者输出时，才承认 hard dependency。
- 记住：能确定的依赖才编译，不能确定就拒绝，目标是减少运行时 LLM 决策。

**[[20_Research/Papers/智能体记忆/Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|Workflow-to-Skill / W2S]]**
- 明确提出 trace2skill 不是摘要，而是可执行运行时规格重建。
- RWSA / WSA：Routing + Workflow + Semantics + Attachments。
- Workflow 管执行结构；Semantics 管节点语义与决策标准；Attachments 管工具、验证、审批、回滚、状态和输出契约。
- 记住：它把 skill 做成 runtime spec，重点是边界、约束和执行契约。

**Workflow-Localized Mechanism Learning / WML**
- 关注结构化 skill 的局部失败定位。
- 用 Node-Mechanism Attribution 找到失败节点和机制原因，再做局部修复和第三方 skill 知识复用。
- 记住：不是整条 skill 重写，而是定位失败节点后局部修。

### 4.3 External / Resource to Skill：从外部资料学 skill

核心问题：agent 自己的 trace 不一定够。外部文档、教程、代码、视频和 guide 也有大量程序性知识。

**[[20_Research/Papers/智能体记忆/Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]]**
- 把 RAG 中零散的声明性证据编译成可复用、可检索、可执行的 skill。
- 管线：knowledge records -> evidence windows -> plan-and-expand extraction -> structured skill contract -> SkillBank。
- skill contract 包含调用条件、禁忌、动作、workflow steps、约束、输出规格、证据和置信度。
- 记住：它把 RAG 从「查资料」推进到「把资料编译成可调用技能」。

**[[20_Research/Papers/智能体记忆/RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources|RESOURCE2SKILL]]**
- 从教程视频、代码仓库、文章和参考制品中蒸馏 executable skills。
- 用分层多模态 Skill Wiki 组织 skill：结构化文本、代码、视觉示例、metadata、provenance。
- 覆盖不足时可在线获取新 skill。
- 记住：它把 skill 输入源从 agent trace 扩展到人类创建的多模态资源。

**MMG2Skill / MMSkills / Skill-3D**
- MMG2Skill：把 in-the-wild guide 转成 agent-executable skill。
- MMSkills：把视觉 agent 的 skill 表示扩展为文本流程、状态卡和多视角关键帧。
- Skill-3D：面向 3D 空间推理的 scene-aware skill 演化。
- 共同趋势：多模态场景下，skill 必须携带状态识别、视觉证据和进度判断，不只是文字步骤。

**[[20_Research/Papers/自进化智能体/SciToolAgent-Evo_An_Ontology-Aware_Self-Evolving_Agent_for_Open-World_Scientific_Tool_Acquisition|SciToolAgent-Evo]]**
- 在开放世界科学工具场景里，用对比轨迹蒸馏技能与经验，再靠 LinUCB 门控决定何时探索新工具。
- 记住：工具获取不是静态检索清单，而是要能在线补全本体并接入图谱。

### 4.4 Revision / Evolution：学习如何编辑 skill

核心问题：skill 不是一次性生成物。它要不断创建、修改、合并、剪枝和退役。

**[[20_Research/Papers/智能体记忆/SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]]**
- 解决冷启动：已有初始 skill 但质量不够时，用执行 trace 诊断缺陷并修订。
- 流程：执行证据诊断 -> 检索修复原则 -> execution-anchored edit -> 重新执行候选。
- 与 Trace2Skill 互补：先把初始 skill 修到可用，再在积累轨迹后规模化蒸馏。

**[[20_Research/Papers/AgentSkill/Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]]**
- 把 skill 生成建模为顺序编辑问题。
- 动作空间包括 Create / Update / Merge / Prune / Noop。
- rollback reward：在同一锚定查询上比较原 skill 和编辑后 skill 的下游执行差异。
- 记住：它把 skill library 维护变成一个可学习的编辑策略问题。

**[[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]]**
- 把 skill 形式化为 Skill-MDP：激活条件、执行流程、终止条件。
- Non-Parametric PPO：语义梯度生成候选，PPO Gate 做准入，score-based maintenance 做保留。
- 关键洞见：gate 和 score maintenance 决定长期收益能否留下。

**CODESKILL**
- 面向 coding agent，将技能提取、演化和维护建模为可学习的管理策略。
- 记住：在 coding agent 场景里，问题不只是抽 skill，而是学会选择、抽象和维护技能。

### 4.5 Verification / Benchmark：证明 skill 真有用

核心问题：看起来像 skill，不等于真有用；任务成功，也不等于 skill 被正确使用。

**[[20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]]**
- induction agent 生成技能，deduction agent 只凭技能重构源轨迹。
- 三类损失：outcome / reconstruction / rubric。
- 记住：用「能否重构轨迹」检查 skill 是否漏掉关键步骤。

**[[20_Research/Papers/智能体记忆/Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans / SPARK]]**
- 指出技能蒸馏的时序瓶颈：稳健 skill 应从后验环境交互中蒸馏，而不是从先验计划或偏好日志中蒸馏。
- PDI（Posterior Distillation Index）衡量 skill 是否被任务-环境证据接地。
- 记住：后验环境证据比先验计划更可靠。

**Skill Coverage**
- 把自然语言 skill 指令转化为可检查的行为约束，衡量测试是否充分覆盖 skill 的关键部分。
- 记住：它回答「测试到底覆盖了 skill 的哪些行为」。

**[[20_Research/Papers/智能体记忆/SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]**
- 诊断 benchmark，区分 episodic experience reuse 和 reusable procedural skill formation。
- 关键结论偏冷：当前 agent 只能局部适应，不能稳定形成可冻结部署的 skill；原始轨迹有时比蒸馏 skill 更有效。
- 记住：不要把「复用经验」误当成「形成技能」。

**[[20_Research/Papers/智能体记忆/EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]]**
- 测 agent 能否从 own runs 生成可复用 skill，并在新鲜二轮执行中改善结果。
- 对比 direct、PreSkill、PostSkill 三种模式，并显式考虑 authoring overhead。
- 记住：agent 自己写 skill 不一定单调提升，有时成本更高、效果更差。

### 4.6 Memory / Policy Co-evolution：从经验库到策略内化

核心问题：skill 不一定只放在外部库里。它也可以从 memory 中提拔，或者被 policy 吸收。

**[[20_Research/Papers/AgentSkill/MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]]**
- 把记忆构造操作本身变成 skill：Insert / Update / Delete / Skip。
- controller 选技能，executor 更新记忆，designer 从 hard cases 进化技能库。
- 记住：记忆怎么写、怎么改、怎么删，也可以技能化。

**[[20_Research/Papers/自进化智能体/SkillRise_Agentic_Reinforcement_Learning_for_Cross-Task_Skill_Evolution|SkillRise]]**
- 让同一策略在相关任务序列里交替做任务求解和技能文档整理，技能文档是跨任务的唯一信息通道。
- 记住：性能会随相关任务序列变长而继续提升，说明学到的是可迁移技能而不是重复采样收益。

**[[20_Research/Papers/智能体记忆/D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]]**
- 用任务技能 + 步骤技能的双粒度技能库，在同一策略下比较 baseline rollout 和 skill rollout 的性能差，给技能算 hindsight 效用。
- 记住：基线对照 rollout 的性能差就是技能效用，动态维护比单纯抽 skill 更关键。

**[[20_Research/Papers/智能体记忆/UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]]**
- 把技能条件视图和无技能视图都当候选教师，在同一任务与 anchor state 上比较 return-to-go，让局部回报更高的一方教另一方。
- 记住：技能不是天然的好老师，某些状态下它会误导策略。

**[[20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]**
- 主张 skill 应从受治理的 memory 中提拔，而不是直接从噪声 trace 中蒸馏。
- 三层：L1 trace memory -> L2 policy memory -> L3 environmental cognition。
- L2 policy 满足证据支撑、正收益、近期稳定后，才结晶为 callable skill。

**[[20_Research/Papers/智能体记忆/SPyCE_Skill-Policy_Co-evolution_for_Multimodal_Agents|SPyCE]]**
- 多模态 agent 中的 skill-policy co-evolution。
- 关键补充：不是只在测试时检索 skill，而是让 policy 在 RL 训练期吸收 skill。
- 与 MSCE 互补：MSCE 强调 memory->skill 治理，SPyCE 强调 skill->policy 吸收闭环。

**SIRI / SEED**
- SIRI：让 LLM agent 自我发现、验证并内化 intrinsic skills，减少推理期外部技能库依赖。
- SEED：把完成轨迹转化为事后 skill，并把 skill 带来的行为改进蒸馏成 token 级监督信号。
- 共同趋势：skill library 和参数化 policy 不是二选一。skill 可以先外化，再被 policy 吸收。

### 4.7 Library Governance：skill 库治理

核心问题：skill 一旦进入库，就会带来检索污染、过期、冗余、误注入、漂移和泄露风险。

**[[20_Research/Papers/自进化智能体/Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries|Library Drift]]**
- 定义 library drift：技能库增长但缺少生命周期管理，导致检索退化、误注入、性能停滞或跌破 no-skill baseline。
- Ratchet 配方：outcome-driven retirement + bounded active-cap + meta-skill authoring prior。
- 记住：技能库不是越大越好，必须能退役旧 skill。

**[[20_Research/Papers/自进化智能体/The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]]**
- 追问 Ratchet 的奖励假设：如果 judge 看不见失败，退休机制会怎样？
- false-pass bias 会让 Curator 失明，贡献退休机制失效。
- 记住：治理系统依赖的 judge 也会偏，准入和退役信号本身要被审计。

**[[20_Research/Papers/自进化智能体/SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]]**
- 用持久决策历史把诊断、修订、证据、结果串起来，后续 agent 不只继承当前 skill，还继承为什么这么改。
- 记住：skill 改完之后，历史比 diff 更重要。

**[[20_Research/Papers/智能体记忆/RedAct_Redacting_Agent_Capability_Traces_for_Procedural_Skill_Protection|RedAct]]**
- 研究 agent capability traces 中的程序性技能泄露。
- 记住：trace 不是普通日志，它可能泄露可复用策略、阈值、工具链和恢复逻辑。

**[[20_Research/Papers/自进化智能体/SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories|SigLeak]]**
- 从黑盒执行轨迹里逆向推断专有技能，把技能签名当成一种行为侧信道。
- 记住：trace 也能反向泄露 skill，防御不能只挡文本层。

### 4.8 Retrieval / Composition / Scaling：库建好之后怎么用

核心问题：skill 不是写进库就结束了。真正难的是怎么找到对的 skill、怎么把多个 skill 组合起来、怎么在上下文预算里压缩执行、以及怎么让库持续扩张而不坏掉。

**[[20_Research/Papers/智能体记忆/SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents|SkillTrace]]**
- 把检索问题写成查询-技能图上的可执行子图搜索，而不是独立 top-k 打分。
- 三层结构：层次查询树 + 二部匹配 + 个性化 PageRank。
- 记住：组合检索要找的是能一起执行的技能子图，不是互相无关的高分技能。

**[[20_Research/Papers/智能体记忆/SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]]**
- 解决 skill 库怎么规模化建起来。
- 重点不是单个 skill 怎么写，而是怎么做来源接地、质量门控和端到端多源入库。
- 记住：库要先大起来，但前提是每个 skill 都能追溯到可靠来源。

**[[20_Research/Papers/智能体记忆/SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]]**
- 解决检索后怎么压缩上下文。
- 用节级图做契约保持压缩，目标是在更小预算里保住依赖闭包和 verifier 可达性。
- 记住：检索对了不代表能执行，压缩如果破坏依赖，skill 还是会失效。

**[[20_Research/Papers/智能体记忆/Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]]**
- 解决模型知识边界外的技能获取问题。
- 先识别能力缺口，再外部搜索，再把结果蒸馏成 skill，并用 rubric RL 优化何时搜、怎么搜、怎么造 skill。
- 记住：有些 skill 不是从 trace 里长出来的，而是要先去外面找回来。

**[[20_Research/Papers/智能体记忆/Learning_Globally_Reusable_Skills_for_Coding_Agents|Learning Globally Reusable Skills (GSE)]]**
- 解决 skill 库长期演化问题。
- 核心是 Skill Relation Graph：skill 不是孤立文件，改一个会影响一片。
- 记住：技能库的维护对象不是单个 skill，而是 skill 之间的关系网。

**[[20_Research/Papers/智能体记忆/SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]]**
- 把技能当软件工件做去膨胀：先压路由描述，再用 taxonomy + progressive disclosure 把 body 拆成核心规则和按需加载部分。
- 记住：少而精的技能，往往比塞满上下文的长技能更能保性能。

### 4.9 Adjacent Self-Evolution / Harness / Meta-Skill Papers

这组不是纯 trace2skill 主线，但在日报里反复出现，而且和 skill 生成、验证、维护的边界很近，值得后续精读排队。

- [[20_Research/Papers/智能体记忆/Skill_Self-Play_Pushing_the_Frontier_of_LLM_Capability_with_Co-Evolving_Skills|Skill Self-Play]] 和 [[20_Research/Papers/自进化智能体/SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis|SkillMentor]]：一个把 skill 当作训练时中间层来共演化，一个把盲点诊断本身变成可学习能力。
- [[20_Research/Papers/自进化智能体/Knowledge-Centric_Self-Improvement|Knowledge-Centric Self-Improvement]]、[[20_Research/Papers/自进化智能体/Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]]、[[20_Research/Papers/Harness自进化/HarnessCompass_Guiding_Automatic_Harness_Evolution_toward_Generalizable_and_Effective_Agent_Harnesses|HarnessCompass]]、[[20_Research/Papers/Harness自进化/Don't_Blame_the_Large_Language_Model_How_Agent_Harness_Evolution_Shapes_Coding_Agent_Quality|Don't Blame the LLM]]：都在说一个事，持续改进对象不一定是 agent 本体，也可以是 knowledge / harness / execution scaffold。
- [[20_Research/Papers/自进化智能体/Who_Grades_the_Grader_Co-Evolving_Evaluation_Metrics_and_Skills_for_Self-Improving_LLM_Agents|Who Grades the Grader?]]、[[20_Research/Papers/AgentSkill/From_Agent_Failures_to_Text_Policies_RulePI|RulePI]]、[[20_Research/Papers/智能体记忆/GovMem_When_Not_to_Write_Memory|GovMem]]、[[20_Research/Papers/自进化智能体/Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]]：把 verifier / judge / promotion rules 作为一等对象，不然 skill 库会被坏候选污染。
- [[Teaching_LLMs_to_Self-Evolve_Cultivating_Core_Meta-Skills_with_Reinforcement_Learning|MetaEvolve / Teaching LLMs to Self-Evolve]]、[[20_Research/Papers/自进化智能体/KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]]：偏元技能训练和 memory-skill 共演化，方向更训练侧，但和长期 skill growth 关系很近。

## 5. 今天两轮 paper 怎么放进体系

这 20 篇不是同一类工作。最清楚的读法是：先看它解决流水线哪一段，再看它给了什么算法动作。

| # | Paper | 放在哪一层 | 一句话读法 |
|---|---|---|---|
| 1 | [[20_Research/Papers/智能体记忆/SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills\|SkillEvolBench]] | 验证 / benchmark | 问「episodic experience 是否真的变成 procedural skill」，结论是当前 agent 还不稳定。 |
| 2 | [[20_Research/Papers/智能体记忆/Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents\|Anything2Skill]] | 外部知识 -> skill | 把 RAG 检索到的零散知识编译成可调用的 SkillBank。 |
| 3 | Unsupervised Skill Discovery / DataCOPE | 轨迹发现 | 在没有人工标注的情况下，从数据分析 agent 的探索轨迹里找可复用技能。 |
| 4 | [[20_Research/Papers/智能体记忆/ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] | 机器人 skill 发现 | 机器人自主探索、诊断失败、改写控制程序，并把成功程序沉淀成技能库。 |
| 5 | Skill Coverage | 验证 / 测试充分性 | 不只看任务成败，还检查 skill 的关键行为有没有被真正执行和测试到。 |
| 6 | [[20_Research/Papers/智能体记忆/RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources\|RESOURCE2SKILL]] | 多模态资源 -> skill | 从教程视频、代码库、文章等人类资源中抽 executable skill。 |
| 7 | [[20_Research/Papers/智能体记忆/EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs\|EvoClawBench]] | own runs benchmark | 专门测 agent 能不能从自己的运行中写出下轮真的有用的 skill。 |
| 8 | MMSkills | 多模态 skill 表示 | 视觉 agent 的 skill 不能只有文字步骤，还要有状态卡、关键帧和视觉进度判断。 |
| 9 | MMG2Skill | guide -> skill | 把网上噪声很大的多模态操作指南转成 agent 可执行、可迭代的技能。 |
| 10 | [[20_Research/Papers/智能体记忆/RedAct_Redacting_Agent_Capability_Traces_for_Procedural_Skill_Protection\|RedAct]] | 安全 / trace 脱敏 | trace 可能泄露程序性能力，公开日志前要隐藏关键策略细节。 |
| 11 | SIRI | skill 内化 | agent 先发现和验证 intrinsic skills，再通过 RL 把它们内化到模型策略中。 |
| 12 | COMFYCLAW | workflow skill 演化 | 面向图像生成工作流，把常用节点图和修复经验沉淀成可复用 skill harness。 |
| 13 | [[20_Research/Papers/智能体记忆/SPyCE_Skill-Policy_Co-evolution_for_Multimodal_Agents\|SPyCE]] | skill-policy 共演化 | 从多模态 rollout 中抽层级技能，同时让 policy 在训练中吸收这些技能。 |
| 14 | SEED | on-policy distillation | 把完成轨迹变成事后 skill，再把 skill 带来的改进转成 token 级监督。 |
| 15 | WML | 局部修复 / 知识复用 | 找到 workflow 里失败的节点和机制原因，只修坏掉的局部。 |
| 16 | [[20_Research/Papers/智能体记忆/SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision\|SkillRevise]] | trace-conditioned revision | 初始 skill 不好时，用执行轨迹诊断问题、修改 skill、再执行验证。 |
| 17 | [[20_Research/Papers/智能体记忆/Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation\|Evidence Over Plans / SPARK]] | 环境证据验证 | 强调 skill 应从后验环境轨迹蒸馏，而不是只信先验 plan。 |
| 18 | CODESKILL | coding agent skill 管理 | 把 coding agent 的技能抽取、选择、抽象、维护做成可学习策略。 |
| 19 | [[20_Research/Papers/智能体记忆/Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition\|Workflow-to-Skill / W2S]] | workflow 编译 | 从异构交互证据中重建 Routing、Workflow、Semantics、Attachments。 |
| 20 | Skill-3D | 3D scene-aware skill | 面向 3D 空间推理，让 agent 根据场景类型选择和演化工具使用技能。 |

这张表的核心结论：
- 如果关心 **trace 到 skill 的主线**，先看 SkillEvolBench、EvoClawBench、SkillRevise、SPARK、W2S。
- 如果关心 **skill 表示怎么做得更强**，看 W2S、Anything2Skill、RESOURCE2SKILL、MMSkills。
- 如果关心 **长期自进化**，看 SIRI、SEED、SPyCE、CODESKILL、Library Drift。
- 如果关心 **安全和治理**，看 RedAct、Skill Coverage、Blind Curator。

### 5.2 第二轮深挖 5 篇

这 5 篇补的是首轮没讲透的「库建好之后怎么用」。

| # | Paper | 放在哪一层 | 一句话读法 |
|---|---|---|---|
| 1 | [[20_Research/Papers/智能体记忆/SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents\|SkillTrace]] | 检索 / 组合 | 把 skill 检索从 top-k 打分改成可执行子图搜索。 |
| 2 | [[20_Research/Papers/智能体记忆/SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents\|SkillCenter]] | 建库 / 接地 | 把 skill 库做大，同时保证来源可追溯。 |
| 3 | [[20_Research/Papers/智能体记忆/SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries\|SkillZip]] | 压缩 / 执行 | 检索后保住依赖和契约，再把上下文压到最小。 |
| 4 | [[20_Research/Papers/智能体记忆/Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning\|Search2Skill]] | 越界获取 | 模型不会的 skill，先去外部搜，再蒸馏回来。 |
| 5 | [[20_Research/Papers/智能体记忆/Learning_Globally_Reusable_Skills_for_Coding_Agents\|Learning Globally Reusable Skills (GSE)]] | 全局演化 | 技能库是关系网，改一个 skill 不能只看这一条。 |

### 5.3 第三轮新增筛选 10 篇

| # | Paper | 放在哪一层 | 一句话读法 |
|---|---|---|---|
| 1 | [[20_Research/Papers/智能体记忆/AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution\|AutoSkill]] | 经验→skill | 把交互经验沉淀成可版本化的 `SKILL.md`。 |
| 2 | [[20_Research/Papers/智能体记忆/Ctx2Skill_From_Context_to_Skills\|Ctx2Skill]] | 上下文→skill | 在无外部反馈的复杂上下文里用 self-play 自举技能。 |
| 3 | [[20_Research/Papers/智能体记忆/PMD_Procedural_Memory_Distillation\|PMD]] | 训练内化 | 把跨 episode 程序性记忆蒸馏进权重。 |
| 4 | [[20_Research/Papers/自进化智能体/SkillRise_Agentic_Reinforcement_Learning_for_Cross-Task_Skill_Evolution\|SkillRise]] | 跨任务技能进化 | 在任务序列里交替求解和整理技能文档。 |
| 5 | [[20_Research/Papers/智能体记忆/D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL\|D2Skill]] | 双粒度技能库 | 用任务/步骤两级技能和配对 rollout 测效用。 |
| 6 | [[20_Research/Papers/智能体记忆/UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation\|UCOB]] | 双向蒸馏 | 技能条件和无技能视图都可能当老师。 |
| 7 | [[20_Research/Papers/自进化智能体/SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History\|SkillHone]] | 持续维护 | 把修订理由、证据和结果一起长期保存。 |
| 8 | [[20_Research/Papers/智能体记忆/SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency\|SkillReducer]] | 压缩 / 执行 | 把技能内容做去膨胀和渐进披露。 |
| 9 | [[20_Research/Papers/自进化智能体/SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories\|SigLeak]] | 安全 / 反向推断 | 从轨迹里反推专有技能的行为签名。 |
| 10 | [[20_Research/Papers/自进化智能体/SciToolAgent-Evo_An_Ontology-Aware_Self-Evolving_Agent_for_Open-World_Scientific_Tool_Acquisition\|SciToolAgent-Evo]] | 工具获取 / 本体补全 | 通过对比轨迹蒸馏和 bandit 门控，在开放世界里补新工具。 |

合起来看，这三轮材料已经把技能生命周期补成了完整闭环：

```text
形成（W2S / SkillDisCo / AutoSkill / Ctx2Skill）
  -> 获取（Search2Skill / SciToolAgent-Evo）
  -> 建库（SkillCenter）
  -> 检索组合（SkillTrace）
  -> 压缩执行（SkillZip / SkillReducer）
  -> 内化（PMD / D2Skill / UCOB / SkillRise）
  -> 演化（GSE / SkillHone）
```

## 6. 算法难点

### 6.1 可迁移结构识别
trace 里有大量偶然字段：具体网页、文件名、用户偏好、任务实例、工具返回格式。算法要识别的是跨任务稳定的因果结构。

常见解法：
- Trace2Skill：独立 patch 中反复出现的编辑更可信。
- SkillDisCo：跨轨迹共享 PFSM 子图才形成 skill。
- TraceCompiler：参数消费者能唯一归因到生产者输出，才承认依赖。
- Anything2Skill：用 taxonomy / skill-tree prior 约束候选。

### 6.2 Credit Assignment
要证明收益来自 skill，而不是更强模型、更简单任务或偶然提示。

常见解法：
- MIND-Skill：只凭 skill 重构轨迹，偏差归因到 skill。
- Skill-α：同一锚定查询上做 rollback 对比。
- SPARK：用环境验证轨迹计算 PDI。
- SkillEvolBench：冻结 skill 后再测调用、鲁棒和组合任务。
- EvoClawBench：PostSkill 后进行新鲜二轮执行，并考虑 authoring overhead。

### 6.3 Skill Boundary
很多失败来自 skill 边界不清：该用时不用，不该用时误调用。

因此更现代的 skill 表示都在补边界字段：
- trigger / invocation condition
- contraindication
- precondition / postcondition
- output contract
- verifier
- recovery / rollback
- provenance

### 6.4 Library Drift
skill 库增长后会出现冗余、冲突、过期和误检索。

治理动作包括：
- Add / Refine / Merge / Split
- Prune / Retire / Archive
- Rewrite / Rerank
- Compose / Distill
- active-cap / probation / versioning

## 7. 阅读顺序

如果只想快速读懂今天这批 paper，顺序可以更简单：

### 先看主线
1. [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]]
2. [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]
3. [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]
4. [[20_Research/Papers/智能体记忆/Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|W2S]]

### 再看验证
1. [[20_Research/Papers/智能体记忆/Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans / SPARK]]
2. [[20_Research/Papers/智能体记忆/SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]
3. [[20_Research/Papers/智能体记忆/EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]]
4. Skill Coverage
5. [[20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]]

### 再看扩展
1. [[20_Research/Papers/智能体记忆/Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]]
2. [[20_Research/Papers/智能体记忆/RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources|RESOURCE2SKILL]]
3. MMG2Skill
4. MMSkills
5. Skill-3D
6. CODESKILL
7. ASPIRE
8. COMFYCLAW

### 再看检索 / 组合 / 建库
1. [[20_Research/Papers/智能体记忆/SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents|SkillTrace]]
2. [[20_Research/Papers/智能体记忆/SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]]
3. [[20_Research/Papers/智能体记忆/SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]]
4. [[20_Research/Papers/智能体记忆/Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]]
5. [[20_Research/Papers/智能体记忆/Learning_Globally_Reusable_Skills_for_Coding_Agents|Learning Globally Reusable Skills (GSE)]]

### 最后看长期演化和治理
1. [[20_Research/Papers/智能体记忆/SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]]
2. [[20_Research/Papers/AgentSkill/Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]]
3. [[20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]]
4. [[20_Research/Papers/AgentSkill/MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]]
5. [[20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
6. [[20_Research/Papers/智能体记忆/SPyCE_Skill-Policy_Co-evolution_for_Multimodal_Agents|SPyCE]]
7. SIRI
8. SEED
9. [[20_Research/Papers/自进化智能体/Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries|Library Drift]]
10. [[20_Research/Papers/自进化智能体/The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]]
11. [[20_Research/Papers/智能体记忆/RedAct_Redacting_Agent_Capability_Traces_for_Procedural_Skill_Protection|RedAct]]

### 再看延伸
1. [[20_Research/Papers/智能体记忆/Skill_Self-Play_Pushing_the_Frontier_of_LLM_Capability_with_Co-Evolving_Skills|Skill Self-Play]]
2. [[20_Research/Papers/自进化智能体/SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis|SkillMentor]]
3. [[20_Research/Papers/自进化智能体/Knowledge-Centric_Self-Improvement|Knowledge-Centric Self-Improvement]]
4. [[20_Research/Papers/自进化智能体/Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]]
5. [[20_Research/Papers/Harness自进化/HarnessCompass_Guiding_Automatic_Harness_Evolution_toward_Generalizable_and_Effective_Agent_Harnesses|HarnessCompass]]
6. [[20_Research/Papers/Harness自进化/Don't_Blame_the_Large_Language_Model_How_Agent_Harness_Evolution_Shapes_Coding_Agent_Quality|Don't Blame the LLM]]
7. [[20_Research/Papers/自进化智能体/Who_Grades_the_Grader_Co-Evolving_Evaluation_Metrics_and_Skills_for_Self-Improving_LLM_Agents|Who Grades the Grader?]]
8. [[Teaching_LLMs_to_Self-Evolve_Cultivating_Core_Meta-Skills_with_Reinforcement_Learning|MetaEvolve]]
9. [[20_Research/Papers/AgentSkill/From_Agent_Failures_to_Text_Policies_RulePI|RulePI]]
10. [[20_Research/Papers/智能体记忆/GovMem_When_Not_to_Write_Memory|GovMem]]
11. [[20_Research/Papers/自进化智能体/Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]]
12. [[20_Research/Papers/自进化智能体/KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]]

这套顺序的意思很直接：先看怎么抽 skill，再看怎么证明它有用，再看怎么把它扩展到更多证据，最后看怎么让 skill 库长期能用。

## 8. 后续读 paper 的标注模板

每篇论文都按这张表读，能快速放进体系：

| 问题 | 需要记录 |
|---|---|
| 输入证据 | 成功 trace、失败 trace、偏好日志、环境验证轨迹、用户反馈、external knowledge、guide、multimodal resource、memory episode、policy rollout |
| 抽取单元 | whole trace、segment、thought、tool call span、patch、dependency edge、subgoal、policy |
| skill 形态 | NL、`SKILL.md`、SOP、代码、workflow、contract、Skill-MDP、memory skill、multimodal wiki |
| 构造算法 | distillation、compilation、revision、coverage-guided search、PPO gate、policy distillation |
| 准入信号 | LLM judge、environment verifier、replay、controlled reconstruction、rollback reward、PDI、coverage metric、human rubric |
| 泛化证据 | cross-trace、held-out、OOD、cross-model、frozen deployment、fresh second execution |
| 维护机制 | merge、prune、retire、repair、rollback、versioning、active cap、rerank |
| 失败模式 | 轨迹过拟合、冗余膨胀、误调用、judge bias、抽象损失、技能泄露、library drift |

## 9. 当前判断

trace2skill 的核心问题已经变了，不是“能不能写出 skill”，而是：

1. **表示层**：skill 是自然语言建议、代码、SOP、workflow、contract，还是 Skill-MDP？
2. **证据层**：哪些 trace / resource / memory 信息被证明可迁移，而不是任务偶然性？
3. **验证层**：skill 的收益能否被隔离到 skill 本身，而不是模型、任务或提示偶然性？
4. **治理层**：skill 库增长后是否还能保持紧凑、可检索、不过期、不误导？

如果要给这个方向排一个算法演进链，最短可以写成：

```text
Voyager
  -> Trace2Skill / SkillDisCo / EvoSOP / AutoSkill / Ctx2Skill
  -> MIND-Skill / SPARK / Skill Coverage / PMD
  -> TraceCompiler / W2S / Anything2Skill / SciToolAgent-Evo
  -> SkillTrace / SkillCenter / SkillZip / Search2Skill / SkillReducer / GSE
  -> Skill-α / Skill-Pro / CODESKILL / SkillRise / D2Skill / UCOB
  -> MSCE / SPyCE / SIRI / SEED / SkillHone
  -> Library Drift / Blind Curator / RedAct / SigLeak
```

最短汇报口径是：

> trace2skill 的主流体系可以按「表示、抽取、编译、验证、获取、压缩、演化、治理、内化」几层理解。早期方法证明 agent 经验可以外化为 skill；中期方法把 skill 从文本提示推进到控制流、工作流和运行时契约；最新工作重点转向后验环境验证、coverage、冻结部署、库治理、policy 内化，以及把外部知识、上下文和工具发现接回技能生命周期。这个方向的真正壁垒不是生成 skill，而是建立一套能持续证明、维护和复用 skill 的算法系统。
