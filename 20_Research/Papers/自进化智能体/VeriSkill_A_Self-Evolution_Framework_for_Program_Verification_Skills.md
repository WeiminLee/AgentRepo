---
date: "2026-08-10"
paper_id: "2607.27733"
title: "VeriSkill: A Self-Evolution Framework for Program Verification Skills"
authors: "Changguo Jia, Tianqi Zhao, Zhiyou Xiao, Weiming Zhang, Minghui Zhou"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill蒸馏
  - trace2skill
  - 程序验证
quality_score: "8.5/10"
related_papers:
  - "SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents"
  - "SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis"
  - "当Skill自进化遇到失败归因"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# VeriSkill: A Self-Evolution Framework for Program Verification Skills

## 基础信息
- **论文ID**：2607.27733
- **作者**：Changguo Jia, Tianqi Zhao, Zhiyou Xiao, Weiming Zhang, Minghui Zhou
- **机构**：Peking University（北京大学）
- **发布时间**：2026-07-30
- **会议/期刊**：cs.AI（Artificial Intelligence）
- **链接**：[arXiv](https://arxiv.org/abs/2607.27733) | [PDF](https://arxiv.org/pdf/2607.27733)

## 摘要

### 英文摘要
Automating program verification with LLM agents requires generating specifications, annotations, auxiliary lemmas, and tool invocations, all of which depend on reusable skills. A natural remedy is skill self-evolution: distilling skills from trajectories and refining them through feedback. However, existing evolution methods struggle with program verification tasks because they cannot reliably identify skill-specific failures or extract actionable signals from opaque verifier feedback. In this paper, we propose VeriSkill, a self-evolution framework built for program verification. It attributes verification failures to skill deficiencies, distills diagnostic signatures into reusable lessons, and iteratively refines candidate skills, admitting only revisions that improve verification performance while preserving program semantics.

### 中文翻译
用 LLM agent 自动化程序验证需要生成规约、注解、辅助引理和工具调用，这些都依赖可复用的 skill。自然的解决思路是 skill 自进化：从 trajectory 中蒸馏 skill 并通过反馈精炼。但现有进化方法在程序验证任务上效果不佳，因为它们无法可靠地识别 skill 特定的失败，也无法从 opaque 的验证器反馈中提取可操作的信号。本文提出 VeriSkill，一个面向程序验证的 skill 自进化框架。它能将验证失败归因于 skill 缺陷，将诊断签名蒸馏为可复用 lessons，并迭代精炼候选 skill，只接受那些既能提升验证性能又保持程序语义的修订。

## 1. 解决什么问题？

### 背景
程序验证是软件工程中的经典难题——让计算机自动证明程序没有 bug。LLM agent 可以帮助自动化这一过程，但需要生成各种辅助材料（规约、注解、引理等），这些都需要可复用的 skill（比如"如何用 Dafny 写循环不变量"）。Skill 自进化（从执行轨迹中提取 skill）是一个自然的选择，但程序验证有一个特殊问题：验证器的反馈极其不透明——它只告诉你"验证失败"，但不会说"是你的 loop invariant 写错了"。

### 问题是什么
现有 skill 自进化方法无法处理程序验证场景，因为：
1. **无法归因**：验证失败时，不知道是哪个 skill 导致的
2. **反馈模糊**：验证器只说"不对"，不说"哪里不对"
3. **语义风险**：修改 skill 可能破坏程序语义（改了一个 skill，其他验证任务反而挂了）

## 2. 用了什么方法？

### 核心思想
VeriSkill 的核心是"失败归因驱动的 skill 蒸馏"：当验证失败时，先判断是哪个 skill 的哪个部分出了问题，把诊断信息提炼成一段"教训"（lesson），然后基于教训修改 skill——最后只接受那些通过了全量回归验证的修改。

### 方法架构

![[veriskill_framework_page1.png|800]]

> 图1：VeriSkill 整体架构。从验证失败归因 → 诊断签名提取 → skill 迭代精炼的完整流程。

### 关键创新
1. **失败归因（Failure Attribution）** — 将验证失败定位到具体 skill 和具体语句，这是程序验证场景的独特需求
2. **诊断签名蒸馏** — 把 opaque 的验证器反馈转化为可读的"lessons"（教训），作为 skill 修改的指导信号
3. **语义保持的精炼** — 只接受能通过回归验证的修改，保证 skill 更新不破坏已有能力
4. **跨验证器泛化** — 在 Dafny、Frama-C、VeriFast 三个不同验证器上均有效

## 3. 实验怎么设计的？

### 数据集
- 多个程序验证基准测试
- 涉及 Dafny、Frama-C、VeriFast 三个验证工具
- 覆盖多种验证任务类型（规格验证、循环不变式、引理生成等）

### 基线方法
- 多种 agent 框架和 LLM 后端
- 无 skill 基线
- 传统 skill 自进化方法

### 评估指标
- **验证通过率**：skill 修改前后验证任务通过率的变化
- **语义保持率**：修改后是否在其他验证任务上引入新错误
- **跨验证器迁移**：skill 在不同验证器间的可迁移性

### 主要结果
- VeriSkill 在所有验证工具上均一致优于基线
- 失败归因显著提升了 skill 修改的准确率
- 语义保持机制有效防止了回归退化

## 4. 消融实验与结论

### 消融设计
- 去掉失败归因模块：验证 skill 修改的盲目性
- 去掉诊断签名蒸馏：验证 lessons 的指导作用
- 去掉回归验证：验证语义保持的必要性

### 关键结论
1. 失败归因是 skill 精炼的关键——没有归因的修改效果大幅下降
2. 诊断签名（lessons）比直接反馈更有效——lessons 提供了可操作的修改方向
3. 回归验证虽然保守，但对程序验证场景至关重要——防止 skill 修改破坏已有能力

## 5. 借鉴价值

### 对该领域的贡献
1. 将 skill 自进化引入程序验证领域，证明其有效性
2. 提出"失败归因→诊断蒸馏→语义保持"的完整 pipeline
3. 跨验证器验证了方法的通用性

### 横向对比
与 [[SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents]] 对比：
- SKILL-KD 做对比式 skill 蒸馏，从正负例对中学习
- VeriSkill 做失败归因式蒸馏，从验证失败的诊断信息中学习
- 两者互补：VeriSkill 适用于有明确反馈信号的场景，SKILL-KD 适用于需要对比学习的场景

### 局限性
1. 依赖验证器能够提供足够的信息用于失败归因
2. 回归验证的计算成本较高
3. 实验集中在程序验证领域，其他领域的泛化性未验证

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents]] — 对比式 skill 蒸馏
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis]] — 盲点诊断驱动的 skill 进化

