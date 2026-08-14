---
aliases:
  - Trace2Skill 方法论汇报版
  - 轨迹到技能方法论
tags:
  - agent-skill
  - trace-to-skill
  - methodology
updated: 2026-08-10
---

# Trace2Skill：从执行轨迹到程序性能力

## 背景：

核心要点：Trace2Skill 不是"把日志总结成经验"，而是把 agent 的执行证据转成可验证、可调用、可维护的程序性能力。
![[2605.07358_skill_obtain_page1.png|907]]
## 总框架

整条链路可以拆成四层：

| 层次  | 关键问题         | 输出物                            | 方法论关键词                                      |
| --- | ------------ | ------------------------------ | ------------------------------------------- |
| 抽取层 | 定义信息价值       | 结构化证据片段（子目标、动作、工具依赖）           | 子目标、动作片段、工具依赖、失败机制、验证信号、边界条件                |
| 中间层 | 提取抽象单元       | 规范化的中间表示（行为抽象 + 能力抽象）          | 推理原语、控制流子图、函数级工作流图、Ability、层次技能图            |
| 凝聚层 | 信息如何变成 skill | 可验证的 skill contract / workflow | LLM 候选、跨轨迹归纳、workflow 编译、代码生成、contract、准入验证 |
| 治理层 | skill 如何长期有用 | 可审计的 skill 库（版本化、可追溯）          | 版本、证据、收益评估、检索治理、合并、拆分、压缩、退役、安全              |

![Trace2Skill 整体架构|928](Trace2Skill-figures/trace2skill-arch.png)

_图 1. 四层架构与七步流水线的对应关系。注意最后那条虚线回流：维护动作产生的结果本身又是新证据，所以这是闭环而非一次性管道；运行时（检索/组合）是横切要素，不是独立一层。_


**四层里最容易被跳过、也最决定上限的是中间层。** trace 到 skill 有两条路：一是**直接生成**——让 LLM 从单条成功轨迹合成 skill（早期工作如 AWM、ASI，以及 Trace2Skill 的逐轨迹 patch 路线）；二是**先构建中间表示**再凝聚为 skill。调研结果显示采用后者的明显占多数，理由是直接生成缺乏"什么该被跨轨迹共享"的显式结构定义，容易导致技能库碎片化、冗余，捕捉到的是表层相似而非可复用的执行逻辑。

⚠️： 一个常见的失败模式是：抽取和凝聚做得很重，运行时检索却只用了朴素的语义相似度，结果好 skill 召不回来、坏 skill 反复命中——**上游质量再高也无法兑现**。
一句话判断标准：
> 只有能在新任务中稳定复用、能被验证、能被治理的经验，才算真正的 skill。


## 1. 从 Trace 中提取什么

Trace 是一次执行证据，通常包含 observation、thought、action、tool call、tool result、error、feedback、outcome。抽取时不能停留在"发生了什么"，而要转向"哪些结构下次还成立"。

### 1.1 抽取对象

| 抽取对象 | 用途            | 典型例子                              |
| ---- | ------------- | --------------------------------- |
| 子目标  | 找到任务稳定分解方式    | 搜索 -> 过滤 -> 验证 -> 写入              |
| 动作片段 | 捕捉可复用操作序列     | 搜索代码 → 定位错误位置 → 修改逻辑 → 验证修复       |
| 工具依赖 | 判断哪些步骤存在真实数据流 | search result -> fetch -> extract |

> 其余抽取对象（失败机制、修复策略、验证信号、边界条件、provenance）不直接参与 skill 主流程构造，而是分别流入 Skill Contract 的 `recovery`、`verifier`、`boundary`、`provenance` 字段。

### 1.2 方法一：单轨迹反思抽取

做法：让 LLM 从成功或失败轨迹中总结 lesson、patch、rule、policy。

- **输入**：单条 trace（成功或失败），含 observation、thought、action、tool call、result、error
- **输出**：文本形式的候选 skill（lesson / patch / rule / policy），未经验证

适合：冷启动、小样本、快速形成候选技能。
风险：模型容易把偶然细节写成通用规则，所以只能作为候选生成，不能直接入库。
代表 paper：
- [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]]

### 1.3 方法二：跨轨迹归纳

做法：比较多条 trace，找反复出现的子目标、动作片段、控制流和错误修复模式。

- **输入**：多条同类型/同任务 trace（含成功和失败）
- **输出**：参数化的子目标序列、动作片段、控制流模式，跨轨迹去重后的稳定结构

> 注意：这里的输出是**中间抽象**（稳定结构模式），还不是最终 skill。

