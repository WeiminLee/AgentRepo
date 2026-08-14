---
date: "2026-08-07"
paper_id: "arXiv:2606.10813"
title: "RedAct: Redacting Agent Capability Traces for Procedural Skill Protection"
authors: "Shuwen Xu, Zhitao He, Yi R. Fung"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - trace-security
  - privacy
  - watermarking
  - 轨迹脱敏
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# RedAct: Redacting Agent Capability Traces for Procedural Skill Protection

## 基础信息
- **论文ID**：arXiv:2606.10813
- **作者**：Shuwen Xu, Zhitao He, Yi R. Fung
- **机构**：--
- **发布时间**：2026-06-09
- **会议/期刊**：arXiv (cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2606.10813) | [PDF](https://arxiv.org/pdf/2606.10813)

## 摘要

### 英文摘要
Users rely on execution traces to observe agent behavior, diagnose failures, and ensure accountability. These traces contain rich procedural detail, including tool invocations, intermediate decisions, and error-recovery logic. Yet this detail can expose private procedural skills, allowing downstream methods to recover key formulas, thresholds, and strategies without access to model weights or skill files. To quantify this risk and evaluate protection, we construct CapTraceBench, a benchmark of 75 specialized long-horizon tasks and 154 curated skills across seven domains. We also introduce RedAct, a protected trace release framework that localizes protected key information, rewrites traces while preserving verifier-critical evidence, and embeds behavioral watermarks for downstream provenance analysis. Across representative trace reuse methods, RedAct reduces normalized skill transfer (NST) from 44.7-67.1% on raw traces to below the no-skill baseline, while preserving audit evidence. Its standalone behavioral watermarks reach 93.6-100.0% true detection with a false alarm rate of at most 1.9%.

### 中文翻译
用户依赖执行轨迹来观察智能体行为、诊断失败、保证可问责性。这些轨迹包含丰富的程序性细节（工具调用、中间决策、错误恢复逻辑），但也会暴露**私有程序性技能**——下游方法无需模型权重或技能文件就能重建关键公式、阈值和策略。为量化风险并评估防护，作者构建 **CapTraceBench**：75 个专业长程任务、7 个领域 154 个精选技能。并提出 **RedAct**——受保护轨迹发布框架：定位受保护关键信息、在保留验证器关键证据前提下重写轨迹、嵌入行为水印供下游溯源。在代表性轨迹复用方法上，RedAct 把归一化技能迁移率（NST）从原始轨迹的 44.7–67.1% 压到**无技能基线以下**，同时保留审计证据；独立行为水印达到 93.6–100.0% 真检测率、误报率 ≤1.9%。

## 1. 解决什么问题？

### 背景
公开的 agent 执行轨迹（tool calls、中间决策、错误恢复逻辑）是调试和问责的重要依据。但本领域（如用户的 trace→skill 课题、库内 SigLeak）已证明：**从轨迹就能逆推出私有程序性技能**——关键公式、阈值、策略。也就是说，公开轨迹本身就是一个"安全接口"，泄露了不该泄露的能力。

### 问题是什么
这是 trace→skill 的**安全反面**：用户/企业的目标恰恰是"从轨迹提技能"，但被攻击方也能用同样方法扒走**别人的私有技能**。矛盾在于：
1. 轨迹必须保留**验证器关键证据**（用于审计问责），不能随意删。
2. 但又要防止**程序性能力泄露**（key info 被下游重建）。
3. 还要能**溯源**（万一泄露了，知道是谁的轨迹/哪次泄露）。

现有方法没法同时满足这三者。RedAct 的目标是：**选择性脱敏，把能力泄露压到无技能基线以下，同时保留审计证据、并内嵌可溯源水印。**

## 2. 用了什么方法？

### 核心思想
RedAct = 定位受保护关键信息 → 重写轨迹（保留验证器关键证据）→ 嵌入行为水印。核心是"**选择性脱敏**"而非"整条删除"：既要让恶意下游无法恢复技能，又要让审计方仍能验证，还要提供溯源能力。

### 方法架构
![[fig2_pipeline.pdf|800]]

> 图1：RedAct 框架。执行轨迹 → 定位受保护 key info → 重写（保留 verifier 关键证据）→ 嵌入行为水印 → 受保护轨迹发布。下游 trace-reuse 方法无法恢复技能，审计证据保留，水印支持溯源。

### 关键创新
1. **选择性脱敏而非整删** — 只脱敏受保护关键信息，保留验证器关键证据，兼顾"防泄露"与"可审计"。
2. **CapTraceBench** — 首个量化"轨迹→技能泄露风险"的基准（75 任务 / 154 技能 / 7 领域），给防御提供评测标尺。
3. **行为水印** — 内嵌可溯源标记，泄露后能定位来源；独立水印检测率 93.6–100%、误报 ≤1.9%。

## 3. 实验怎么设计的？

### 数据集
- **CapTraceBench 基准**：75 个专业长程任务、154 个精选技能、跨 7 个领域。

### 基线 / 对照
- 代表性 trace-reuse 方法（如 SKILL-DISCO 类从轨迹提技能的方法）。
- 对照：原始未脱敏轨迹 vs RedAct 脱敏后轨迹。

### 评估指标
- **NST（Normalized Skill Transfer）**：下游从轨迹恢复技能的能力（越低越好）。
- 审计证据保留率。
- 水印检测率 / 误报率。

### 主要结果
- RedAct 把 NST 从原始轨迹的 **44.7–67.1%** 降到**无技能基线以下**（即脱敏后下游几乎无法恢复技能）。
- 审计证据保留（脱敏不破坏问责）。
- 独立行为水印：**93.6–100.0%** 真检测率，误报率 ≤1.9%。

## 4. 消融实验与结论

### 消融设计
分别验证：脱敏粒度（整删 vs 选择性）、关键信息定位策略、水印强度对"防泄露 vs 保审计"的权衡。

### 关键结论
**选择性脱敏**是平衡点：既能压技能泄露到无技能基线以下，又不牺牲审计证据；水印提供独立的溯源保障。

## 5. 借鉴价值

### 对该领域的贡献
重新定义"公开 agent 轨迹是安全接口"，给出可量化的泄露风险（CapTraceBench）和可用的防护手段（RedAct 选择性脱敏 + 水印）。对本课题（trace→skill）是**必要的能力边界思考**：技能可以被提取，因此也要能被保护。

### 横向对比
- 相比库内 **SigLeak**（推理专有技能）：SigLeak 展示"能扒"，RedAct 提供"怎么防"，一攻一守，互为镜像。
- 相比 trace→skill 方法（SKILL-DISCO 等）：那些是"最大化利用轨迹"，RedAct 是"最小化泄露轨迹"，同一片数据的两面。

### 局限性
- 只覆盖 7 领域 154 技能，跨域泛化待验证。
- 水印可能被强重建/去噪方法消除。
- 不解决"合法用户如何安全共享轨迹"的完整流程。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories|SigLeak]] — 从执行轨迹推断专有技能
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 从 trace 蒸馏技能