### 对比分析

| 对比维度 | VeriSkill | SKILL-KD | 差异分析 |
|----------|-----------|----------|----------|
| 蒸馏信号 | 失败归因 → 诊断签名 | 对比式正负例 | 不同信号来源 |
| 应用领域 | 程序验证 | 通用 agent 任务 | VeriSkill 更垂直 |
| 修改验证 | 回归验证保持语义 | 对比损失 | 不同保真机制 |
| 可解释性 | 高（lessons 可读） | 中（embedding 级） | VeriSkill 更透明 |

### 位置定位
- **本文在领域中的位置**：将 skill 自进化扩展到程序验证这一垂直领域，属于领域适配与改进
- **与已有论文的演进关系**：从通用的 skill 蒸馏方法（SKILL-KD）→ 领域特定（程序验证）的 skill 蒸馏方法
- **后续研究方向**：将 VeriSkill 的失败归因思想应用到其他有明确反馈信号的任务领域

## 我的评价

**8.5/10** — 将 skill 自进化成功引入程序验证领域的扎实工作。失败归因 + 诊断蒸馏 + 语义保持的 pipeline 设计完整，实验充分。局限在于领域特定性较强，但方法论本身有借鉴价值。

## 相关论文
- [[SKILL-KD_Contrastive_Skill_Distillation_for_LLM_Agents]] — 对比：通用 vs 领域特定 skill 蒸馏
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis]] — 对比：盲点诊断 vs 失败归因
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents]] — 对比：skill 安全 vs skill 精炼

## 外部资源
- [arXiv 链接](https://arxiv.org/abs/2607.27733)
- [PDF 链接](https://arxiv.org/pdf/2607.27733)
