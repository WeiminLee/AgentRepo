---
date: "2026-08-10"
paper_id: "2605.10990"
title: "Skill Drift Is Contract Violation: Proactive Maintenance for LLM Agent Skill Libraries"
authors: "Linfeng Fan, Yuan Tian, Ziwei Li, Zhiwu Lu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill维护
  - skill治理
  - 合约检测
quality_score: "8.8/10"
related_papers:
  - "Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries"
  - "Ratchet_How_Reliable_Must_an_LLM_Judge_Be_to_Retire_a_Skill"
  - "SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# Skill Drift Is Contract Violation: Proactive Maintenance for LLM Agent Skill Libraries

## 基础信息
- **论文ID**：2605.10990
- **作者**：Linfeng Fan, Yuan Tian, Ziwei Li, Zhiwu Lu
- **机构**：--
- **发布时间**：2026-05-09
- **会议/期刊**：cs.SE（Software Engineering）
- **链接**：[arXiv](https://arxiv.org/abs/2605.10990) | [PDF](https://arxiv.org/pdf/2605.10990)

## 摘要

### 英文摘要
LLM agents increasingly rely on reusable skill libraries, but these skills silently decay as the external services, packages, APIs, and configurations they reference evolve. Existing monitors detect such changes at the wrong granularity: they observe values, not the role those values play in a skill. A version string in a comment is noise; the same string in a pinned dependency is an operational obligation. We formulate skill drift as contract violation and introduce SGName, which extracts executable environment contracts from skill documents and validates only those role-bearing assumptions against known or live conditions. This distinction turns noisy monitoring into a precision-first maintenance signal. Contract-free CI probes produce 40% false positives, while SGName raises zero false alarms over 599 no-drift and hard-negative cases (Wilson 95% CI [0,0.6]%). In known-drift verification, SGName achieves 100% precision and 76% recall with the strongest backbone; in a pre-registered study over 49 real skills, it discovers live drift with 86% conservative precision. Violated contracts also make repair actionable, improving one-round success from 10% without localization to 78%. We release DBName, an 880-pair benchmark for skill degradation.

### 中文翻译
LLM agent 越来越依赖可复用的 skill 库，但这些 skill 会随着外部服务、包、API 和配置的演进而悄然退化。现有监控工具的错误粒度在于：它们观察值，但不观察这些值在 skill 中扮演的角色。注释中的版本号是噪音，但 pinned dependency 中的同一个版本号就是操作义务。本文将 skill drift 重新定义为"合约违反"，从 skill 文档中提取可执行的环境合约，只验证那些承载角色假设的条件。无合约的 CI 探针产生 40% 误报，而 SGName 在 599 个无 drift 和 hard-negative 案例中零误报。在已知 drift 验证中，SGName 达到 100% 精度和 76% 召回率。

## 1. 解决什么问题？

### 背景
Skill 库中的 skill 会随时间退化——因为它们依赖的外部服务、API、包、配置会变化。比如一个 skill 说"使用 requests v2.28"，半年后 v2.28 的某个接口变了，skill 就坏了。但现有监控工具把所有版本号都当成同等重要的信号，导致大量误报。

### 问题是什么
**核心问题**：如何区分 skill 文档中的"关键假设"和"无关信息"？同一个版本号，写在注释里是噪音，写在 pinned dependency 里是义务。现有方法无法区分这两种角色。

## 2. 用了什么方法？

### 核心思想
将 skill drift 重新定义为"合约违反"（contract violation）：从 skill 文档中提取"可执行环境合约"（executable environment contracts），只验证那些真正承载角色假设的条件。一个版本号在注释中是噪音，在 pinned dependency 中就是合约条款。

### 关键创新
1. **合约抽象** — 将 skill 的假设建模为可执行合约，区分"角色承载"和"无关信息"
2. **零误报监控** — 在 599 个案例中零误报，对比无合约的 CI 探针 40% 误报率
3. **可操作的修复** — 违反合约后能定位到具体问题，修复成功率从 10% 提升到 78%
4. **Skill Degradation Benchmark** — 发布 880 对 skill 退化基准

## 3. 实验怎么设计的？

### 主要结果
- 无合约 CI 探针：40% 误报率
- SGName（本文方法）：在 599 个无 drift 和 hard-negative 案例中零误报（Wilson 95% CI [0,0.6]%）
- 已知 drift 验证：100% 精度，76% 召回率
- 49 个真实 skill 的预注册研究：86% 保守精度
- 修复成功率：无定位 10% → 有定位 78%

## 4. 借鉴价值

### 横向对比
与 [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] 对比：
- Library Drift 诊断并描述了 skill 库退化的现象
- Skill Drift 提出具体的维护方案——合约检测 + 精确定位
- 两者构成"诊断 + 维护"的完整链条

### 位置定位
- **本文在领域中的位置**：skill 维护的操作化方案提供者
- **与已有论文的演进关系**：从"发现 skill 退化"（Library Drift）→ "精确检测退化"（本文）→ "退休不可用的 skill"（Ratchet）

## 我的评价

**8.8/10** — 将 skill 维护从"被动监控"变为"主动合约检测"的标杆工作。零误报的实证结果非常有说服力。与 Library Drift 和 Ratchet 构成 skill 治理的完整技术栈。

## 相关论文
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 诊断 skill 退化
- [[Ratchet_How_Reliable_Must_an_LLM_Judge_Be_to_Retire_a_Skill]] — skill 退休机制
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents]] — skill 安全

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.10990) | [PDF](https://arxiv.org/pdf/2605.10990)