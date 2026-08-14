---
date: "2026-07-29"
paper_id: "2607.19592"
title: "Knowledge-Centric Self-Improvement"
authors: "Xuefei (Julie) Wang, Lauren Hyoseo Yoon, Chengrui Qu, Amanda Zichang Wang, Atharva Sehgal, Eric Mazumdar, Yisong Yue"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Knowledge-Centric
  - Knowledge-Base
  - Forum-Distillation
  - Disposable-Agent
  - Cross-LLM-Transfer
related_papers: []
quality_score: "8.0/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Knowledge-Centric Self-Improvement

## 核心信息
- **论文ID**：arXiv:2607.19592
- **作者**：Xuefei (Julie) Wang, Lauren Hyoseo Yoon, Chengrui Qu, Amanda Zichang Wang, Atharva Sehgal, Eric Mazumdar, Yisong Yue
- **机构**：Caltech
- **发布时间**：2026-07-21
- **会议/期刊**：预印本（cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2607.19592) | [PDF](https://arxiv.org/pdf/2607.19592) | [代码](https://github.com/recursive-knowledge/KSI)

## 摘要翻译

### 英文摘要
Self-improving AI systems typically treat the agent as the object that improves, by optimizing prompts, workflows, harnesses, or even the agent's own code. This agent-centric view can make improvements expensive to maintain and difficult to transfer, because gains become tied to a particular agent design, task distribution, or adaptation run. We study a complementary paradigm: knowledge-centric self-improvement, in which agents remain generic and disposable while the persistent object is a curated knowledge base that agents can leverage for future tasks. … Because self-improvement is contained in the knowledge rather than the agent, improvement can be more inspectable, transferable, and portable. Across abstract reasoning, coding, and terminal benchmarks, this protocol improves solve rates while reducing dollar cost relative to agent-centric baselines. The resulting distilled knowledge also transfers to held-out tasks and across LLM families.

### 中文翻译
自进化 AI 系统通常把 agent 当作改进对象（优化 prompt/workflow/harness 或 agent 自身代码）。这种 agent-centric 视角使改进维护昂贵、迁移困难——增益绑定于特定 agent 设计、任务分布或适应 run。作者研究互补范式：**knowledge-centric self-improvement**——agent 保持通用且可弃，持久对象是一个 curated knowledge base，供未来任务复用。通过受控案例研究以简单协议落地：agent 尝试一任务后，经 task-level 与 cross-task forum 向共享知识库贡献证据 grounding 的洞见，再做知识蒸馏。因自进化含于知识而非 agent，改进更可检查、可迁移、可移植。在抽象推理、编码、终端基准上，该协议提升 solve rate 同时降低美元成本；蒸馏知识还迁移到 held-out 任务与跨 LLM 族——表明改进非 LLM/run 特定行为。

### 核心要点提炼
- **研究背景**：agent-centric 自进化（改 prompt/workflow/code）让增益绑定特定 agent，维护贵、迁移难、局部经验可能相互冲突稀释。
- **研究动机**：把"持久改进对象"从 agent 翻转为**外部 curated 知识库**，agent 通用可弃——改进可检查、可压缩、可跨 agent/LLM 共享。
- **核心方法**：三阶段 curation 协议（task-level forum → cross-task forum → distillation），agent 无状态可弃，唯一变化的是知识库。
- **主要结果**：在 ARC-AGI-1/2、Polyglot、SWE-bench Pro、Terminal-Bench 2 上提升 solve rate 并降成本；跨 LLM 族（Haiku 4.5 / GPT-5.4-mini）有效；冻结知识资产迁移到 held-out 任务正向。
- **研究意义**：提出"progress 由 curated persistent knowledge 驱动"的新视角，瓶颈可能在信息质量/结构而非 agent 架构复杂度。

## 研究背景与动机

### 领域现状
- 自进化 AI 的核心问题：系统解题获得经验后，**什么应持久并随时间改进**？
- 主流隐式回答：让 agent 成为持久改进对象——prompt/workflow 优化、harness 搜索、agent 代码自修改（如 Darwin Gödel Machine、OpenEvolve、自修改代码 agent）。

### 现有方法的局限性
- 单一持久 agent 必须吸收大量局部经验，部分任务特定/冗余/相互不一致。
- agent 增长后有用行为被冲突更新稀释，每次新适应可能退化先前任务。
- 增益绑定特定 agent 设计或适应 run，难跨 agent/任务/LLM 迁移。
- 标准经验复用/记忆架构存储的是 agent 自身成败，而非更深层、更 scoped、证据 grounding 的指导。

### 研究动机
把分歧当作有用证据而非不稳定：task-level forum 保留竞争局部假设，cross-task forum 测试哪些在其他处复现或失败，distillation 只保留可操作且被支持的 claim。agent 通用可弃——唯一变化的是 curated 知识库。

## 研究问题

当 agent 设计固定为通用可弃、唯一改进对象是共享 curated 知识库时，curated knowledge 能否单独驱动自进化？其相对 agent-centric 优化的成本效率、跨 LLM 与跨任务迁移性如何？

## 方法概述

### 核心思想
为隔离"持久 curated 知识"为改进机制，agent 保持通用、无状态、可弃：每次 fresh context + 相关蒸馏知识 bundle + 标准工具用尝试一任务，再把经验写回共享知识库。agent 无持久私有记忆/角色特化/任务特定架构/自定义编排。唯一变化的是 curated 知识库。

### 方法框架

#### 整体架构：从 agent-centric 到 knowledge-centric

![[main_page1.png|800]]

> 图1：从 agent-centric 到 knowledge-centric 自进化。左：常规系统把 agent 当持久基底（演化 prompt/workflow/code）。中：反转设计——agent 通用可弃，持久改进基底是共享 curated 知识库。右：跨基准，从 agent-centric 转 knowledge-centric 推动帕累托前沿前移。

#### 三阶段 Curation 协议
刻意简单，组织为线程讨论：agent 发 claim、互引、用支持/挑战证据回复。

![[2607.19592_framework_page1.png|800]]]]

