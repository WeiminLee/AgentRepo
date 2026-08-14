---
date: "2026-08-10"
paper_id: "2607.18970"
title: "Skillware: A Software Ontology and Engineering Lifecycle for Persistent Behavioral Artifacts"
authors: "Haodi Fan, Zucong Lan"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill本体论
  - skill工程化
  - skill生命周期
quality_score: "8.5/10"
related_papers:
  - "Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries"
  - "SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries"
  - "SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# Skillware: A Software Ontology and Engineering Lifecycle for Persistent Behavioral Artifacts

## 基础信息
- **论文ID**：2607.18970
- **作者**：Haodi Fan, Zucong Lan
- **机构**：--
- **发布时间**：2026-07-21
- **会议/期刊**：cs.SE（Software Engineering）
- **链接**：[arXiv](https://arxiv.org/abs/2607.18970) | [PDF](https://arxiv.org/pdf/2607.18970) | [Code](https://github.com/MetaInFLow/skillware-patterns)

## 摘要

### 英文摘要
Agent Skills have become persistent behavioral artifacts across independent AI agent systems. They combine natural-language task specifications with metadata and optional references, scripts, assets, hooks, package manifests, tests, and companion interfaces. Existing studies explain how Skills are specified, executed, maintained, and evolved, but lack an ontology that defines these artifacts as independent software objects. This paper introduces Skillware as the software abstraction that extends software engineering to persistent Behavioral Artifacts in agent systems. A Skill Artifact specifies reusable task behavior; a Skillware Unit manages that artifact as software through an independent identity and lifecycle. A compatible Agent Host activates the unit for runtime interpretation. Three necessary conditions operationalize category membership: behavioral primacy, independent software identity, and an Agent Host execution relationship. Lifecycle Continuity records whether the same unit identity persists through update, maintenance, rollback, and removal.

### 中文翻译
Agent Skill 已成为跨独立 AI agent 系统的持久化行为制品。它们结合了自然语言任务规约、元数据和可选的引用、脚本、资源、钩子、包清单、测试和配套接口。现有研究解释了 Skill 如何被指定、执行、维护和演化，但缺乏一个将这些制品定义为独立软件对象的本体论。本文引入 Skillware 作为软件抽象，将软件工程扩展到 agent 系统中的持久化行为制品。

## 1. 解决什么问题？

### 背景
Skill 在 agent 系统中无处不在，但缺乏统一的定义——不同的系统对 skill 有不同的理解：有的把 skill 当 prompt，有的当代码，有的当配置文件。这种混乱导致 skill 难以跨系统复用、难以维护、难以演化。

### 问题是什么
**核心问题**：需要一个统一的 skill 本体论，将 skill 定义为"独立的软件制品"，并赋予其完整的软件工程生命周期。

## 2. 用了什么方法？

### 核心思想
提出 Skillware 本体论，包含三个层次：
1. **Skill Artifact**：可复用的任务行为规约
2. **Skillware Unit**：将 artifact 作为软件管理的独立单元（有身份和生命周期）
3. **Agent Host**：执行 skillware 的运行时环境

三个必要条件：行为优先性、独立软件身份、Agent Host 执行关系。

### 关键创新
1. **Skillware 本体论** — 首次将 skill 定义为独立的软件制品
2. **生命周期连续性** — 记录 skill 的更新、维护、回滚、删除是否保持同一身份
3. **大规模实证** — 分析了 138,133 条 skill.md 记录和 20,556 个仓库

## 3. 借鉴价值

### 横向对比
与 [[Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries]] 对比：
- Survey 提供 skill 生命周期的分类学
- Skillware 提供本体论和工程化框架
- 前者是"描述"，后者是"定义"

### 位置定位
- **本文在领域中的位置**：skill 工程化的本体论基础
- **后续研究方向**：基于 Skillware 本体论设计统一的 skill 管理平台

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries]] — skill 生命周期调查
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries]] — skill 库压缩
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents]] — skill 安全

### 对比分析

| 对比维度 | Skillware | Dynamic Survey | 差异分析 |
|----------|-----------|---------------|----------|
| 核心输出 | 本体论定义 | 分类学描述 | 定义 vs 描述 |
| 方法 | 概念分析 + 实证 | 文献综述 | 建构 vs 整理 |
| 应用 | 工程化指导 | 理解现状 | 规范 vs 描述 |

### 位置定位
- **本文在领域中的位置**：skill 工程化的本体论基础
- **与已有论文的演进关系**：从"描述 skill 生命周期"（Survey）→ "定义 skill 本体论"（Skillware）
- **后续研究方向**：基于 Skillware 构建统一的 skill 管理平台

## 我的评价

**8.5/10** — 为 skill 工程化提供了亟需的本体论基础。大规模实证增加了说服力。但偏理论框架，缺少具体的工程实现验证。

## 相关论文
- [[Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries]] — 对比：分类学 vs 本体论
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries]] — 相关：skill 库管理
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents]] — 相关：skill 安全

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.18970) | [PDF](https://arxiv.org/pdf/2607.18970) | [Code](https://github.com/MetaInFLow/skillware-patterns)