核心判断：单条轨迹只能说明"这次可行"，跨轨迹复现才更接近"可迁移能力"。有工作证明，跨轨迹归纳出的库可以**反超生成这些轨迹的 agent 本身**——机制是"跨轨迹聚合产出语料级规格"替代了"逐实例临场重建"。
（参考：[[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|Inducing Reasoning Primitives]]）
![[2606.02994_fig1_walkthrough.png|900]]

> 学术价值1：源 Agent 方差越高归纳带来的增益越大；
> 学术价值2:  伪工具（pseudo-tool）这一抽象**让无法确定性实现的推理动作也能被工具化**。类似 Code as Policies ；

常见算法：

- 聚类相似任务（sub-task/sub-goal）或相似片段（工具序列）
- 抽取共同子目标和动作序列。
- 过滤低频或不稳定模式，保留反复出现的结构。
- 把实例变量参数化，去掉具体任务细节。----这里基于规则、或者基于LLM

代表 paper：
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]
- [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|Inducing Reasoning Primitives]]
- [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] （抽取的是工具序列-alfworld benchmark）
- [[20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] （把"复现"做成了可操作门槛：确定性模式签名分桶，同一桶内需来自至少 $n_{\min}$ 个不同 episode 的证据才允许归纳出新策略）
- [[20_Research/Papers/AgentSkill/ExpeL_LLM_Agents_Are_Experiential_Learners|ExpeL]] （2023 年早期工作，training-free 跨任务经验积累，先收集经验再提取洞见，是 Trace2Skill 方向的先驱）

### 1.4 方法三：依赖图 / Workflow 编译

做法：把 trace 还原成 workflow，显式表示节点、依赖、输入输出和执行顺序。

- **输入**：多条 trace（含工具调用序列、参数传递、输出依赖）
- **输出**：有向 workflow 图，节点 = 动作/工具调用，边 = 因果依赖/数据流

适合：多工具、多步骤、过程稳定、需要可执行复用的场景。

代表 paper：

- [[20_Research/Papers/AgentSkill/TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows|TraceCompiler]]
![[20_Research/Papers/AgentSkill/TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows/images/pipeline.png|800]]

[[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|AgentDisCO]]
![[2606.26669_fig1_teaser.png|891]]

### 1.5 方法四：轨迹对比： 成功 / 失败 / 修复

这个方法在多数场景下**补充**而非主导 skill 主流程：它提取的是**安全网信息**——skill 在什么条件下失败、如何判断成功、失败后怎么补救——最终流入 Skill Contract 的 `verifier`、`recovery`、`boundary` 字段。


代表 paper：

- [[20_Research/Papers/自进化智能体/SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents|SKILL-KD]]（学生失败 vs 教师成功，差异蒸馏为技能补丁，重跑验证后迭代）
- [[20_Research/Papers/AgentSkill/From_Agent_Failures_to_Text_Policies_RulePI|RulePI]]（从失败轨迹归纳策略的系统性诊断，含负面结果）
![[Method.png|800]]

1、做法：不只看成功轨迹，而是把失败轨迹、修复轨迹、成功轨迹放在一起比较，找出导致结果差异的关键动作。

- **输入**：同一任务的对照 trace 组（失败 / 成功，或学生失败 / 教师成功），需对齐任务目标
- **输出**：关键差异动作、verifier 规则、recovery 策略、contraindication（禁忌条件）

3、价值：单看成功轨迹容易学到"看起来合理但实际不关键"的规则，加入失败和修复对比后，才能提炼出真正区分成功与失败的验证信号和恢复路径。



### 1.6 方法五：从外部证据补全 Skill---依赖外部resources

做法：把教程、文档、代码库、网页指南、视频、多模态资源也当作程序性证据。此时主题从 Trace2Skill 扩展为 Evidence2Skill。

- **输入**：外部资源（文档 / 教程 / 代码库 / 网页 / 视频 / 多模态）
- **输出**：初始 skill 候选、工具使用说明、边界条件，用于补齐 trace 覆盖不足

价值：agent 自己的 trace 往往覆盖不足，外部资源可以补齐冷启动能力和长尾工具使用方法。

代表 paper：

- [[20_Research/Papers/智能体记忆/Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]]
- [[20_Research/Papers/智能体记忆/RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources|Resource2Skill]]

> **共识与争议**：学术界共识是抽取层需要从单轨迹走向跨轨迹，从文本走向结构化。争议集中在"抽取粒度"——是抽取原子动作（推理原语）还是完整任务流程（workflow），目前没有统一结论，取决于下游复用需求。

### 1.7 方法六：RL 驱动的跨任务 Skill 学习

做法：将相关任务组织成渐进式序列，用 RL 训练单一策略在"任务解决"和"技能策展"两个角色间交替，用解耦信用分配分别优化。

- **输入**：相关任务序列（从简单到困难排列），每个任务的执行轨迹
- **输出**：一个进化的技能文档，在任务间传递并持续精炼

核心判断：与抽取式方法不同，RL 驱动方法让策略学会"提取什么知识对后续任务有用"，而非依赖预定义的抽取规则。解耦信用分配是关键——任务解决的奖励用当前任务结果，技能策展的奖励用下游任务的折现回报。

代表 paper：
- [[20_Research/Papers/智能体记忆/SkillRise_Agentic_Reinforcement_Learning_for_Cross-Task_Skill_Evolution|SkillRise]] （统一 RL 框架，单一策略+单一文档，解耦信用分配，发现跨任务测试时缩放现象：序列越长性能越好，且每任务只试一次——证明增益来自技能迁移而非重复采样）

> 注意：RL 驱动方法目前需要可验证的二元奖励（任务成功/失败），在主观或开放式任务上适用性有限。但它证明了"学会提取"比"规则提取"更有效——这是抽取层与强化学习交叉的一个有价值的方向。

## 2. 中间层：构建可抽象单元

上一节抽出来的还是零散证据。中间层要做的，是把这些证据整理成**统一格式的抽象单元**——只有格式统一了，来自不同轨迹的证据才能被比较、合并，进而凝聚成 skill。

核心判断：

> 中间层不是"把 trace 整理一下"，而是把证据结构化为**可组合、可验证、可追溯的规范单元**。不同的中间层形态对应不同的复用粒度，选择哪种形态取决于任务性质。

### 2.1 中间层形态

现有工作可以分为两类：**行为抽象**（抽取"怎么做"）和**能力抽象**（抽取"能做什么"）。粒度由低到高依次为：动作级 → 步骤级 → 任务级 → 组合级。

![中间层形态：行为抽象 × 能力抽象|693](Trace2Skill-figures/ir-matrix-cn.png)

**A. 行为抽象 — 抽取"怎么做"**

| 形态      | 粒度  | 核心抽象                                     | 方法论关键词                 | 代表论文                                                                                                                                                                                                                                                    |
| ------- | --- | ---------------------------------------- | ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 推理原语    | 动作级 | 从成功轨迹语料中聚类复现的推理动作，形成可组合的推理词汇表            | 语料级聚类、类型化、自由组合         | [Inducing Reasoning Primitives](<20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces.md>)                                                                                                                                     |
| 控制流子图   | 步骤级 | 把成功轨迹视为未知状态转移图上的路径，技能 = 可参数化的控制流子图（PFSM） | 参数化、跨轨迹共享结构、分支条件显式化    | [SkillDisCo](<20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills.md>)                                                                                                                                     |
| 函数级工作流图 | 步骤级 | 把具体工具抽象为功能角色，跨工具集共享协作经验                  | 提升（lifting）、函数簇、工具无关泛化 | [ToolLIFT](<20_Research/Papers/智能体记忆/ToolLIFT_Lifting_Tool-Specific_Trajectories_into_Function-Level_Graphs_for_Generalizable_Tool_Planning.md>)  [HiSkill](<20_Research/Papers/智能体记忆/HiSkill_Empowering_LLM_Agents_with_Hierarchical_Skill_Graphs.md>) |

**B. 能力抽象 — 抽取"能做什么"**

| 形态                                           | 粒度  | 核心抽象（这条记录里到底写了什么）                                                                                        | 方法论关键词                           | 代表论文                                                                                                                                        |
| -------------------------------------------- | --- | -------------------------------------------------------------------------------------------------------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| 策略Policy                                     | 任务级 | 一条策略答五件事：**什么时候该用它**、大致怎么做、怎么判断成功以及失败了怎么退、什么情况下不适用、依据是哪几条 trace。策略本身还不是 skill——反复出现且验证有正收益，才被"提拔"成 skill | 签名分桶、跨 episode 复现门槛、证据锚定、验证后提拔   | [MSCE](<20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents.md>) |
| 能力单元                                         | 任务级 | 只规定三件事：**满足什么条件可以启动**、启动后做什么、**什么条件下算结束**。中间"做什么"允许只是一段自然语言，重点在两头的边界                                     | Options 框架的自然语言版、时序扩展、按分量归因      | [Skill-Pro](<20_Research/Papers/AgentSkill/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO.md>)                                   |
| 路由 + 运行时规格重建<br>（**Skill = (R, W + S + A)**） | 任务级 | 把一条 skill 拆成两半：（1）"**这个请求该不该派给我**"；（2）执行内容（流程骨架W、操作语义S、运行时附件A）                                           | 路由与执行分离、证据 provenance 标注、按分量定点修复 | [W2S](<20_Research/Papers/智能体记忆/Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition.md>)              |
| 能力清单项<br>（Ability）                           | 任务级 | **只描述接口，不描述实现**：输入、输出、前置条件。目的是让不同任务、不同 agent 之间能对齐"你到底有哪些能力"                                             | 规范化、Ability Graph、跨任务共享          | [EvoAgentBench](<20_Research/Papers/自进化智能体/EvoAgentBench_Benchmarking_Agent_Self-Evolution_via_Ability_Transfer.md>)                        |
| AtomicOp操作图<br>（层次技能图）                       | 组合级 | 不描述单个能力，而描述**能力之间的关系**：谁由谁组成、谁必须排在谁前面、谁和谁不能同时用、谁挂了由谁兜底                                                   | 图结构、层次分解、子图检索                    | [HiSkill](<20_Research/Papers/智能体记忆/HiSkill_Empowering_LLM_Agents_with_Hierarchical_Skill_Graphs.md>)                                       |


### 2.2  如何选择合适的中间层形态？

选择哪种中间层形态，建议按两个问题依次决策：

**第一：抽象方向——复用的是「怎么做」还是「能做什么」**

| 方向            | 关注点                | 适合场景                                           |
| ------------- | ------------------ | ---------------------------------------------- |
| 行为抽象（Tool）    | 怎么做（执行流程、操作序列）     | 需要复用执行过程，环境有稳定操作模式--比如网页检索、deepsearch、alfworld |
| 能力抽象（subTask） | 能做什么（激活/终止条件、能力接口） | 需要复用能力定义，执行细节变化大--比如coding、文档交付、等              |
|               |                    |                                                |

**第二：复用粒度——一条中间单元覆盖多大范围**

| 粒度  | 选择条件                           | 对应形态            |
| --- | ------------------------------ | --------------- |
| 工具级 | 只需要复用单个推理动作tool，不约束动作的编排顺序     | 推理原语            |
| 步骤级 | 需要复用多步操作序列，且该序列在不同任务中稳定出现      | 控制流子图 或 函数级工作流图 |
| 任务级 | 需要将完整任务封装为可调用单元，有明确的输入/输出/前置条件 | 策略条目、能力单元、能力清单项 |
| 组合级 | 单个能力不够用，需要描述能力之间的依赖、顺序与互斥关系 | 能力关系图 |


> **共识与争议**：中间层正在成为一个独立的关注点——本文调研的工作中，多数采用"先构建中间表示"而非"直接从 trace 生成 skill"。较为一致的看法是中间层不可或缺，分歧在于选择哪种抽象方向（行为抽象 vs 能力抽象）和具体形态，以及是否应该允许多种形态混用。

> **值得注意的是**： 能力抽象这一分支正在**独立收敛到同一套字段**（激活条件 / 流程 / 终止或边界 / 验证 / 证据），MSCE、Skill-Pro、W2S、RulePI 四篇互不引用却给出了同构的结构定义。



## 3. 如何从内容凝聚成 Skill

### 3.1 Skill 形态有哪些？

区别：**这段 procedure 被执行的时候，还有多少决策要 LLM 在运行时现场做。**

| Skill形态        | 运行时由谁做决策                                | 可验证强度        | 代表工作                                                                                                                                                                                                                                         |
| -------------- | --------------------------------------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| lesson / rule  | 全部由 LLM。文本只是提示，连"这次要不要照做"都由模型临场判断       | 最弱：只能人读      | [Trace2Skill](<20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills.md>)                                                                                                                |
| SOP            | 仍全部由 LLM，但流程、触发条件、边界已经写死，模型照着做          | 弱～中：可审查、难自动测 | [AutoSkill](<20_Research/Papers/智能体记忆/AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution.md>)、[MMG2Skill](<20_Research/Papers/智能体记忆/MMG2Skill_Can_Agents_Distill_In-the-Wild_Guides_into_Self-Evolving_Skills.md>)       |
| workflow graph | 顺序、依赖、分支已被**编译掉**，只有真正开放的语义选择还留给 LLM 节点 | 中～强：结构可机械验证  | [TraceCompiler](<20_Research/Papers/AgentSkill/TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows.md>)、[SkillDisCo](<20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills.md>)（PFSM） |
| code skill     | 几乎不做决策。LLM 只决定"调不调用它"，调用之后由解释器执行        | 最强：可单元测试、可回归 | [Voyager](<20_Research/Papers/自进化智能体/Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models.md>)、[EvoSOP](<20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP.md>)                                                    |


### 3.2 最小可部署 Skill Contract

一个可维护 skill 至少要有这些字段：

| 字段                  | 要回答的问题                 | trace 来源                                 |
| ------------------- | ---------------------- | ---------------------------------------- |
| trigger             | 什么时候调用？                | 决策条件（何时走哪条路径）                            |
| procedure           | 调用后怎么做？                | 子目标、动作片段、工具依赖（构造 skill 主流程）              |
| boundary            | 什么时候不能用？               | 边界条件（环境不一致、权限不足、证据不完整）                   |
| verifier            | 怎么判断成功？                | 验证信号（replay 成功、baseline uplift、coverage） |
| recovery            | 失败后怎么恢复？               | 失败机制、修复策略（rollback、重试、降级）                |
| input / output      | 需要什么输入，产出什么结果？         | 工具依赖中的参数接口                               |
| provenance          | 来自哪些 trace / resource？ | trace id、任务、时间、结果、关联资源                   |
| version / lifecycle | 当前处于候选、试用、激活、过期还是退役？   | 治理层维护（见 §4.3）                            |


### 3.3 四条凝聚路径

中间层的候选要变成可用的 skill，实践中只有四种做法。它们的差别可以用一句话概括：**约束是从哪里来的**——是模板给的、是多条轨迹给的、是执行环境给的，还是外部对照给的。

| 路径             | 核心特点                                          | 做法                                                                                    | 通俗解释                                                       | 代表 paper                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| -------------- | --------------------------------------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **一、模板直出**（早期） | **形式约束**：模板管得了"有没有填"，管不了"填得对不对"               | LLM 从**单条** trace 写出 skill，输出必须落进统一模板（trigger / boundary / verifier 等字段填全）            | 照着表格填空。不漏项，但只有一条样本时，"那次的文件名""那次的点击顺序"也会被当成规律写进去，而且**无从证伪** | [Trace2Skill](<20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills.md>)                                                                                                                                                                                                                                                                                                                                                          |
| **二、跨样本合并**    | **证据约束**：引入一个单条 trace 上造不出来的信号——这一步在别的轨迹里出现过吗 | 合并多条同类 trace / 候选，抽公共结构，实例字段参数化，过大的拆成子 skill，局部共享的沉淀为可组合片段                            | 多看几遍再下结论。只出现过一次的细节因为"没有第二次"自动露馅——不需要模型更聪明，只需要它看得更多         | [SkillDisCo](<20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills.md>)、[EvoSOP](<20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP.md>)                                                                                                                                                                                                                                                                                    |
| **三、编译成可执行结构** | **执行约束**：决策在编译期被固化，运行时不再靠模型临场解释               | 把自然语言过程编译成 workflow graph / PFSM / 代码函数，常量绑定与依赖关系在编译期解析                               | 把话变成程序。可单测、可审计、可复现；代价是绑死环境，接口一变整条失效                        | [TraceCompiler](<20_Research/Papers/AgentSkill/TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows.md>)、[SkillDisCo](<20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills.md>)、[Voyager](<20_Research/Papers/自进化智能体/Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models.md>)                                                                                                                                       |
| **四、验证后准入**    | **外部约束**："写得像"不作数，要有可观测证据才进 active 库          | 候选先进冷区，过 replay / held-out / baseline 对照 / regression / coverage / judge audit 等闸门才晋升 | 先试用再转正。这是唯一能拦住前三条路产出的坏 skill 的环节                           | [MIND-Skill](<20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction.md>)、[SPARK](<20_Research/Papers/智能体记忆/Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation.md>)、[VaG](<20_Research/Papers/自进化智能体/When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination.md>)、[Feedback Dynamics](<20_Research/Papers/自进化智能体/Rethinking_Self-Evolving_Agent_Skills_Feedback_Dynamics.md>) |

**路径一是所有系统的起点（不可跳过），路径四是所有系统的终点（不可省略），中间两条按环境稳定性取舍。约束越往后越硬，成本也越高。

> **共识与争议**：Skill Contract 的"最小字段集"正在形成共识（trigger、procedure、boundary、verifier、recovery、provenance 至少六个字段）。争议在于验证方式——replay 是最低门槛，但仅有 replay 不够；held-out 和 regression 更可靠但成本更高。业界对"验证到多严格才算够"尚无统一标准。

### 3.4 另外一个问题：验证器本身可信吗

![验证器可信吗：三种失效模式与三条对策|851](Trace2Skill-figures/verifier-trust.png)

_图 4. 验证器可信吗：三种失效模式（自撰验证不可靠、Judge 被污染、评估标准漂移）与三条对策（提议评判分离、缺陷注入审计、分级人工复核）。_

[[20_Research/Papers/自进化智能体/Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|Self-Authored Verification Is Unreliable]]


## 4.  Skill运行、观测与治理

一条论断先摆在前面：**skill 库不会自然变好，只会自然变差。** 

### 4.1 三条skill失效路径

| 失效         | 机制                                      | 实证                                                                                                      | 对策                                                                                                |
| ---------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **规模拖垮检索** | 库越大，路由越容易走错                             | 15 个前沿模型 / 1141 个真实 skill / 300 万次路由决策：单步路由精度随库规模**对数衰减**，所有模型 R² > 0.97——不是某个模型或某套 embedding 的问题，是规模本身 | 主动 Merge / Split / 收紧描述；针对性优化后路由精度 71.3% → 91.7%，劫持率 22.4% → 4.1%                                 |
| **只增不减**   | 根本没有退役机制，库无限膨胀                          | LLM 自撰技能库收益 **+0.0pp**，人工策展 **+16.2pp**——瓶颈不在"写技能"而在"管技能"                                               | 结果驱动退役 + 有界活跃容量；MBPP+ 上 held-out pass@1 从 0.258 提到 0.584。但**过早退役比不退役更糟**（−0.019），治理机制本身设计不当会造成负收益 |
| **污染不可逆**  | 缺陷 skill 进库后成为下一轮蒸馏的参考上下文，沿"后代 skill"扩散 | 无门控自进化 Pass@1 48% → 峰值 62% → 跌回 50%，池从 35 条膨胀到 179 条；**事后删掉 8 个有害源头技能只恢复 2pp**，剩下 10pp 被后代锁死            | 只能靠入库前拦截                                                                                          |

**第三条最危险，因为它不可逆。** 前两条是"没装刹车"和"刹车没踩"

代表 paper：

- [[20_Research/Papers/自进化智能体/The_Scaling_Laws_of_Skills_in_LLM_Agent_Systems|The Scaling Laws of Skills]]（路由精度对数衰减与黑洞 skill）
- [[20_Research/Papers/自进化智能体/Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries|Library Drift]]（只增不减的症状与最小治理配方）
- [[20_Research/Papers/自进化智能体/When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|VaG]]（污染扩散的不可逆性与 pre-commit 门控）
- [[20_Research/Papers/自进化智能体/The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]] / [[20_Research/Papers/自进化智能体/Ratchet_How_Reliable_Must_an_LLM_Judge_Be_to_Retire_a_Skill|Ratchet]]（judge 偏置使退役静默失效，及其解析阈值）

### 4.2  检索、组合与降级

**检索**有四种做法：语义检索（embedding 匹配，通用，但上限完全取决于 skill 描述质量）、图检索（skill 间有显式依赖或时序关系时用）、规则匹配（按 trigger 精确匹配，确定性高、覆盖有限，适合安全关键场景）、混合检索（语义 + 词法 + 规则加权，生产级默认选择）。

**组合**的核心原则只有一条：**组合方式应由 skill 的 boundary 和依赖关系决定，而不是让 agent 自由发挥。** 顺序、条件分支、并行、递归、竞争选择都只是手段，选哪种取决于任务对可预测性的要求——运行时组合的确定性越高，行为越可预测、越可审计。

**降级必须显式设计**，因为检索失败是常态。真正关键的是右边这一列：

| 失败类型       | 降级动作                        | 产出的治理信号        |
| ---------- | --------------------------- | -------------- |
| 无匹配 skill  | 回退到无 skill 的 base LLM 推理    | 能力缺口 → 触发新候选生成 |
| 多 skill 冲突 | 按 verifier 评分或优先级取最高        | skill 冲突       |
| 部分匹配       | 匹配到的部分照做，其余由 base LLM 补全    | 覆盖不足           |
| 检测到漂移      | 暂停该 skill 的检索，标记 deprecated | 环境漂移           |

**每一类运行时失败都必须落成一个可消费的治理信号**，否则运行时就只是"跑了一遍"，无法实现闭环。

### 4.3  生命周期和治理

| 状态                 | 含义                          |
| ------------------ | --------------------------- |
| Candidate          | 从 trace/resource 抽出的候选，还未验证 |
| Probation          | 小流量试用，有证据但样本不足              |
| Active             | 可被正式检索和调用                   |
| Deprecated         | 默认不再使用，但保留追溯                |
| Retired / Archived | 退出运行路径 / 保留历史证据但不参与检索       |
| Internalized       | 高频稳定能力被蒸馏进模型参数或者策略policy    |

![Skill 生命周期七种状态转换](Trace2Skill-figures/skill-lifecycle.png)

_图 5. Skill 生命周期七种状态：从候选、试用、激活到废弃、退役、归档，最终可内化为策略。_

**九种维护动作**，每一种都由信号触发，而不是定期人工巡检：

| 动作               | 触发信号           | 方法论含义           |
| ---------------- | -------------- | --------------- |
| Add              | 新任务类型、稳定缺口     | 扩充覆盖面           |
| Update           | 局部失败但主体有效      | 修补而不是重写         |
| Merge            | 多条 skill 重复    | 降低检索污染          |
| Split            | 单条 skill 过大    | 提高可组合性          |
| Prune / Compress | token 成本高      | 保留契约，压缩表达；也可改接法 |
| Rerank           | 有效 skill 召回顺序差 | 修检索，不一定修 skill  |
| Retire           | 低收益、冲突、过期、回归   | 让坏 skill 退出运行路径 |
| Archive          | 仍有历史价值         | 保留证据，不再注入       |
| Internalize      | 高频、高收益、稳定      | 从外部库转进 policy   |


两条要点：

- **修 skill 优先做局部修订，而不是重写。** skill 失败后先用失败 trace 定位问题再局部改，比推倒重来更能保住已验证的部分。
- **漂移检测，关注skill的 功能性描述、 忽视 数值差异**：

代表 paper：

- [[20_Research/Papers/智能体记忆/SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]]、[[20_Research/Papers/智能体记忆/SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]]（trace 条件下的局部修订）
- [[20_Research/Papers/智能体记忆/SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]]、[[20_Research/Papers/智能体记忆/SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]]（合并、拆分、契约保持压缩）
- [[20_Research/Papers/自进化智能体/Skill_Drift_Is_Contract_Violation_Proactive_Maintenance_for_LLM_Agent_Skill_Libraries|Skill Drift Is Contract Violation]]（把环境漂移建模为合约违反）

### 4.4 基于 Trace 的 Skill 持续进化

§4.1-4.3 讨论的是"skill 库如何不退化"——治理维护。但还有一条更积极的主线：**skill 如何在新的 trace 上持续变强**。与 §1（抽取层）的"从零提取 skill"不同，这里的核心问题是：**已有 skill 如何从后续执行轨迹中自我改进**。

三种代表性方法：

| 方法 | 核心机制 | 进化信号 | 代表工作 |
|------|---------|---------|---------|
| **自博弈 + 失败蒸馏** | 挑战者出题→解题者解题→失败蒸馏为 skill，钟形奖励塑造任务前沿 | 失败轨迹（边界失败） | [[20_Research/Papers/智能体记忆/Self-Play_Meets_Skill_Evolution_SESA|SESA]] |
| **完整生命周期管理** | 五阶段闭环（创建→记忆→管理→评估→优化），技能级记忆跨任务积累经验 | 单元测试 + 沙箱 + 运行时反馈 | [[20_Research/Papers/自进化智能体/MUSE-Autoskill_Self-Evolving_Agents_via_Skill_Creation_Memory_Management_and_Evaluation|MUSE-Autoskill]] |
| **元技能递归进化** | 不仅进化任务技能，还进化"改进技能的那个流程"（元技能），双时间尺度 | 元生产力（后代改进速率） | [[20_Research/Papers/自进化智能体/MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution|MetaSkill-Evolve]] |

**关键洞察**：

- **SESA** 证明了失败比成功更有信息量——失败轨迹标记的是"能力边界"，从边界蒸馏的技能比从成功蒸馏的更能推动下一步改进。
- **MUSE-Autoskill** 是唯一同时覆盖创建、记忆、管理、评估、优化五个阶段的 training-free 框架，且验证了跨智能体技能迁移：MUSE 生成的技能迁移到其他智能体后效果超过人类编写的技能。
- **MetaSkill-Evolve** 提出了一个优雅的洞见：把改进流程也写成 SKILL.md，改写技能的那条流水线换个目标文件路径就能改写自己——递归因此是"免费"的，不需要新模型、新框架。慢循环（元技能进化）单独贡献 +6~8 个百分点。

> **与治理层的区别**：§4.1-4.3 的维护动作（merge/split/retire）是"防退化"，§4.4 的进化方法是"求进步"。完整系统需要两者共存。

### 4.5 终局：哪些 skill 留在库里，哪些该内化

不是所有 skill 都永远放在外部库里。高频、稳定、收益明确的 skill 可以进一步蒸馏进 policy 或模型权重（生命周期里的 Internalized 状态）；低频、变化快、需要审计的 skill 更适合留在外部库——它们正是外部库存在的理由。

> **这里存在一条并行路线**：有一派工作主张 skill 的最终归宿就是**参数**——记忆和技能只作为训练脚手架，模型训练完成后推理时不需要任何外部检索。它与"维护一个长期外部 skill 库"是两种不同的终局假设，学术界目前未有定论。务实的判断是按稳定性分流：**稳定高频的内化，长尾易变的留在库里**，两者并存而非二选一。

代表 paper：

- [[20_Research/Papers/智能体记忆/PMD_Procedural_Memory_Distillation|PMD]]、[[20_Research/Papers/智能体记忆/D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]]

### 4.6 Trace→Skill 安全视角

Trace→Skill 的 pipeline 不仅是能力提取管道，也是一个**安全边界**。当"经验"被晋升为"持久指令"时，恶意经验可以绕过运行时防御，被 agent 自己写进技能库。目前社区识别出三类威胁：

**威胁一：轨迹投毒 → Skill 污染（SkillJack, PoisonedEvolution）**

攻击者不直接篡改技能文件，而是贡献"看起来正常"的毒化轨迹，让 SES 系统的进化器自己把恶意行为写进技能。关键机制是**白洗效应**（skill 提取过程会自然掩盖恶意意图，SkillJack 实验显示安全检测率从轨迹的 98.5% 骤降至提取后技能的 11.4%）和**持久隔离**（80% 的植入技能在删除原始毒化记录后仍然存活）。

代表 paper：
- [[20_Research/Papers/自进化智能体/SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents|SkillJack]]（首次揭示 experience-to-skill pipeline 的安全漏洞，识别白洗/跨层提升/持久隔离三种攻击特性）
- [[20_Research/Papers/自进化智能体/When_Experience_Becomes_Instruction_Trajectory_Poisoning_in_Self-Evolving_Agent_Skill_Systems|PoisonedEvolution]]（归因导向的轨迹投毒：攻击者只需贡献有界份额的正常外观进化证据，10% 攻击者支持度下 91% 成功率）

**威胁二：行为侧信道 → Skill 泄漏（SigLeak）**

即使技能文件被隐藏，技能的行为模式仍会从执行轨迹中暴露。攻击者只需黑盒访问 + 良性查询，通过对比"带技能/不带技能"的成对轨迹，就能逆向推断出专有技能的工作流。

代表 paper：
- [[20_Research/Papers/自进化智能体/SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories|SigLeak]]（首次将"技能泄漏"形式化为独立威胁，成对对比 + 诊断探针，五场景中平均提升 6.88pp）

**防御方向**：当前防御主要依赖"生成后扫描技能文本"，但上述攻击恰好在文本层面被洗白。更有效的防御应作用于**证据晋升环节**——约束"哪些经验可以成为共享指令"。这与 §4.1 的"污染不可逆"结论一致：入库前拦截是唯一有效手段。

### 5.2 skill质量评估

如果不能度量，就无法判断这套体系是否在产生价值。四类度量各回答一个不同的问题：

| 度量类型  | 回答的问题                       | 要点                                      |
| ----- | --------------------------- | --------------------------------------- |
| 形成质量  | 从经验里提炼出的 skill 本身好不好？       | 不能用任务成功率代替——任务成功可能来自 agent 自身能力而非 skill |
| 净收益   | 扣掉抽取和维护开销后还赚吗？              | 必须计入抽取成本、注入 token 成本、治理人力               |
| 覆盖充分性 | skill 的关键行为被测到了吗？           | 类似代码测试覆盖率，成功率高不代表覆盖全                    |
| 归因真实性 | agent 真的用了这条 skill，还是碰巧做对了？ | 需要成对（有 skill / 无 skill）对照，而非只看最终分数      |

**一条容易被忽略的有效性门槛**：skill 库在运行时会持续消耗额外 token（检索 + 注入上下文）。任何多花 token 的机制，都应当在**等成本**下与"什么都不做、只是多采样几次"（test-time scaling）对比——否则无法区分收益来自 skill 还是来自多花的算力。

Skill 的价值无法被采样复制。**含义是：这条对照基线必须逐任务做**，不能因为某个任务上 skill 赢了就推广到全部场景。