> 图5：知识 curation 全流程框架示例。

**阶段1：Task-level forum**
- 任务执行后，每个 agent 在 task-level forum 发帖，把尝试转为证据 grounding 的局部 claim（什么有效/失败/哪些约束或假设重要）。
- 同伴 agent 用支持或挑战回复。

**阶段2：Cross-task forum**
- 把 claim 带入跨任务开放讨论：agent 回应同伴帖，复现的原则、分歧、失败模式浮现。

**阶段3：Distillation**
- 把存活的局部与全局 claim 合并为紧凑 bundle，供未来 fresh agent 消费。
- 只保留仍可操作且被支持的 claim。

#### Attempt 运行时生命周期
fresh context → 接收相关蒸馏知识 bundle → 标准工具用尝试任务 → 贡献经验回知识库。

### 关键创新

1. **持久改进对象翻转**——从 agent（prompt/workflow/code）翻转为外部 curated 知识库，agent 通用可弃，改进可检查/可压缩/可共享。
2. **三阶段 forum curation 协议**——task-level + cross-task forum + distillation，把分歧当证据而非噪声，保留可操作且被支持的 claim。
3. **受控隔离设计**——agent 无状态可弃、无特化，唯一变量是知识库，干净隔离 curated knowledge 为改进源。
4. **知识作为可移植资产**——蒸馏知识可跨 LLM 族、跨 held-out 任务迁移，证明改进非 LLM/run 特定。

## 实验结果

### 数据集与设置
- **三类任务**：抽象推理（ARC-AGI-1、ARC-AGI-2）、编码（Polyglot、SWE-bench Pro）、终端技能（Terminal-Bench 2）。
- **基线**：agent-centric 自进化（Darwin Gödel Machine 等）+ prompt 优化（GEPA、OpenEvolve）。
- **协议**：50 任务自进化 split，10-generation 框架；3 seeds；报告 solve rate ↑ 与 dollar cost ↓。
- **LLM**：Haiku 4.5、GPT-5.4-mini（medium reasoning）。

### 主要结果

#### vs Agent-centric 自进化（Table 1）
knowledge curation 在三类基准上提升 solve rate **同时降低美元成本**，推动帕累托前沿前移。

#### vs Prompt 优化（Table 2，匹配预算）

| Method | ARC-AGI-1 | Polyglot |
|---|---|---|
| OURS | 86.7%±4.2 | 68.0%±2.0 |
| GEPA | 44% | 36% |
| OpenEvolve | 54% | 46% |

- 隔离不同自进化轴：prompt 优化 refine 可复用 policy prompt，本文 refine 可复用知识 artifact（蒸馏洞见/环境假设/复现失败模式）。

#### 跨 LLM 泛化（Table 3）

| Method | Polyglot Solve | SWE-bench Pro | ARC-AGI-1 | ARC-AGI-2 |
|---|---|---|---|---|
| OURS_haiku4.5 | 68.0% / $126 | 64.0% / $208 | 86.7% / $76 | 82.7% / $80 |
| OURS_gpt5.4-mini | 72.7% / $56 | 70.7% / $157 | 93.3% / $16 | 90.0% / $20 |

- 协议在两 LLM 族下均有效；GPT-5.4-mini 在四基准上更高 solve 且更低成本；Haiku 4.5 仍以 fraction of cost 超过所有 agent-centric 基线。
- 协议不绑定单一 LLM 族（margin 依赖 LLM）。

