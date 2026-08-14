---
date: "2026-08-10"
paper_id: "2605.16508"
title: "The Scaling Laws of Skills in LLM Agent Systems"
authors: "Charles Chen, Qiming Yu, Yuhang Gu, Zhuoye Huang, Hanjing Li, Hongyu Liu, Simin Liu, Jinhao Liu, Dengyun Peng, Jiangyi Wang, Zheng Yan, Fanqing Meng, Ethan Qin, Carl Che, Mengkang Hu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill库管理
  - scaling law
  - skill路由
quality_score: "9.2/10"
related_papers:
  - "D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL"
  - "Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries"
  - "SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# The Scaling Laws of Skills in LLM Agent Systems

## 基础信息
- **论文ID**：2605.16508
- **作者**：Charles Chen, Qiming Yu, Yuhang Gu, Zhuoye Huang, Hanjing Li, Hongyu Liu, Simin Liu, Jinhao Liu, Dengyun Peng, Jiangyi Wang, Zheng Yan, Fanqing Meng, Ethan Qin, Carl Che, Mengkang Hu
- **机构**：--
- **发布时间**：2026-05-15
- **会议/期刊**：cs.CL（Computation and Language）
- **链接**：[arXiv](https://arxiv.org/abs/2605.16508) | [PDF](https://arxiv.org/pdf/2605.16508)

## 摘要

### 英文摘要
As agent systems scale, skills accumulate into large reusable libraries, yet their scaling laws remain poorly understood. Across 15 frontier LLMs, 1,141 real-world skills, and over 3M routing or execution decisions, we identify two coupled laws. Routing law: single-step routing accuracy decays logarithmically with library size (R² > 0.97 for all models), with errors progressing from local skill competition to cross-family drift and capture by overly general "black-hole skills". Execution law: before state realization, joint routing is approximately multiplicative, whereas correct execution can improve difficult downstream decisions. A single parameter, the routing logarithmic decay slope, couples the two laws. Law-guided optimization raises held-out routing accuracy from 71.3% to 91.7%, reduces hijack from 22.4% to 4.1%, and improves mean pass rate from 49.3% to 61.6% on ClawBench.

### 中文翻译
随着 agent 系统规模扩大，skill 积累成大型可复用库，但其 scaling laws 仍未被充分理解。跨 15 个前沿 LLM、1141 个真实 skill 和 300 万次路由/执行决策，我们识别出两条耦合的规律。路由定律：单步路由精度随库大小对数衰减（所有模型 R² > 0.97），错误从局部 skill 竞争→跨族漂移→被过度通用的"黑洞 skill"捕获。执行定律：正确执行可以改善下游困难决策。一个参数——路由对数衰减斜率——将两条定律耦合在一起。定律引导的优化将 held-out 路由精度从 71.3% 提升到 91.7%，劫持率从 22.4% 降到 4.1%。

## 1. 解决什么问题？

### 背景
Skill 库会不断增长，但 skill 越多是否越好？直觉上不是，但缺少精确的量化理解。当 skill 库中有几百上千个 skill 时，如何确保 agent 能选对 skill？

### 问题是什么
**核心问题**：skill 库的 scaling laws 是什么？skill 数量增加时，路由精度如何变化？执行质量如何变化？两者如何耦合？

## 2. 用了什么方法？

### 核心思想
通过大规模实证（15 个 LLM、1141 个 skill、300 万决策）发现两条耦合定律：
1. **路由定律**：路由精度随库大小对数衰减（R² > 0.97）
2. **执行定律**：正确执行可改善下游决策
3. 一个参数——路由衰减斜率——耦合两条定律

### 关键创新
1. **首次发现 skill 库的 scaling laws** — 路由精度对数衰减，误匹配从"局部竞争"到"跨族漂移"再到"黑洞 skill 捕获"
2. **"黑洞 skill"现象** — 过度通用的 skill 会"吸走"本该路由到更精确 skill 的查询
3. **单参数耦合** — 路由衰减斜率同时控制路由和执行，证明 skill 库结构影响全链路性能
4. **可操作的优化** — 定律引导优化提升路由精度 20pp，劫持率降低 18pp

## 3. 实验怎么设计的？

### 数据规模
- 15 个前沿 LLM（GPT-4o, Claude 3.5, Gemini 等）
- 1,141 个真实世界 skill
- 超过 300 万次路由或执行决策

### 主要结果
| 指标 | 优化前 | 优化后 | 提升 |
|------|--------|--------|------|
| 路由精度 | 71.3% | 91.7% | +20.4pp |
| 劫持率（hijack） | 22.4% | 4.1% | -18.3pp |
| ClawBench 通过率 | 49.3% | 61.6% | +12.3pp |
| ClawMark 通过率 | 28.4% | 34.5% | +6.1pp |

## 4. 消融实验与结论

### 关键结论
1. 路由精度对数衰减是**普遍规律**（R² > 0.97，跨所有模型）
2. 错误模式有明确的阶段性：局部竞争 → 跨族漂移 → 黑洞 skill 捕获
3. 同一参数（衰减斜率）同时控制路由和执行，说明 skill 库质量是全链路问题

## 5. 借鉴价值

### 横向对比
与 [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL]] 对比：
- D2Skill 关注 skill 的双粒度表示
- Scaling Laws 关注 skill 库的规模效应
- 前者是表示方法，后者是库管理理论

与 [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries]] 对比：
- SkillZip 做 skill 库压缩
- Scaling Laws 解释为什么需要压缩

### 位置定位
- **本文在领域中的位置**：skill 库管理的理论基础
- **后续研究方向**：基于 scaling laws 设计更智能的 skill 库索引和路由策略

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL]] — skill 双粒度表示
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries]] — skill 库压缩
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 库退化

### 对比分析

| 对比维度 | Scaling Laws | D2Skill | 差异分析 |
|----------|-------------|---------|----------|
| 核心问题 | skill 库的规模效应 | skill 的多粒度表示 | 不同维度：规模 vs 表示 |
| 方法 | 大规模实证分析 | 双粒度 skill bank | 描述性 vs 设计性 |
| 结论 | 路由精度对数衰减 | 双粒度提升检索 | 互补：理论 + 实践 |

### 位置定位
- **本文在领域中的位置**：skill 库管理理论的开创者
- **与已有论文的演进关系**：从"如何设计 skill 表示"（D2Skill）→ "skill 库有什么规模效应"（本文）
- **后续研究方向**：结合 scaling laws 和 skill 压缩（SkillZip）设计最优库管理策略

## 我的评价

**9.2/10** — 大规模实证的 skill 库 scaling laws 发现，R² > 0.97 的拟合质量令人信服。"黑洞 skill"现象是重要发现，对 skill 库设计有直接指导意义。

## 相关论文
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL]] — 对比：skill 表示 vs 库规模
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries]] — 对比：skill 压缩 vs scaling 理论
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 相关：库退化

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.16508) | [PDF](https://arxiv.org/pdf/2605.16508)