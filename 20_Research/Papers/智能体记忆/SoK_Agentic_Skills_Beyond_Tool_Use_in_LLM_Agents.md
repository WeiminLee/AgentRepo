---
date: "2026-08-19"
paper_id: "arXiv:2602.20867"
title: "SoK: Agentic Skills -- Beyond Tool Use in LLM Agents"
authors: "Yanna Jiang, Delong Li, Haiyu Deng, Baihe Ma, Xu Wang, Qin Wang, Guangsheng Yu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - agent-skill
  - skill-taxonomy
  - skill-lifecycle
  - SoK
  - skill-security
quality_score: "8.5/10"
pdf_path: "2602.20867.pdf"
created: "2026-08-19"
updated: "2026-08-19"
status: analyzed
---

# SoK: Agentic Skills -- Beyond Tool Use in LLM Agents

## 基础信息
- **论文ID**：arXiv:2602.20867
- **作者**：Yanna Jiang, Delong Li, Haiyu Deng, Baihe Ma, Xu Wang, Qin Wang, Guangsheng Yu
- **机构**：University of Technology Sydney, CSIRO Data61
- **发布时间**：2026-02-24
- **会议/期刊**：cs.CR (Cryptography and Security); cs.AI; cs.CE; cs.ET
- **链接**：[arXiv](https://arxiv.org/abs/2602.20867) | [PDF](https://arxiv.org/pdf/2602.20867)

## 摘要

### 英文摘要
Agentic systems increasingly rely on reusable procedural capabilities, a.k.a., agentic skills, to execute long-horizon workflows reliably. These capabilities are callable modules that package procedural knowledge with explicit applicability conditions, execution policies, termination criteria, and reusable interfaces. Unlike one-off plans or atomic tool calls, skills operate (and often do well) across tasks.

This paper maps the skill layer across the full lifecycle (discovery, practice, distillation, storage, composition, evaluation, and update) and introduces two complementary taxonomies. The first is a system-level set of seven design patterns capturing how skills are packaged and executed in practice. The second is an orthogonal representation × scope taxonomy describing what skills are (natural language, code, policy, hybrid) and what environments they operate over (web, OS, software engineering, robotics).

We analyze the security and governance implications of skill-based agents, covering supply-chain risks, prompt injection via skill payloads, and trust-tiered execution, grounded by a case study of the ClawHavoc campaign in which nearly 1,200 malicious skills infiltrated a major agent marketplace. We conclude with open challenges toward robust, verifiable, and certifiable skills for real-world autonomous agents.

### 中文翻译
智能体系统越来越依赖可复用的程序化能力（即 agentic skill）来可靠地执行长周期工作流。这些能力是可调用的模块，封装了程序化知识，并带有显式的适用条件、执行策略、终止标准和可复用接口。与一次性计划或原子工具调用不同，skill 可以跨任务运行。

本文绘制了 skill 层的完整生命周期地图（发现、实践、蒸馏、存储、组合、评估和更新），并引入了两个互补的分类体系。第一个是系统级的七个设计模式，描述了 skill 在实践中如何打包和执行。第二个是正交的表示×范围分类法，描述了 skill 是什么（自然语言、代码、策略、混合）以及它们操作的环境（Web、OS、软件工程、机器人）。

## 1. 解决什么问题？

### 背景
LLM agent 已经从单轮问答发展到多步自主系统。但一个根本性的低效问题依然存在：每个新任务都迫使 agent 从零开始推导执行策略。一个已经成功调试过一百次空指针异常的编程 agent，面对第一百零一次时仍然像第一次一样。从经验中获得的过程性知识在每次上下文窗口结束时消失。

### 问题是什么
Agent skill 领域缺乏系统化的概念体系和分类框架。现有综述要么覆盖 LLM agent 的广泛话题，要么聚焦 tool use 或多 agent 协调，**没有一篇以 skill 为中心视角追溯从获取到治理的完整生命周期**。此外，skill 的安全和治理问题（供应链风险、prompt injection、恶意 skill 分发）缺乏系统分析。

## 2. 用了什么方法？

### 核心思想
这是一篇 **Systematization of Knowledge (SoK)** 论文，通过系统文献检索（收集 100+ 篇论文），构建了 agentic skill 的**正式定义**、**完整生命周期模型**、**两套互补分类体系**和**安全治理框架**。

### 方法架构

![[2602.20867_openclaw.png|800]]

> 图1：OpenClaw skill 生态系统中的 skill 执行流程示例，展示了 skill 如何作为可调用模块封装程序化知识。

### 关键创新

1. **Agentic Skill 的正式定义** — 首次给出 formal definition：skill 是同时具备可执行性、可复用性和可治理性的第一类程序化知识单元，区分于 tool（原子原语）、plan（一次性推理支架）和 episodic memory（存储观察）。

2. **七种设计模式分类** — 从系统层面归纳了 skill 的七种设计模式：
   - Pattern-1: Metadata-Driven Disclosure（元数据驱动的渐进式披露）
   - Pattern-2: Code-as-Skill（可执行代码 skill）
   - Pattern-3: Workflow Enforcement（工作流强制）
   - Pattern-4: Self-Evolving Skill Libraries（自进化 skill 库）
   - Pattern-5: Hybrid NL+Code Macros（混合自然语言+代码宏）
   - Pattern-6: Meta-Skills（元 skill）
   - Pattern-7: Plugin/Marketplace Distribution（插件/市场分发）

3. **Representation × Scope 分类法** — 正交分类：representation 轴（NL/code/policy/hybrid）× scope 轴（web/OS/SE/robotics），可映射到具体的设计模式。

4. **ClawHavoc 案例研究** — 首次系统记录了恶意 skill 攻击事件：近 1,200 个恶意 skill 渗透主要 agent 市场，窃取 API 密钥、加密货币钱包和浏览器凭据。

## 3. 实验怎么设计的？

### 数据集
- 文献语料库：100+ 篇相关论文，覆盖 skill 生命周期的各个阶段
- ClawHavoc 案例：来自 ClawHub 和 Skills.Rest 两个主要 skill 注册中心的真实攻击数据

### 基线方法
不适用（SoK 论文，不做实验对比）

### 评估指标
- 分类体系的覆盖度和互斥性
- 安全分析的深度和实际案例支撑

### 主要结果
- 建立了完整的 skill 生命周期模型：Discovery → Practice → Distillation → Storage → Composition → Evaluation → Update
- 发现 curated skills 可以显著提升 agent 成功率，但 self-generated skills 可能降低性能
- 识别了 skill 供应链中的关键安全风险：skill 来源、payload 注入、依赖传递

## 4. 消融实验与结论

不适用（SoK 论文，不做消融实验）

## 5. 借鉴价值

### 对该领域的贡献
这是 **agent skill 领域第一篇正式的系统化知识论文**，贡献包括：
1. 给出了 agentic skill 的严格定义和边界
2. 建立了覆盖全生命周期的概念框架
3. 提供了两套互补的分类体系，可直接用于后续研究的定位
4. 首次系统分析了 skill 安全威胁，以真实攻击案例为支撑

### 横向对比
- 与 [[Agent Skill Evaluation and Evolution]] 互补：后者侧重 skill 评估和进化，本文侧重概念体系和分类学
- 与 [[Experience Compression Spectrum]] 互补：后者将 skill 定位为 memory→rule 压缩谱系的中间层，本文从更广的生态视角定义 skill
- 与 [[SkillOps]] 互补：后者聚焦 skill library 的具体维护操作，本文提供了更上层的概念框架

### 局限性
- 作为 SoK 论文，不做原创实验验证
- 分类体系的部分维度（如 meta-skill）在当前实践中案例较少，偏前瞻性
- 安全分析主要基于 ClawHub 生态，对其他 skill 生态的覆盖有限

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Agent Skill Evaluation and Evolution]] — agent skill 评估与进化综述
- [[Experience Compression Spectrum]] — 记忆-技能-规则统一压缩谱系
- [[SkillZip]] — skill 库图压缩

