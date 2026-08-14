---
date: "2026-07-29"
paper_id: "2607.22529"
title: "Skill Self-Play: Pushing the Frontier of LLM Capability with Co-Evolving Skills"
authors: "Siyuan Huang, Pengyu Cheng, Haotian Liu, Tao Chen, Yihao Liu, Jingwei Ni, Shijie Zhou, Ziyi Yang, Gangwei Jiang, Mengyu Zhou, Yu Cheng, Xiaoxi Jiang, Guanjun Jiang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Self-Play
  - Co-Evolving-Skills
  - Skill-Library
  - RL-Self-Evolution
  - GRPO
  - Tool-Use
related_papers: []
quality_score: "8.3/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Skill Self-Play: Pushing the Frontier of LLM Capability with Co-Evolving Skills

## 核心信息
- **论文ID**：arXiv:2607.22529
- **作者**：Siyuan Huang, Pengyu Cheng, Haotian Liu, Tao Chen, Yihao Liu, Jingwei Ni, Shijie Zhou, Ziyi Yang, Gangwei Jiang, Mengyu Zhou, Yu Cheng, Xiaoxi Jiang, Guanjun Jiang
- **机构**：阿里通千问大模型应用团队（Qwen Large Model Application Team, Alibaba）；合作者来自 CUHK、人大、中山、北大、ETH Zürich、苏黎世大学、布法罗大学
- **发布时间**：2026-07-24
- **会议/期刊**：预印本（cs.CL）
- **链接**：[arXiv](https://arxiv.org/abs/2607.22529) | [PDF](https://arxiv.org/pdf/2607.22529) | [代码](https://github.com/Qwen-Applications/skill-self-play)

## 摘要翻译

### 英文摘要
LLM training is shifting from manual design and annotation to interaction-driven self-evolution. However, existing self-evolutionary methods face a fundamental dilemma between task diversity and verification reliability: environment-bound methods obtain precise feedback but confine learning to narrow domains, while open-ended self-generation broadens the task space but lacks reliable verification, allowing misleading rewards to pollute the training loop. We identify agent skills as a powerful middle ground … we introduce Skill Self-Play (Skill-SP), a co-evolutionary framework comprising a proposer, a solver, and a dynamic skill controller. … the proposer generates challenging tasks conditioned on dynamically sampled skills; the solver explores candidate solutions to push its capability boundaries; and the skill controller collects execution feedback to update and expand the skill library.

### 中文翻译
LLM 训练正从人工设计与标注转向交互驱动的自进化。但现有自进化方法面临**任务多样性与验证可靠性**的根本两难：环境绑定方法反馈精确但把学习锁在窄域；开放式自生成拓宽任务空间却缺可靠验证，让误导性奖励污染训练循环。作者把 **agent skill** 作为中间层——每个 skill 在特定场景保证深度可验证执行，跨 skill 的动态路由维持开放式任务多样性。提出 **Skill Self-Play（Skill-SP）**：包含 proposer、solver、动态 skill controller 的共演化框架，经 RL 循环编排——proposer 基于动态采样的 skill 生成有挑战任务，solver 探索候选解推进能力边界，skill controller 收集执行反馈更新并扩展技能库。在工具调用与逻辑推理基准上，Skill-SP 既稳步推高已胜任模型的能力上限，又对初始错配模型催化显著逆转。

### 核心要点提炼
- **研究背景**：自进化 self-play 要么环境绑定（窄域精确）要么开放生成（宽域噪声+被动后置过滤），二者不可兼得。
- **研究动机**：用"可验证的 skill 接口"作为结构先验与程序化验证器的载体，把分散在轨迹中的进化知识蒸馏为可复用 skill，既引导生成又保证验证。
- **核心方法**：proposer/solver/skill-controller 三方共演化 + 双流（skill 流 + 开放探索流）+ 门控课程奖励 + skill 精炼/剪枝/归纳。
- **主要结果**：工具调用最高 +42.9 分（Ministral-3-8B），逻辑推理最高 +12.0 分（Ministral-3-14B）；稳步提升 Qwen3/Granite，逆转 Ministral。
- **研究意义**：把 skill 从"推理时执行接口"提升为"训练时任务合成接口"，打通结构引导与可验证性的自进化闭环。

## 研究背景与动机

### 领域现状
- **环境绑定 self-play**（Absolute Zero/verified-code 用代码执行器、SPIRAL/MARSHAL 用游戏模拟器、Search Self-play 用检索）：验证可靠，但任务分布被专门环境瓶颈限制在窄预定义域。
- **合成任务生成 + 后置过滤**（单元测试、web 成功信号、schema 检查、约束 checker）：使数据可审计，但只是**被动筛子**——拒绝格式错误却无法主动引导 proposer，导致生成常崩塌为病态任务或冗余模板，迭代后误差累积致合成数据崩溃。

### 现有方法的局限性
- skill 接口相关工作多用于**推理时执行**（检索/压缩/渐进披露）或从轨迹自动构造/演化 skill，但**训练时**用作任务合成接口很少。
- 直接把历史轨迹塞进任务生成 prompt → 上下文膨胀 + 结构控制稀释。

### 研究动机
**核心问题**：自进化如何自主生成并验证多样 agent 任务，既不崩塌为窄域也不退化为合成噪声？skill 作为"任务模式接口"是理想进化媒介——结构先验 + 可执行验证器，把分散经验蒸馏为紧凑可复用单元。

## 研究问题

如何让 self-play 在不依赖窄域环境、也不依赖被动后置过滤的前提下，自主生成并验证多样化 agent 任务，持续推高 LLM 能力上限？

## 方法概述

### 核心思想
把可验证 agent 任务形式化为 $(\mathbf{x}, \mathbf{c})$（可见 prompt + 隐藏机器可读验证契约）。用**演化中的 skill 库** $S$ 路由任务生成引导：skill 流注入结构先验，开放探索流防止模式崩塌；门控课程奖励只保留结构健全的任务；proposer 与 solver 经 GRPO 共演化，skill controller 把训练反馈蒸馏为可复用 skill。

### 方法框架

#### 整体架构

![[method_page1.png|800]]

> 图3：Skill Self-Play 概览。演化 skill 库把任务生成引导路由给 proposer；候选经有效性验证；按 frontier reward 排序构建 solver 课程；信号驱动 proposer/solver 共演化更新，同时验证失败、新颖样本与任务级统计触发 skill 精炼/剪枝/归纳，把训练反馈蒸馏为后续生成可复用的 skill。

![[intro_page1.png|800]]

> 图1：动机。左：环境绑定方法验证可靠但任务空间窄；中：无引导生成覆盖广但依赖被动后置过滤，残留误差降 fidelity；右：Skill Self-Play 用主动 skill orchestrator 双流（skill 引导生成 + 开放探索），迭代 skill 演化，兼顾广覆盖与高保真。

#### Skill 形式化
每个 skill $\mathbf{s}=\langle m, r, h, e, \nu, \sigma\rangle$：
- $m$：路由元数据
- $r, h, e$：过程规则、生成提示、few-shot 示例（上下文条件化 proposer）
- $\nu$：可执行验证器
- $\sigma$：历史使用统计

#### 双层优化目标

$$\max_{\pi_{\mathrm{propose}}, S}\ \mathbb{E}_{\mathbf{s}\sim S,\,(\mathbf{x},\mathbf{c})\sim\pi_{\mathrm{propose}}(\cdot|\mathbf{s})}\left[R_{\mathrm{propose}}(\mathbf{x},\mathbf{c};\pi^*_{\mathrm{solve}})\right]$$

$$\text{s.t.}\ \pi^*_{\mathrm{solve}}=\arg\max_\pi\mathbb{E}_{\mathbf{s}\sim S,(\mathbf{x},\mathbf{c})\sim\pi_{\mathrm{propose}}(\cdot|\mathbf{s}),\mathbf{y}\sim\pi(\cdot|\mathbf{x})}[R_{\mathrm{solve}}(\mathbf{x},\mathbf{y},\mathbf{c})]$$

#### 门控课程奖励（防 reward hacking）
纯中等难度目标 $1-2|v_{\mathrm{solve}}-0.5|$ 易诱发 proposer 合成病态/不可解契约伪造难度。引入二元任务质量过滤门控：

$$R_{\mathrm{propose}}(\mathbf{x},\mathbf{c};\pi_{\mathrm{solve}})=\mathbf{1}\{(\mathbf{x},\mathbf{c})\ \text{valid}\}\cdot\left(1-2\left|v_{\mathrm{solve}}-\tfrac{1}{2}\right|\right)$$

有效性 = schema 合规 ∩ 契约有效（skill 的 $\nu$ 验证）∩ probe 一致（$K$ 次 solver rollout 唯一多数答案匹配参考）。

#### Proposer 优化（skill 条件生成 + 开放探索流）
- skill 流：按 $\sigma$ 动态采样 skill（利用高产 + 探索欠测），$(\mathbf{x},\mathbf{c})\sim\pi(\cdot|\mathbf{s})$ 注入结构先验。
- 探索流：$(\mathbf{x},\mathbf{c})\sim\pi(\cdot|\varnothing)$ 无 skill 约束，防模式崩塌。
- 每 iteration 固定当前 solver 作经验评估器，GRPO 更新 proposer。

#### Solver 优化（动态课程）
按 $R_{\mathrm{propose}}$ 排序两流候选，按混合比 $\alpha$ 取 top 构建训练池：

$$\mathcal{D}^{(t)}=\mathrm{Top}_{\alpha M}[\mathcal{T}^{(t)}_{\mathrm{skill}}]\cup\mathrm{Top}_{(1-\alpha)M}[\mathcal{T}^{(t)}_{\mathrm{explore}}]$$

GRPO 最大化环境验证奖励 $J_{\mathrm{solve}}=\mathbb{E}[R_{\mathrm{solve}}]$。

#### Skill 库持续演化（三操作）
- **精炼**：更新 $\sigma$ 调路由；分析无效生成的执行轨迹诊断系统性失败、自动精炼 skill 核心内容。
- **剪枝**：期望 frontier reward 低于 $\gamma_{\mathrm{prune}}$ 的饱和 skill 归档：

$$S^{(t)}_{\mathrm{prune}}=\{\mathbf{s}\in S^{(t)}\ |\ \mathbb{E}[R_{\mathrm{propose}}]<\gamma_{\mathrm{prune}}\}$$

- **归纳**：从探索流抽取 frontier reward ≥ $\gamma_{\mathrm{induce}}$ 的新颖候选，skill controller $\pi_{\mathrm{control}}$（用初始 base policy）抽象为候选包，经完整性 + 新颖性（与现有库词法相似阈值）过滤：

$$S^{(t)}_{\mathrm{new}}=\{\mathbf{s}\sim\pi_{\mathrm{control}}(\cdot|\mathcal{T}^{(t)}_{\mathrm{induce}})\ |\ \mathrm{Integrity}(\mathbf{s})\wedge\mathrm{Novelty}(\mathbf{s},S^{(t)})\}$$

  更新：$S^{(t+1)}=(S^{(t)}\setminus S^{(t)}_{\mathrm{prune}})\cup S^{(t)}_{\mathrm{new}}$。

### 关键创新

1. **skill 作为训练时任务合成接口**——把 skill 从推理时执行扩展为自进化的结构引导+验证媒介，双层优化同时优化 skill 库与策略。
2. **双流架构（skill 流 + 开放探索流）**——skill 流保证 fidelity，探索流保证 diversity，混合课程防模式崩塌（消融证明 skill-only 退化）。
3. **门控课程奖励**——二元有效性过滤门控 proposer 奖励，主动防 reward hacking（病态/不可解契约）。
4. **skill 三操作共演化**——精炼/剪枝/归纳把开放探索的成功模式蒸馏为新 skill，实现"探索→固化→再探索"的持续课程扩张。

## 实验结果

### 数据集与设置
- **工具调用**：API-Bank L1–L3、BFCL 四类（JS/Py/Java/Live）。
- **逻辑推理**：ZebraLogic（Zebra 式网格谜题，按搜索空间分 Small/Medium/Large/X-Large）。
- **Backbones**：Qwen3-4B-Ins、Qwen3-8B、Ministral-3-8B、Ministral-3-14B、Granite-4.1-3B（3B–14B）；同 checkpoint 初始化 proposer 与 solver；无外部更强教师。
- **基线**：Base、Unguided SP（标准 self-play + 被动后置过滤）。
- **协议**：5 iteration，GRPO（4 proposer / 5 solver rollouts），每轮训练池 $M=8000$（工具，$\alpha=0.5$，$K=10$ probes）或 $M=1920$（推理，确定性 checker）；avg@8 报告。

### 主要结果

#### 工具调用（Table 1）

| Backbone | Base Avg | +Unguided SP | +Skill-SP |
|---|---|---|---|
| Qwen3-4B-Ins | 60.2 | 64.1 (+3.9) | **66.7 (+6.5)** |
| Qwen3-8B | 69.4 | 71.0 (+1.6) | **72.2 (+2.8)** |
| Ministral-3-8B | 20.7 | 20.8 (+0.1) | **63.6 (+42.9)** |
| Ministral-3-14B | 22.2 | 59.0 (+36.8) | **64.5 (+42.3)** |
| Granite-4.1-3B | 57.2 | 58.2 (+1.0) | **62.5 (+5.3)** |

- 已胜任模型（Qwen/Granite）稳步 +2.8~6.5；Ministral-3-8B 逆转 +42.9。
- Unguided SP 增益小且不稳定（Granite 在 L3 退化 −0.3，BFCL JS 退化 −3.0）。

#### 逻辑推理（Table 2，ZebraLogic Grid-level）

| Backbone | Base | +Skill-SP |
|---|---|---|
| Qwen3-4B-Ins | 70.3 | 74.2 (+3.9) |
| Qwen3-8B | 43.8 | 49.1 (+5.4) |
| Ministral-3-8B | 3.7 | 23.7 (+20.0) |
| Ministral-3-14B | 7.3 | 26.4 (+19.1) |
| Granite-4.1-3B | 34.3 | 35.1 (+0.8) |

- 全模型提升；Ministral-3-14B 整体 +12.0，小规模谜题 +35.3。
- Unguided SP 在推理域**完全停滞**（base 无法独立合成有效谜题，自进化循环无法 bootstrap）。
- Large/X-Large 对初始弱模型仍有限（纯 self-play 需最低能力阈值 bootstrap）。

### 消融（Qwen3-4B-Ins）
- **Naive self-play（去 skill 编排）**：早平台期，整体 −2.6。
- **Over-specialization（skill-only 池）**：API-Bank 退化（L1 −0.2 / L2 −4.1 / L3 −2.9）→ 双流混合必要。
- **静态 skill 编排**：Uniform routing −1.9、Frozen skills −2.3 → 动态演化必要。

### 实验结果图

![[fig_qwen3_4b_performance_radar_page1.png|700]]

> 图2：性能足迹。Skill-SP 在工具调用与逻辑推理上全面扩展 Qwen3-4B-Ins 能力。Unguided SP 在推理域缺席（无法合成有效谜题）。

![[fig_frontier_quality_a_frontier_page1.png|600]]

> 图：Skill-SP 把任务生成锚定在模型演化的学习前沿，持续把新颖模式蒸馏为可复用 skill。

![[fig_skill_router_utilization_page1.png|600]]

> 图：skill router 利用率随迭代演化，体现 skill 库的动态路由与共演化。

![[fig_frontier_quality_c_skill_lifecycle_page1.png|600]]

> 图：skill 生命周期——归纳/精炼/剪枝驱动课程持续扩张。

## 深度分析

### 研究价值评估

#### 理论贡献
- **skill 作为训练时进化媒介**：把 skill 从推理时执行接口重构为任务合成的结构先验+验证器，双层优化统一 skill 库与策略演化。
- **解决 self-play 多样性-验证两难**：双流 + 门控课程奖励 + skill 三操作，结构性地调和"窄域精确"与"开放生成噪声"。

#### 实际应用价值
- 无需外部更强教师，3B–14B 开源模型可自进化提升工具调用与推理。
- 对初始错配模型（Ministral）的逆转能力，说明可激活"被埋没"的基座能力。

#### 领域影响
- 短期：为 self-play 自进化提供可复用、可验证的 skill 库范式。
- 中期：推动"训练时 skill 接口"成为 self-evolution 标配组件。
- 长期：与可验证自进化、技能退休治理形成完整自进化体系。

### 方法优势详解
1. **主动 vs 被动**：skill orchestrator 主动引导生成，而非仅后置过滤——fidelity 与 diversity 兼得。
2. **防 reward hacking**：门控课程奖励显式过滤病态契约，从源头阻止误导性奖励。
3. **持续课程扩张**：探索流成功模式经归纳固化为新 skill，避免课程停滞。

### 局限性分析
1. **最低能力阈值**：纯 self-play 需 base 能 bootstrap 有效学习信号；极弱模型/极复杂任务（Large/X-Large）提升有限。
2. **验证域仍受限**：工具调用与逻辑推理有确定性 checker/executor；无清晰验证器的开放任务（创意写作等）未覆盖。
3. **skill controller 用初始 base policy**：归纳质量依赖 base 能力，极弱 base 可能归纳低质 skill。
4. **5 iteration 规模**：长程演化（数十轮）的 skill 库膨胀与稳定性未充分验证。

### 适用性与场景分析
- **适用**：有可执行验证器（代码执行/约束 checker/schema 检查）的工具调用、推理、代码任务；base 达 bootstrap 阈值。
- **不适用**：无客观验证器的开放式生成任务；base 远低于阈值无法合成有效任务。

## 与相关论文对比

### [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]] - 对比
- **差异**：KnowAct 的 skill 用于推理时 GUI 执行复用 + 经验记忆；Skill-SP 的 skill 用于训练时任务合成与验证。
- **互补**：KnowAct 的 state-validated skill 思想可启发 Skill-SP 的 skill $\nu$ 验证器设计。

### [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|Self-Authored Verification (SEAL)]] - 互补
- **差异**：SEAL 警告内生验证不可靠、需外生门控；Skill-SP 的验证器 $\nu$ 是 skill 自带的可执行验证（外生于 proposer 但内生于 skill 库）。
- **互补**：Skill-SP 的"门控课程奖励"是防 reward hacking 的内生约束；SEAL 的外生审计可作为 Skill-SP 部署前的额外门控。

### Absolute Zero / SPIRAL / MARSHAL / Search Self-play - 背景对比
- 同属 self-play，但环境绑定窄域；Skill-SP 用 skill 库突破窄域限制。

### Voyager / 自动 skill 构造工作 - 对比
- Voyager 等从轨迹构造 skill 用于推理时执行；Skill-SP 把 skill 升级为训练时任务合成接口 + 共演化。

### 对比总结
Skill-SP 独特处：skill = 训练时结构先验 + 验证器 + 共演化对象，双流 + 门控奖励解决 self-play 多样性-验证两难。

## 技术路线定位

### 所属技术路线
本文属于 **"LLM 自进化 self-play"** 路线，子方向为 **skill 驱动的可验证开放任务合成**。

### 技术路线发展历程
```
环境绑定 self-play(Absolute Zero/SPIRAL) → 合成生成+后置过滤(被动)
   → 推理时 skill 接口(Voyager/Anthropic skill) → 本文(训练时 skill 共演化 self-play) → 可验证开放自进化
```

### 本文位置
- **承上**：继承 self-play + skill 接口思想，克服环境绑定窄域与被动过滤噪声。
- **启下**：为 self-evolution 提供 skill 库范式，可与 SEAL 外生门控、技能退休治理结合。

## 未来工作建议

1. **无验证器任务扩展**：研究无确定性 checker 的开放任务（创意/规划）如何构造 skill 验证器。
2. **长程 skill 库治理**：数十轮演化的 skill 库膨胀、退休、冲突合并（参见 The Blind Curator）。
3. **外生验证门控**：在 Skill-SP 部署前加 SEAL 式外生审计，防止 skill 库共演化的隐性回归。
4. **跨模型 skill 迁移**：一个 base 归纳的 skill 能否迁移给其他 base（呼应 KnowAct 跨模型迁移）。

## 我的综合评价

### 价值评分
- **总体评分**：8.3/10 — 范式清晰（skill=训练时进化媒介），双流+门控奖励设计优雅，逆转错配模型惊艳；验证域仍限可执行 checker，长程稳定性待验证。

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 8/10 | skill 作为训练时任务合成接口 + 双流 + 门控课程奖励，范式级新意 |
| 技术质量 | 8/10 | 双层优化 + 三操作共演化形式化完整；GRPO 实现标准 |
| 实验充分性 | 8/10 | 5 backbones × 2 域 + 消融四维度；但仅 5 iteration，长程未验 |
| 写作质量 | 8/10 | 结构清晰，公式与图配合；附录细节多 |
| 实用性 | 9/10 | 开源、无外部教师、3B–14B 可用，逆转错配模型实用价值高 |

### 突出亮点
- Ministral-3-8B 工具调用 +42.9 的逆转。
- 门控课程奖励从源头防 reward hacking。
- 双流消融证明 skill-only 退化、混合必要。

### 重点关注
- **skill 三操作（精炼/剪枝/归纳）**：是课程持续扩张的引擎，归纳质量依赖 base。
- **最低能力阈值**：纯 self-play 的 bootstrap 限制。

### 可借鉴点
- skill 元组 $\langle m,r,h,e,\nu,\sigma\rangle$：把结构先验、验证器、使用统计统一为可演化单元。
- 门控奖励 $\mathbf{1}\{\text{valid}\}\cdot(\cdots)$：用有效性门控防 proposer 伪造难度。
- 探索流 + skill 流混合比 $\alpha$ 的课程构建。

### 批判性思考
- 验证域限于可执行 checker，"开放"仍受 skill 验证器可构造性约束。
- skill controller 用初始 base，弱 base 归纳低质 skill 的风险未充分讨论。
- 5 iteration 的长程 skill 库稳定性（膨胀/冲突）未验证。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]] — skill 用于推理时执行 vs Skill-SP 训练时合成
- [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] — skill 验证器内生于库，可加 SEAL 外生门控

### 背景相关
- Absolute Zero / SPIRAL / MARSHAL / Search Self-play — 环境绑定 self-play
- Voyager / Anthropic skill — 推理时 skill 接口

### 后续工作
- 无验证器任务的 skill 化、长程 skill 库治理、跨模型 skill 迁移

## 外部资源
- 代码：https://github.com/Qwen-Applications/skill-self-play
- 基准：API-Bank、BFCL、ZebraLogic

> [!tip] 关键启示
> 把 skill 从"推理时执行接口"提升为"训练时任务合成接口"——结构先验 + 可执行验证器 + 共演化，让 self-play 同时拥有开放多样性与可靠验证，从源头防 reward hacking。

> [!warning] 注意事项
> - 纯 self-play 需 base 达 bootstrap 阈值，极弱模型/极复杂任务提升有限
> - 验证域限于有可执行 checker 的任务
> - skill 归纳质量依赖初始 base 能力

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强烈推荐。skill × self-play 交叉范式清晰，逆转错配模型的能力突出，是自进化训练侧的重要工作。
