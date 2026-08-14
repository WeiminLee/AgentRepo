---
date: "2026-08-03"
paper_id: "2607.29209"
title: "SAF-OPD: Stable Advantage Fusion for On-Policy Distillation"
authors: "Yifan Ding, Xincheng Wei, Yoshua Y. Li, Ziheng Li, Yuquan Lu, Siyu Zhang, Dongsheng Ma, Rongxiang Weng, Xunliang Cai, Yun Chen"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 强化学习
  - 知识蒸馏
  - 优势融合
  - 训练稳定性
quality_score: "7.2/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# SAF-OPD: Stable Advantage Fusion for On-Policy Distillation

## 基础信息
- **论文ID**：2607.29209
- **作者**：Yifan Ding, Xincheng Wei, Yoshua Y. Li, Ziheng Li, Yuquan Lu, Siyu Zhang, Dongsheng Ma, Rongxiang Weng, Xunliang Cai, Yun Chen
- **机构**：Meituan
- **发布时间**：2026-07-31
- **会议/期刊**：AAAI 2027 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29209) | [PDF](https://arxiv.org/pdf/2607.29209)

## 摘要

### 英文摘要
Reinforcement learning with verifiable rewards (RLVR) broadcasts a single response-level reward to every token, while on-policy distillation (OPD) scores each token against a stronger teacher for a dense advantage but caps performance at teacher quality and discourages exploration beyond it. Their complementarity makes combining RLVR and OPD promising, but we find that fusing the two advantages with a fixed coefficient triggers entropy collapse from two miscalibrations: a magnitude mismatch, where token-level OPD advantages can spike far beyond the bounded RLVR advantage and erase its signal, and a temporal mismatch, where sustained full-strength OPD keeps pulling the student toward the teacher and limits exploration needed to surpass it. We propose SAF, a Stable Advantage Fusion framework that resolves both issues via a lightweight, four-stage pipeline applied only to the OPD advantage: a sparsify-then-compress mechanism for magnitude control paired with a warm-up-then-anneal mechanism for temporal control.

### 中文翻译
可验证奖励强化学习（RLVR）将单次响应级奖励广播到每个 token，而在策略蒸馏（OPD）对每个 token 用更强的教师模型计算密集优势，但性能上限受限于教师质量且抑制探索。两者的互补性使得融合 RLVR 和 OPD 很有前景，但固定系数融合会触发熵崩溃——来自两个失配：量级失配（OPD 优势可能远超 RLVR 优势）和时间失配（持续全强度 OPD 使学生始终被拉向教师）。

## 1. 解决什么问题？

### 背景
LLM 训练中，RLVR（如 GRPO）给每个 token 相同的响应级奖励，信号稀疏但鼓励超越教师；OPD 给每个 token 密集的优势信号，但上限受限于教师质量。两者互补，固定系数融合似乎合理。

### 问题是什么
固定系数融合导致两个问题：(1) 量级失配——OPD 的 token 级优势可能远超 RLVR 的奖励，完全淹没 RLVR 信号；(2) 时间失配——持续全强度的 OPD 使学生始终被拉向教师，无法探索超越教师。两者共同导致熵崩溃。

## 2. 用了什么方法？

### 核心思想
SAF 对 OPD 优势应用**四阶段轻量级管道**：(1) 稀疏化 → (2) 压缩（量级控制）→ (3) 预热 → (4) 退火（时间控制），每个阶段可独立开关，几乎没有额外开销。

![[2607.29209_method_page1.png|800]]]]

> **图1：SAF 方法框架**。对 OPD 优势应用稀疏化-压缩（量级控制）和预热-退火（时间控制）四阶段处理。

### 关键创新
1. **稀疏化-压缩机制** — 先稀疏化 OPD 优势（只保留显著的 token 优势），再压缩到与 RLVR 匹配的量级
2. **预热-退火机制** — 训练初期 OPD 逐渐生效（预热），后期逐渐减弱（退火），让学生逐步摆脱对教师的依赖
3. **轻量级设计** — 四阶段可独立开关，几乎无额外计算开销

## 3. 实验怎么设计的？

### 数据集
- 7 个数学推理和代码生成基准
- 使用 Qwen3-1.7B/4B/8B 作为学生模型

### 主要结果
- SAF 在所有 6 个模型-领域设置中一致优于固定系数 GRPO+OPD 融合
- 聚合分数提升 0.51%-2.70%
- 训练更稳定，避免了熵崩溃

## 4. 借鉴价值

### 对该领域的贡献
1. 系统分析了 RLVR + OPD 融合中的量级和时间失配问题
2. SAF 的轻量级设计使其易于集成到现有训练流程中

### 局限性
1. 改进幅度较小（0.51%-2.70%）
2. 仅在数学和代码任务上验证，通用性待确认
3. 对自进化智能体的关联较弱，偏底层训练算法

## 我的评价

**7.2/10** — 对 RLVR + OPD 融合中的失配问题分析清晰，SAF 的轻量级解决方案有工程价值。但与智能体自进化/记忆主题关联较弱，偏底层训练稳定性。

## 相关论文
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 同样关注训练稳定性，但面向推荐系统优化

## 外部资源
- [arXiv: 2607.29209](https://arxiv.org/abs/2607.29209)