#### Held-Out 知识迁移（Table 4，20 held-out 困难任务）
- 冻结 generation-10 知识资产迁移到不相交评估 split；recipient run zero-shot、无新 forum/distillation，仅用 task-conditioned adapter 把 donor 资产转为当前任务的短 memo。
- **Polyglot 与 ARC-AGI-1 在所有 donor–recipient 配对下迁移知识提升 zero-shot 性能**；GPT-authored bundle 是更强 donor，但双向跨族迁移均正向。
- 表明 bundle 携带 donor-agnostic 结构而非 donor-specific 习惯。
- Haiku-donor→GPT 在 ARC-AGI-1 seed 方差大（±12.6），跨族幅度读作指示性非精确。

### 实验结果图

![[arc_example_v2_page1.png|600]]

> 图：ARC-AGI 抽象推理任务的 curation 示例——agent 把解谜经验转为证据 grounding 的局部 claim。

![[tb2_example_v2_page1.png|600]]

> 图：Terminal-Bench 2 终端技能任务的 curation 示例——跨任务 forum 浮现复现的失败模式与约束。

![[stylized_arc_example_v2_page1.png|600]]

> 图：风格化 ARC curation 流程示意。

![[stylized_tb2_example_v2_page1.png|600]]

> 图：风格化 Terminal-Bench curation 流程示意。

## 深度分析

### 研究价值评估

#### 理论贡献
- **范式翻转**：明确提出 knowledge-centric 自进化，把持久改进对象从 agent 翻转为外部知识库，与 agent-centric 互补。
- **受控隔离**：agent 通用可弃 + 唯一变量是知识库，干净隔离 curated knowledge 为改进源。
- **分歧当证据**：forum 保留竞争假设、跨任务测试、distillation 只留可操作支持 claim——区别于标准记忆架构存自身成败。

#### 实际应用价值
- "plug-and-play" agent 生态：不同 LLM/agent 变体贡献到统一可复用知识体。
- 改进可检查、可压缩、跨 LLM 共享，降低绑定特定 agent/run 的维护成本。

#### 领域影响
- 短期：提示自进化瓶颈在信息质量/结构而非 agent 架构复杂度。
- 中期：knowledge-centric 与 agent-centric 结合（curation + 递归搜索/复杂规划）是有前景方向。
- 长期：长程任务的子组件间知识 curation 可能成为研究单元。

### 方法优势详解
1. **可移植性**：蒸馏知识跨 LLM 族、跨 held-out 任务正向迁移。
2. **成本效率**：solve rate ↑ + dollar cost ↓，推动帕累托前沿。
3. **可检查性**：知识在 agent 外部，可审计、可压缩、可共享。

### 局限性分析
1. **协议非最优**：作者明确声明三阶段协议是受控测试工具，非最优 curation 方法。
2. **agent 故意简化**：为隔离知识 curation 效应，agent 架构刻意简单，未探索与递归搜索/复杂规划的协同。
3. **迁移幅度因 benchmark 而异**：可泛化知识量跨基准不同；Haiku-donor→GPT 在 ARC-AGI-1 方差大，跨族幅度仅指示性。
4. **未纳入人类专家**：协议扩展到人类专家贡献未研究。

### 适用性与场景分析
- **适用**：可结构化 curation 的推理/编码/终端任务；希望跨 LLM/agent 共享改进的场景。
- **不适用**：需 agent 内在线适应/强私有记忆的连续任务（本文 agent 无状态可弃）。

## 与相关论文对比

### [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]] - 对比
- **差异**：KnowAct 的经验记忆是 agent 运行时顾问式检索 + 技能库；KSI 的知识库是唯一持久改进对象，agent 通用可弃。
- **互补**：KnowAct 的经验记忆可视为一种 knowledge-centric 元素，但 KnowAct 仍保留宿主-执行器特化；KSI 更彻底地外化。

### [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] / [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]] - 互补
- **差异**：SEAL/Blind Curator 关注自进化验证/治理的不可靠性；KSI 关注改进对象的范式选择。
- **互补**：KSI 的 forum "支持/挑战证据"机制天然带分歧仲裁，可缓解 Blind Curator 的 false-pass 问题；KSI 知识库可加 SEAL 外生门控。

### Darwin Gödel Machine / OpenEvolve / GEPA - 基线对比
- agent-centric / prompt 优化路线；KSI 用匹配预算超越（ARC-AGI-1 86.7% vs OpenEvolve 54% vs GEPA 44%）。

### 标准记忆/经验复用架构 - 对比
- 存 agent 自身成败；KSI 把经验转为更深层、scoped、证据 grounding 的指导，分歧当证据。

### 对比总结
KSI 独特处：把持久改进对象彻底外化为 curated 知识库，agent 通用可弃，用 forum 仲裁分歧，证明知识 alone 可驱动自进化且跨 LLM/任务可迁移。