### 对比分析
| 对比维度 | 本文 (RedAct) | SigLeak | SKILL-DISCO | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 防止轨迹泄露私有技能 | 从轨迹推断专有技能 | 从轨迹蒸馏可复用技能 | **RedAct 是防御侧，后两者是攻击/利用侧** |
| 方法范式 | 选择性脱敏+水印 | 技能推断 | 模式挖掘+编译 | 攻防镜像 |
| 目标 | 压低 NST 到无技能基线 | 最大化技能恢复 | 最大化技能复用 | 完全相反 |
| 结论一致性 | 轨迹是可泄露的安全接口 | 轨迹可被反推 | 轨迹含丰富技能 | **三者共同确认：轨迹是"能力载体"也是"泄露面"** |

### 位置定位
- **本文在领域中的位置**：trace→skill 的**安全反面 / 防御者**。
- **演进关系**：SigLeak（攻击示范）→ RedAct（防御方案），一条攻防闭环。
- **后续研究方向**：用户做 trace→skill 时，可把 RedAct 作为"合法使用边界"参考；两者结合思考"如何安全地共享/复用技能"。

## 我的评价

**8.0/10** — 为 trace→skill 提供了缺位的安全视角：轨迹既能被提取技能，也能泄露技能，RedAct 的选择性脱敏 + 水印 + CapTraceBench 是扎实的攻防闭环。评测规模有限是主要留白。

## 相关论文
- [[SigLeak_Inferring_Proprietary_Skills_from_Execution_Trajectories|SigLeak]] — 攻击侧镜像，对比关系
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 利用侧，对比关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.10813)