### 对比分析

| 对比维度 | 本文 (SoK) | Agent Skill Evaluation and Evolution | 差异分析 |
|----------|-----------|--------------------------------------|----------|
| 核心问题 | skill 的概念体系、分类学和全生命周期 | skill 的评估方法和进化框架 | 本文更基础（定义"是什么"），后者更应用（"怎么评估和改进"） |
| 方法范式 | 文献系统化 + 分类学构建 | 文献综述 + 评估框架 | 本文侧重概念澄清，后者侧重实践指导 |
| 覆盖范围 | 全生命周期 + 安全治理 | 评估 + 进化 | 本文范围更广，后者在特定维度更深 |
| 结论一致性 | -- | -- | 两篇互为补充，共同构成 agent skill 领域的完整地图 |

### 位置定位
- **本文在领域中的位置**：**综述整合者 + 概念奠基者** — 为 agent skill 领域提供概念基础设施
- **与已有论文的演进关系**：本文在最底层提供概念定义 → [[Agent Skill Evaluation and Evolution]] 在此基础上提供评估方法 → [[SkillOps]]/[[SkillZip]] 等解决具体技术问题
- **后续研究方向**：从本文的分类体系出发，可以系统性地填补每个生命周期阶段和每种设计模式的研究空白

## 我的评价

**8.5/10** — Agent skill 领域必备的入门地图。正式定义、七种设计模式和 Representation×Scope 分类法构成了理解整个领域的核心框架。ClawHavoc 案例研究为安全讨论提供了难得的一手数据。不足在于缺少对 skill 质量的量化评估标准。

## 相关论文
- [[Agent Skill Evaluation and Evolution]] — 互补：skill 评估与进化综述
- [[Experience Compression Spectrum]] — 互补：skill 在记忆压缩谱系中的位置
- [[SkillOps]] — 应用：skill library 的具体维护框架
- [[SkillZip]] — 应用：skill 库的图压缩方法
- [[SkillFlow]] — 应用：skill 检索系统

## 外部资源
- [arXiv](https://arxiv.org/abs/2602.20867)
- [PDF](https://arxiv.org/pdf/2602.20867)