## 技术路线定位

### 所属技术路线
本文属于 **"自进化 AI 的改进对象范式"** 路线，子方向为 **knowledge-centric（外部 curated 知识库驱动）**。

### 技术路线发展历程
```
agent-centric(prompt/workflow/code 自进化: Darwin Gödel/OpenEvolve/自修改代码)
   → 标准记忆/经验复用(存自身成败)
   → 本文(knowledge-centric: 外部 curated 知识库 + forum 仲裁 + agent 可弃) → 与 agent-centric 协同
```

### 本文位置
- **承上**：继承自进化 AI 的"什么应持久"问题，反思 agent-centric 绑定。
- **启下**：为 knowledge-centric × agent-centric 协同、长程任务子组件 curation、人类专家贡献奠基。

## 未来工作建议

1. **与 agent-centric 协同**：curation 协议 + 递归搜索/复杂规划模块结合。
2. **长程任务子组件 curation**：子任务间知识 curation 作为研究单元，揭示层次化组织模式。
3. **纳入人类专家贡献**：扩展协议到 human-expert 知识注入。
4. **验证治理整合**：KSI forum 仲裁 + Blind Curator judge 审计 + SEAL 外生门控，构建可信知识库自进化。

## 我的综合评价

### 价值评分
- **总体评分**：8.0/10 — 范式翻转清晰，受控隔离设计干净，跨 LLM/任务迁移证据扎实；协议刻意简单（非最优），agent 简化未探索协同。

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 8/10 | knowledge-centric 范式翻转 + forum 仲裁分歧，视角级新意 |
| 技术质量 | 7/10 | 三阶段协议清晰、受控隔离严谨；协议设计较简单 |
| 实验充分性 | 8/10 | 三类基准 + agent-centric/prompt-optim 基线 + 跨 LLM + held-out 迁移；3 seeds |
| 写作质量 | 8/10 | 叙事清晰，范式动机充分；附录详尽 |
| 实用性 | 8/10 | 开源、跨 LLM 可迁移、可检查可共享，plug-and-play 生态方向实用 |

### 突出亮点
- 跨 LLM 族（Haiku/GPT）均有效，Haiku 仍以 fraction of cost 超所有 agent-centric 基线。
- 冻结知识资产跨族双向迁移正向（Polyglot/ARC-AGI-1 全配对）。
- solve rate ↑ + cost ↓ 双优，帕累托前沿前移。

### 重点关注
- **"什么应持久"的范式选择**：agent vs 知识库，影响可维护性/可迁移性。
- **分歧当证据**：forum 保留竞争假设 + 跨任务测试，区别于存成败的记忆。

### 可借鉴点
- agent 通用可弃 + 唯一变量知识库的受控隔离实验设计。
- task-level + cross-task forum + distillation 的三阶段 curation。
- task-conditioned adapter 把冻结 donor 资产转为当前任务短 memo。

### 批判性思考
- 协议刻意简单，非最优 curation 方法（作者自认）。
- agent 简化未探索与复杂规划的协同，结论限于"知识 alone 可驱动"。
- 跨族迁移部分单元方差大，幅度仅指示性。
- forum 的"支持/挑战"本身可能受 LLM judge 偏置影响（呼应 Blind Curator），未讨论。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]] — 经验记忆/技能库 vs KSI 外部 curated 知识库
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]] — forum 仲裁可缓解 judge 偏置，但需审计
- [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] — 知识库自进化可加外生门控

### 背景相关
- Darwin Gödel Machine / OpenEvolve / GEPA — agent-centric / prompt-optim 基线
- 标准记忆/经验复用架构（Reflexion、Generative Agents 等）

### 后续工作
- knowledge-centric × agent-centric 协同、长程子组件 curation、人类专家贡献、治理整合

## 外部资源
- 代码：https://github.com/recursive-knowledge/KSI
- 基准：ARC-AGI-1/2、Polyglot、SWE-bench Pro、Terminal-Bench 2

> [!tip] 关键启示
> 把"什么应持久并改进"从 agent 翻转为外部 curated 知识库——agent 通用可弃，改进可检查、可压缩、跨 LLM/任务可迁移；自进化的瓶颈可能在信息质量与结构，而非 agent 架构复杂度。

> [!warning] 注意事项
> - 三阶段协议刻意简单，非最优 curation 方法
> - agent 简化未探索与复杂规划协同
> - 跨族迁移部分单元方差大，幅度仅指示性
> - forum 仲裁本身可能受 LLM judge 偏置影响

> [!success] 推荐指数
> ⭐⭐⭐⭐ 推荐。范式视角清晰、迁移证据扎实，是自进化"改进对象"选择的重要参考；与技能库治理/验证工作互补构成知识库自进化闭环。
