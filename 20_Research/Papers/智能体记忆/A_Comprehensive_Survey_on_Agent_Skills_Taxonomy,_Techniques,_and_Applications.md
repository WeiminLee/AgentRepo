---
date: "2026-08-12"
paper_id: "2605.07358"
title: "A Comprehensive Survey on Agent Skills: Taxonomy, Techniques, and Applications"
authors: "Yingli Zhou, Wang Shu, Yaodong Su, Wenchuan Du, Yixiang Fang, Xuemin Lin"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 综述
  - agent-skill
  - skill-taxonomy
quality_score: "8.8/10"
related_papers: ["SkillRise", "EvoAgent", "MUSE-Autoskill", "MetaSkill-Evolve", "SESA", "SkillLearnBench", "ContinualSkillBench", "MIND-Skill", "CODESKILL", "RedAct", "SkillRevise", "SkillCoverage", "HiSkill"]
created: "2026-08-12"
updated: "2026-08-12"
status: analyzed
---

# A Comprehensive Survey on Agent Skills: Taxonomy, Techniques, and Applications

## 基础信息
- **论文ID**：arXiv:2605.07358
- **作者**：Yingli Zhou, Wang Shu, Yaodong Su, Wenchuan Du, Yixiang Fang, Xuemin Lin
- **机构**：--
- **发布时间**：2026-05-26
- **分类**：cs.IR (Information Retrieval)
- **链接**：[arXiv](https://arxiv.org/abs/2605.07358) | [PDF](https://arxiv.org/pdf/2605.07358)
- **GitHub**：[Awesome-Agent-Skills](https://github.com/JayLZhou/Awesome-Agent-Skills)
- **参考文献数量**：172 篇

## 摘要

### 英文摘要
Large language model (LLM)-based agents that reason, plan, and act through tools, memory, and structured interaction are emerging as a promising paradigm for automating complex workflows. Recent systems such as OpenClaw and Claude Code exemplify a broader shift from passive response generation to action-oriented task execution. Yet as agents move toward open-ended, real-world deployment, relying on from-scratch reasoning and low-level tool calls for every task become increasingly inefficient, error-prone, and hard to maintain. This survey examines this challenge through the lens of *agent skills*, which we define as reusable procedural artifacts that coordinate tools, memory, and runtime context under task-specific constraints. Under this view, agents and skills play complementary roles: agents handle high-level reasoning and planning, while skills form the operational layer that enables reliable, reusable, and composable execution. Skills are therefore central to the scalability, robustness, and maintainability of modern agent systems. We organize the literature around four stages of the agent skill lifecycle — representation, acquisition, retrieval, and evolution — and review representative methods, ecosystem resources, and application settings across each stage. We conclude by discussing open challenges in quality control, interoperability, safe updating, and long-term capability management.

### 中文翻译
基于大语言模型（LLM）的智能体——通过工具、记忆和结构化交互进行推理、规划和行动——正成为一种自动化复杂工作流的有前景范式。OpenClaw 和 Claude Code 等近期系统代表了从被动响应生成到主动任务执行的广泛转变。然而，随着智能体走向开放世界、真实场景的部署，为每个任务从头开始推理和调用底层工具变得越来越低效、易错且难以维护。本综述从 **agent skills** 的视角审视这一挑战，将 agent skills 定义为**可重用的过程性工件**，在任务特定约束下协调工具、记忆和运行时上下文。在这种视角下，智能体和技能扮演互补角色：智能体负责高层推理和规划，技能构成操作层，使执行可靠、可重用、可组合。技能因此成为现代智能体系统可扩展性、鲁棒性和可维护性的关键。本文围绕 agent skill 生命周期的四个阶段——**表示（representation）、获取（acquisition）、检索（retrieval）和进化（evolution）**——组织文献，系统回顾了各阶段的代表性方法、生态资源和应用场景。最后讨论了质量控制、互操作性、安全更新和长期能力管理等开放挑战。

## 1. 解决什么问题？

### 背景
现在的 AI 智能体（如 Claude Code、OpenClaw、Manus）已经不是"问答机器人"了——它们能调用工具、读写文件、操作浏览器、执行代码。但问题是：每遇到一个新任务，智能体都得从零开始思考怎么做，每一步都要调用底层工具（比如"点这个按钮"、"写这段代码"）。这就像让一个厨师每次做饭都从"如何用刀"和"如何开火"开始想——效率极低，还容易出错。

**Agent Skills** 就是解决这个问题的方案：把"怎么做"封装成可重用的技能模块。比如一个"发送邮件"的技能，包含调用邮件 API、填入收件人、写正文、发送等一系列步骤。智能体下次要发邮件时，直接调用这个技能就行，不用再一步步想。

### 问题是什么
过去两年（2024-2026），agent skill 领域出现了大量论文和方法，但存在几个核心问题：

1. **概念混乱**：什么是"skill"？有的论文叫它"procedure"（过程）、有的叫"tool"（工具）、有的叫"workflow"（工作流），同一概念不同术语，让人困惑。
2. **各自为政**：每个系统用自己的方式定义、存储、调用技能，没有统一框架。
3. **缺少全景图**：研究者们知道自己在做 skill 的某一部分（比如"怎么生成技能"或"怎么检索技能"），但没人把整个 skill 生命周期串起来讲清楚。
4. **生态碎片化**：ClawHub、Skills.Rest、OpenClaw 等平台各自管理技能，但技能之间如何互操作、如何保证质量，没有标准。

**这篇综述的核心贡献就是：第一次系统性地把 agent skills 讲清楚——定义它是什么、分类有哪些、技术怎么做的、还有什么挑战没解决。**

## 2. 用了什么方法？（综述框架）

### 核心思想
这是一篇 **综述论文**，不是技术方法论文。它的核心贡献是提出了一个 **agent skill 生命周期的四阶段框架**，把 172 篇相关论文按这个框架分类整理，并总结了每个阶段的关键技术、代表方法和未解决挑战。

### 四阶段生命周期框架

#### 阶段一：Skill Representation（技能表示）
技能如何被编码和存储？

| 表示方式 | 描述 | 代表工作 |
|---------|------|---------|
| **自然语言（NL）** | 用纯文本描述步骤，如 Markdown 或 YAML 格式的指令 | Claw、OpenClaw、AutoGPT |
| **代码** | 用 Python/TypeScript 等编程语言实现，可执行 | Claude Code、GPT Actions、LangChain tools |
| **结构化格式** | 用 JSON/YAML 描述输入输出、触发条件、执行步骤 | SkillCraft、COLLEGUE.SKILL、EvoAgent |
| **图结构** | 用 DAG 或图表示技能间的依赖和执行顺序 | HiSkill、Hierarchical Skill Graphs |
| **隐式表示** | 技能不显式编码，而是嵌入在模型权重中 | Voyager、Skill-it!、Self-Play |

#### 阶段二：Skill Acquisition（技能获取）
技能如何从各种来源中学习得到？

![[2605.07358_skill_obtain_page1.png|907]]

> 图1：Skill Acquisition 的分类框架，涵盖从 trace 蒸馏、demonstration 学习、自然语言交互等多个获取途径。

| 获取方式 | 来源 | 代表工作 |
|---------|------|---------|
| **从轨迹/经验提取** | Agent 执行历史中提取可重用模式 | Trace2Skill、SkillRise、ExpeL、ReasoningBank |
| **从示范学习** | 人类或系统示范 | Voyager、Ghost in the Minecraft |
| **从自然语言交互** | 用户通过对话描述技能 | EvoAgent、MIND-Skill、SkillCraft |
| **从现有知识蒸馏** | 从专家知识库或文档中萃取 | COLLEGUE.SKILL、AgentDistill |
| **代码生成** | LLM 直接生成技能代码 | SkillCraft、CODESKILL、Progressive Agent Skill Generation |
| **从现有技能衍生** | 基于已有技能组合/修改出新技能 | MetaSkill-Evolve、Skill Self-Play |

#### 阶段三：Skill Retrieval（技能检索）
给定一个任务，如何从技能库中选出最合适的技能？

![[2605.07358_retrieval_workflow_page1.png|700]]

> 图2：技能检索的工作流，包括查询构建、匹配、排序、选择等步骤。

| 检索方式 | 描述 | 代表工作 |
|---------|------|---------|
| **语义检索** | 用 embedding 做语义匹配 | OpenAI embeddings、SkillLibrary |
| **基于规则** | 按关键词/标签/分类匹配 | ClawHub、Skills.Rest |
| **LLM 路由** | 用 LLM 判断选哪个技能 | EvoAgent、OpenClaw |
| **混合检索** | 语义 + 规则 + LLM 多阶段 | SkillCraft、Retrieval-Augmented LLM Agents |
| **图遍历** | 在技能依赖图中搜索 | HiSkill |

#### 阶段四：Skill Evolution（技能进化）
技能如何随着使用而持续改进？

![[2605.07358_skill_evo_page1.png|700]]

> 图3：Skill Evolution 的框架图，展示技能如何在闭环中持续优化。

| 进化方式 | 描述 | 代表工作 |
|---------|------|---------|
| **基于反馈** | 用户反馈驱动技能优化 | EvoAgent、SkillRevise、SkillRise |
| **基于轨迹** | 从执行轨迹中自我改进 | MetaSkill-Evolve、Self-Play、SESA |
| **基于记忆** | 结合记忆机制持续积累 | MUSE-Autoskill、Agent Workflow Memory |
| **联邦进化** | 多用户协作进化 | FederatedSkill |
| **安全视角** | 进化过程中的安全问题 | Query-Only Backdoor Attacks、RouteGuard、HarmfulSkillBench |

### 应用场景

![[2605.07358_application_scenarios_page1.png|700]]

> 图4：Agent Skills 的应用场景分布，涵盖软件开发、科学发现、机器人操作等领域。

覆盖的主要应用领域：
- **软件工程**：代码生成、Bug 修复、测试
- **科学发现**：数据分析、实验设计、文献综述
- **机器人操作**：物体抓取、导航、装配
- **办公自动化**：邮件处理、文档管理、工作流编排
- **金融**：交易分析、报告撰写、风险控制

### 统计视角

![[2605.07358_number_of_papers_page1.png|700]]

> 图5：Agent Skills 领域论文数量的增长趋势，2025-2026 年呈爆发式增长。

![[2605.07358_number_of_skills_page1.png|700]]

> 图6：各技能库/平台中技能数量的统计。

### 关键创新（作为综述）
1. **首次提出统一的 agent skill 定义** — 将 agent skill 定义为"在任务约束下协调工具、记忆和运行时上下文的可重用过程性工件"，区别于传统的 tool、workflow、procedure 等概念。
2. **四阶段生命周期框架** — 表示→获取→检索→进化，覆盖了技能从创建到持续改进的全链路，为后续研究提供了清晰的分类坐标系。
3. **172 篇论文的系统分类** — 将分布在 AI、CV、NLP、Robotics 等领域的论文按统一框架归类，揭示出领域全貌。
4. **生态资源汇聚** — 整理了开源技能库（ClawHub、Skills.Rest）、平台（OpenClaw、Manus）和商业系统（Claude Code、GPT Actions），并建立了 GitHub 资源汇总。

## 3. 论文覆盖范围（作为综述的"实验"）

### 覆盖的论文总量
- **172 篇参考文献**，涵盖 2022-2026 年的主要工作
- 涵盖 10+ 个顶级会议/期刊（ICLR、NeurIPS、ACL、CVPR、ICML、AAAI 等）

### 覆盖的论文类型分布

| 类型 | 数量（估计） | 代表工作 |
|------|------------|---------|
| 基础 Agent 框架 | ~20 | ReAct、AutoGPT、LangChain、Generative Agents |
| 技能表示 | ~15 | Voyager、Skill-it!、SkillCraft |
| 技能获取/生成 | ~40 | Trace2Skill、MIND-Skill、SkillRise、CODESKILL |
| 技能检索 | ~15 | Retrieval-Augmented LLM Agents、SkillLibrary |
| 技能进化 | ~35 | MetaSkill-Evolve、SESA、MUSE-Autoskill、EvoAgent |
| 技能安全 | ~10 | RouteGuard、HarmfulSkillBench、Backdoor Attacks |
| 技能评测 | ~10 | SkillLearnBench、ContinualSkillBench、EvoClawBench |
| 应用 | ~20 | 代码、科学、机器人、金融、办公 |

### 生态资源统计

![[2605.07358_skill_example_page1.png|700]]

> 图7：Skill 示例，展示一个典型技能的结构化表示。

![[2605.07358_history_page1.png|700]]

> 图8：Agent Skills 发展历史时间线，从早期的 prompting 到现代的 skill 生态系统。
