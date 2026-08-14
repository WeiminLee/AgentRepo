---
date: "2026-07-29"
paper_id: "local-51177"
title: "Self-Improving Agents in the Era of Experience: A Survey of Self- to Meta-Evolution"
authors: "Che Jiang, Jincheng Zhong, Yu Fu, Kai Tian, Junlin Yang, Kaikai Zhao, Yuchong Wang, Tianwei Luo, Weizhi Wang, Yuxin Zuo, et al."
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Agent-Self-Improvement
  - Harness
  - Experience-Driven
  - Meta-Evolution
  - Survey
quality_score: "8.5/10"
related_papers: []
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Self-Improving Agents in the Era of Experience: A Survey of Self- to Meta-Evolution

## 核心信息
- **论文ID**：local-51177（本地 PDF，88 页）
- **作者**：Che Jiang, Jincheng Zhong, Yu Fu, Kai Tian, Junlin Yang, Kaikai Zhao, Yuchong Wang, Tianwei Luo, Weizhi Wang, Yuxin Zuo, Guoli Jia, Xingtai Lv, Dianqiao Lei, Sihang Zeng, Yuru Wang, Zhenzhao Yuan, Xinwei Long, Ermo Hua, Can Ren, Xin Jiang, Shulei Xie, Yuanchun Zheng, Youbang Sun, Biqing Qi, Ning Ding, Kaiyan Zhang, Bowen Zhou
- **机构**：清华大学 (Tsinghua University) / Horizon Research / Frontis.AI
- **项目 lead**：Che Jiang, Kaiyan Zhang；通讯作者：Ning Ding, Kaiyan Zhang, Bowen Zhou
- **发布时间**：2026-06-25
- **会议/期刊**：Frontis.AI 发布的综述（© 2026 FRONTIS）
- **链接**：本地 PDF `/Users/lwm/Downloads/51177_Self_Improving_Agents_in.pdf` | HomePage / GitHub（论文首页标注，未给直链）
- **层级定位**：**L5 综述 / 范式定义级**。不是单点方法论文，而是给「部署后自进化智能体」这一研究方向划定边界、给出统一术语与运行时对象模型的奠基性综述。

## 摘要翻译

### 英文摘要
> In the Era of Experience, agentic AI is no longer defined only by what a model can infer from static data, but by how a deployed system accumulates, organizes, and reuses experience from interaction. This survey studies experience-driven improvement in deployed agentic AI systems. We focus on the runtime harness as the infrastructure that captures traces, routes actions, exposes feedback, and governs mutable state. Around this infrastructure, we review how experience becomes reusable skill, persistent memory, verifiable environment feedback, trainable model behavior, and meta-level control. We then identify the remaining barriers to reliable improvement, including longitudinal evaluation, transfer, verification, and safety governance. Making agents smarter after deployment is therefore a trace-to-capability problem: the field must learn how to capture experience, assign it to the right update surface, verify its value, and preserve control as the system changes.

### 中文翻译
在「经验时代 (Era of Experience)」中，智能体 AI 不再仅由模型从静态数据中推断的能力来定义，而是由部署后的系统如何从交互中积累、组织并复用经验来定义。本综述研究部署态智能体 AI 系统中由经验驱动的改进。我们以 **运行时 harness** 为核心基础设施——它捕获轨迹、路由动作、暴露反馈、并管理可变状态。围绕该基础设施，我们综述经验如何转化为：可复用的技能 (skill)、持久的记忆 (memory)、可验证的环境反馈 (environment feedback)、可训练的模型行为 (RL & continual learning)、以及元层控制 (meta-level control)。进而识别出可靠改进所面临的剩余障碍：纵向评估、迁移、验证与安全治理。让智能体在部署后变得更聪明，本质上是一个 **「从轨迹到能力 (trace-to-capability)」** 的问题：该领域必须学会如何捕获经验、将其分配到正确的更新面、验证其价值、并在系统变化时保持控制。

### 核心要点提炼
- **研究背景**：部署态智能体已在产品层普及（Claude Code, Cursor, Codex, OpenHands 等），但「部署后如何持续变强」缺乏统一研究框架。
- **研究动机**：经验只有在能被捕获、编译、并写入到正确更新面时才产生持久改进；现有工作散落在 skill / memory / RL / agent runtime 等子社区，缺少贯通的概念框架。
- **核心方法**：以 `A_t = ⟨M_θ_t, H_t, U_t, E_t⟩` 为统一运行时对象，以 harness 为经验基础设施，把自进化拆解到 5 个更新面 + 元层 + 评估/安全。
- **主要结果**：这是一篇综述，没有原创实验；其「结果」是对约数百篇工作的结构化梳理 + 提出 SIP-Bench 纵向评估协议 + 识别 9 个开放问题。
- **研究意义**：为「自进化智能体」这一研究方向给出了正式定义、术语、研究地图与未决问题清单，是该子领域的奠基性参考。

## 研究背景与动机

### 领域现状
Silver & Sutton 提出的「Era of Experience」指出未来 AI 进步越来越来自交互中产生的经验。与此同时，产品级 coding agent（Claude Code, Codex, Cursor 3）与开源 runtime（OpenClaw, Hermes Agent, OpenHands）把 agent 从「单次任务 prompt loop」变成了「持久、环境耦合的运行时系统」。但「部署后如何变聪明」这一问题的研究分散在 skill library、agent memory、RL fine-tuning、agent runtime 工程等不同子社区，缺乏共同术语。

### 现有方法的局限性
- ** episodic state**：Gen1 agent（ReAct, WebGPT, SayCan, Reflexion）任务结束后没有持久 runtime 状态，经验无法跨任务复用。
- **human-designed runtime**：Gen2（Voyager, MetaGPT, AutoGen, LangGraph, SWE-agent）有持久结构但主要由人设计，部署后不系统性进化。
- **snapshot-based safety**：现有安全方法（RLHF, Constitutional AI）对齐的是发布前的快照，而自进化把对象变成了「持续变化的进程」，一次性审计在结构上变弱。
- **one-shot benchmark**：现有基准度量单时点任务成功率，无法度量「同一部署 agent 是否随时间真的变好」。

### 研究动机
给出一个贯通的研究框架，让 skill / memory / environment / RL / meta-evolution / safety / evaluation 子社区能在同一语言下对话，并明确「让 agent 部署后持续变强」需要解决的全部子问题。

## 研究问题

### 核心研究问题
**如何让一个部署态智能体系统通过自身产生的交互经验，在可信、可控、可验证的前提下持续变强？**

拆解为 4 个子问题：
1. **捕获**：运行时如何把交互轨迹编译成可用经验 $z_i$？
2. **分配**：经验应该写入哪个更新面（skill / memory / environment / 参数 / 元层）？
3. **验证**：如何确认一次更新真的带来系统级改进而非局部回退？
4. **控制**：系统持续变化时，如何维持已审计的安全边界？

## 方法概述

### 核心思想
以 **harness（运行时控制层）** 为经验基础设施。harness 是 model 周围那层负责组织 context、tool access、permissions、execution、feedback、memory、recovery 的控制层。其重要性来自一个**时间尺度不对称**：harness 状态可以在部署期被频繁、廉价地 inspect/revise/govern，而模型权重不行；但它直接决定 model 看到什么、能做什么、哪些交互成为可复用经验。

### 方法框架

#### 统一运行时对象

$$A_t = \langle M_{\theta_t}, H_t, U_t, E_t \rangle$$

- $t$：wall-clock 部署时间
- $M_{\theta_t}$：时点 $t$ 的 base model，参数 $\theta_t$
- $H_t$：有状态的 mutable harness
- $U_t$：user-facing side（chat, gateway, workflow interface, user protocol, context assembly）
- $E_t$：environment-facing side（filesystem, browser, shell, MCP, A2A, tools, tests, logs）

#### 经验编译与更新规则

轨迹窗口：$\tau_i = \{\alpha \mid \text{time}(\alpha) \in [t_{i-1}, t_i)\}$

harness 在窗口关闭时把轨迹编译为可用经验：

$$z_i = H_{t_i}(\tau_i)$$

经验池：$Z_T = \{z_i : 1 \le i \le N(T)\}$

**快时间尺度**（harness 侧更新）：

$$H_{t_i^+} = \Phi_H(H_{t_i}, z_i)$$

**慢时间尺度**（参数侧 consolidation，在检查点 $s_1 < s_2 < \cdots$）：

$$\theta_{s_k^+} = \Phi_M(\theta_{s_k}, Z_{s_k})$$

![[page1_fig4.jpeg|900]]

> 图 1（论文 Figure 1）：综述总览。从 harness-agent 定义出发，到外部 runtime adaptation（skill / memory / environment），到参数侧 consolidation（RL & CL），到元层 meta-evolving agent，最后到 evaluation 与 safety 的条件。

![[page20_fig1.jpeg|900]]

> 图 2（论文 Figure 2）：harness 作为经验基础设施。$U_t$ 提供目标/指令/偏好/反馈，$E_t$ 提供可执行状态/观察/测试/可验证反馈，$H_t$ 中介 context、action routing、permission、trace compilation，把交互轨迹变成可用经验，进而更新 skill / memory / 其他外部组件 / 模型参数。Meta-Agent 持续优化 harness。

#### 三代 agent 系统演进

![[page20_fig10.jpeg|900]]

> 图 3（论文 Figure 3）：从 task-bounded loops → cross-task reuse → deployed runtime systems 的三代演进。

- **Gen 1：task-bounded loops**（WebGPT, ReAct, Reflexion, SayCan）— 界面接地，episode 内工具调用与反思；状态 episodic，任务结束即丢。
- **Gen 2：persistent reusable runtimes**（Voyager, MetaGPT, AutoGen, LangGraph, SWE-agent, OpenHands）— 跨 episode 持久状态、可复用过程、协调机制；但 runtime 主要由人设计，部署后不系统性进化。
- **Gen 3：productized & self-evolving runtime systems**（Claude Code, Codex, Cursor 3, OpenClaw, Hermes Agent, MetaClaw, OpenClaw-RL, Agentic Harness Engineering）— harness 本身成为工程与适应的主要对象；持久、环境耦合的 runtime，能收集证据、修订自身、治理部署后变化。

#### 各模块详细说明

**模块 1：Skills（§3，经验→可复用过程）**

外部技能层形式化：

$$S_t = \{\sigma_{1,t}, \ldots, \sigma_{n_t,t}\}, \quad \sigma_{i,t} = \langle M, I, R, A \rangle$$

- $M$：manifest（SKILL.md frontmatter / metadata，让 runtime 找到 skill）
- $I$：instruction body（SKILL.md 正文，告诉 model 如何执行）
- $R$：reference set（references/，支持文档、schema、示例、测试、审计）
- $A$：artifact bundle（scripts/、assets/、templates、data、helper code）

三阶段 lifecycle：**Creation**（人工 / repo / 文档 / 离线轨迹 → 入库）→ **Use**（routing → composition → execution）→ **Evolution**（部署轨迹与反馈 → add/edit/prune/version，通过验证才入库）。

![[page20_fig4.png|800]]

> 图 4（论文 Figure 4）：外部 skill 的三阶段 lifecycle。Creation 从外部来源创建并组织库；Use 在 runtime 检索、组合、执行当前库；Evolution 把部署证据转成经验库更新，产出下一周期的 $S_{t_i^+}$。

**模块 2：Memory（§4，经验→持久状态）**

Agent memory ≠ RAG。RAG 从相对静态 corpus 检索；agent memory 由 agent 自己生产、编辑、复用。三层自进化：
- **Content Evolution**：写入新经验、压缩 trace 为 summary、更新 stale 记录。
- **Representation Evolution**：结构化语义压缩、时序记录、在线 episode 加权；memory extractor 自身被持续改进。
- **Policy Evolution**：学习何时 write/retrieve/revise/merge，credit assignment，versioning/rollback。AgeMem / MemRL / DeltaMem / U-Mem / AMAC 等把 memory 操作变成 policy action。

**模块 3：Environment（§5，经验的边界）**

环境是自进化的**上界变量**。形式直觉：

$$A(E) \subseteq A_{LM}, \quad J^\star(E) := \sup_{\pi \in \Pi(E)} J(\pi; E) \le \sup_{\pi \in \Pi_{LM}} J(\pi; E)$$

即可执行 action space 是模型名义 action space 的子集；prompting/memory/harness 控制逻辑只在可执行区域内做搜索，不扩展区域。要抬高实际上界必须改 environment-facing surface（action space、observability、feedback density）。三步：executable → reusable（protocolization）→ learnable。

![[page26_fig2.jpeg|800]]

> 图（论文 §5）：环境作为 runtime adaptation 的天花板。Action diversity 与 feedback density 共同决定可改进空间。

**模块 4：RL & Continual Learning（§6，经验→参数）**

参数侧 consolidation 目标：

$$\theta_{s_k^+} = \arg\max_\theta J_{s_k}(\theta), \quad J_{s_k}(\theta) = \mathbb{E}_{(z_i, \tilde{y}_i) \sim \tilde{Z}_{s_k}} \left[ J^{O}_{s_k}(\pi_\theta; z_i, \tilde{y}_i) \right]$$

三个 regime：
- **Pre-deploy vertical capability**：SWE-Gym, MLE-Dojo, CUA-Gym, SearchGym, Gym-Anything 等 gym + verifier + SFT/RL。
- **Pre-deploy harness functional units**：训练 routing sub-agent（Router-R1, xRouter, ToolOrchestra）、skill 内化（SkillRL, Skill1, D2Skill, OPCD）、memory/experience 复用（MemSearcher, UI-Mem, EMPO², SEARL, RetroAgent）。
- **Post-deploy trace learning**：Composer 2（RL rollout 与部署同 harness）、Cursor 实时 RL loop、Codex、OpenClaw-RL、MetaClaw。瓶颈不是 policy-gradient 变体，而是 surrounding trace-to-update 系统（轨迹选择、大规模采集、信号提取、同 harness 训练基础设施）。

![[page39_fig1.jpeg|900]]

> 图 7（论文 Figure 7）：参数侧学习三 regime。stable runtime priors 先在 harness 侧 artifact 与交互轨迹中积累；参数路径把选定 lesson 巩固进 model update。

**模块 5：Meta-Evolving Agents（§7，谁控制进化什么）**

两轴分类：「什么在进化」×「谁控制进化」。

| 控制者 \ 对象 | TaskAgent 内容资产 | TaskAgent 机制/结构 | TaskAgent 改进策略 | 元层自身 |
|---|---|---|---|---|
| TaskAgent 内部 | TaskAgent self-evolution（SkillClaw, A-MEM, PRIME, AgentFactory） | TaskAgent meta-learning（MetaAgent, ARISE, SAGE-SkillLib, D2Skill） | TaskAgent meta-learning（ExpWeaver, Skill1, Ace-Skill, Multi-Agent SAGE, SkillRL） | -- |
| 持久元层 | -- | Meta-evolving agent（MetaMem, MemSkill, MCE, Mem2Evolve, HERA, AutoAgent, MetaClaw） | Meta-evolving agent（MetaEvo, Autogenesis, SkillOS） | Meta-evolving agent（Hyperagents, Agent0, Tool-R0, Group-Evolving Agents） |

![[page39_fig2.jpeg|900]]

> 图 8（论文 Figure 8）：部署后 agent 演化的两轴地图。列为何物进化（内容/机制/策略/元层自身），行为谁控制（TaskAgent 内部 vs 持久元层）。

### 关键创新

1. **harness 作为经验基础设施的正式定义** — 给「runtime 控制层」这一工程概念穿上科学外衣，提出 `A_t = ⟨M, H, U, E⟩` 作为统一分析对象，让「agent 部署后变化」成为可形式化的研究对象。
2. **三代演进叙事 + 五更新面 + 元层** — 把散落的 skill / memory / environment / RL / meta 工作组织进同一生命周期框架，明确每个更新面的 input/output 与验证条件。
3. **SIP-Bench 纵向评估协议** — 提出 T0/T1/T2 三检查点结构（replay/adapt/held-out），度量 Forward Gain、Backward Retention、Improvement Efficiency、Post-Delay Stability、Net Improvement Score + cost + safety delta。把 episodic benchmark 转成可复现的纵向评估。
4. **自进化 = 移动攻击面**的安全重构 — 围绕 mutable harness surface 重组威胁模型：skill 供应链（ClawHavoc 1200 恶意 skill）、memory 投毒、tool/protocol 组合 exploit、feedback 操纵、alignment drift。明确「一次性审计在结构上变弱」。
5. **9 个开放问题清单** — elicitation vs acquisition、外部经验参数化巩固、弱反馈下 credit assignment、自生成经验稳定性、纵向评估、跨模型版本迁移、多 agent 协调与涌现、多模态经验编译、部署后修改下的安全。

## 实验结果

> 这是一篇综述，无原创实验。本节记录综述中汇总的关键经验证据与基准现状。

### 综述汇总的关键证据
- **SkillsBench**：86 任务 / 11 领域，curated skill 平均 +16.2 pp；但 84 个可比任务中 16 个出现 negative transfer——skill 注入并非全正向。
- **CoEvoSkills / SkillNet**：系统级 skill 共进化扩展该模式。
- **SimpleMem / AWM / CER**：memory-centered 系统在 long-context / web-agent 上无需参数更新即改进。
- **SkillRL / MetaClaw / Absolute Zero**：参数路径在 embodied / coding / reasoning 上显著增益。
- **Composer 2**：RL rollout 与部署同 coding harness 对齐。
- **Cursor 实时 RL**：生产 checkpoint 服务用户，用户响应聚合成奖励信号做频繁权重更新。
- **Agent Security Bench (ASB)**：10 场景 / 400+ tools / 23 攻防方法，最高平均攻击成功率 84.30%。
- **Agent-SafetyBench**：349 交互环境 / 2000 test cases / 8 风险类别，所有受测 agent 安全分 < 60%。
- **ATBench**：1000 审计轨迹 / 异质 tool pool / 延迟触发，把评估单位移到全轨迹。
- **SafeWork-R1**：相对 Qwen2.5-VL-72B 在安全相关 benchmark 平均 +46.54%，且不损通用能力。
- **IsolateGPT**：执行隔离架构在 3/4 查询下性能开销 < 30%。

### 当前 benchmark 局限（§8）
- 度量单时点任务成功率，而非「同一 evolving agent 是否随时间变好」。
- 缺乏 backward retention、forward gain、cost-per-gain、safety delta 的纵向记录。
- 无 established scaling relation 连接「积累经验量」与「能力」。
- SIP-Bench 作为 protocol layer 包装现有 benchmark（SkillsBench, tau-bench 等），将其转成可复现纵向评估。

![[page50_fig1.jpeg|900]]

> 图 9（论文 Figure 9）：SIP-Bench 协议。T0 初始 agent / T1 post-adaptation / T2 post-drift，replay-adapt-heldout 三分区，输出 normalized run records / summary records / audit-ready evidence。

## 深度分析

### 研究价值评估

#### 理论贡献
- **统一运行时对象 $A_t$**：把「部署态自进化 agent」从工程话语提升为科学对象。harness 不再是「围绕模型的胶水代码」，而是经验基础设施。
- **更新面分层**：明确 skill / memory / environment / parameter / meta 五个更新面，每个面有独立的 input、更新规则、验证条件，避免「self-improving」一词被滥用为黑箱。
- **三代演进叙事**：给出从 ReAct 到 Cursor/Claude Code 的清晰脉络，让后续工作能定位自身位置。
- **纵向评估形式化**：SIP-Bench 的 T0/T1/T2 + FG/BR/IE/PDS/NIS 指标集，是 continual learning 评估在部署态 agent 上的首次系统化迁移。

#### 实际应用价值
- **工程团队**：可直接用 `A_t = ⟨M, H, U, E⟩` 作为部署 agent 的架构 checklist，明确哪些状态 mutable、谁有权改、改了如何验证。
- **skill / memory 平台**：ClawHavoc 案例直接提示 skill marketplace 需要的 admission test、least privilege、registry audit、versioning、isolation 等供应链安全机制。
- **RL 团队**：§6.5 明确瓶颈是 trace-to-update 系统（轨迹选择、采集、信号提取、同 harness 训练基础设施）而非新的 policy-gradient 变体——直接影响研发资源分配。
- **安全团队**：表 6 的 attack-defense map 直接可作为自进化 agent 的威胁建模模板。

#### 领域影响
- **短期**：成为「self-improving agent」子社区的通用引用锚点，后续工作会用 $A_t$ 与五更新面来定位自己。
- **中期**：SIP-Bench 若被采纳，会重塑 agent benchmark 的报告规范，让「声称 self-improving」必须附带纵向证据。
- **长期**：harness 作为科学对象的确立，可能催生「runtime engineering for self-evolution」这一新子领域，并与 AI safety 的 process-level governance 合流。

### 方法优势详解

#### 优势 1：贯通而非堆砌
本综述不是「skill + memory + RL + ... 各讲一遍」，而是用 $A_t$ 与经验流 $z_i = H(\tau_i)$ 把所有更新面串成一条经验生命周期。读者能看清一条轨迹从产生到写入参数的完整路径。

#### 优势 2：形式化直觉恰到好处
公式不假装是定理，而是「compact way to express constraint intuition」。例如 $J^\star(E) \le \sup_{\Pi_{LM}} J$ 明确说这是形式化直觉而非最优性定理——既给理论锚点又不overclaim。

#### 优势 3：产品级证据与学术工作并重
Composer 2、Cursor 实时 RL、Claude Code、OpenClaw、Hermes Agent 等产品级证据与学术工作并列引用，反映 Gen3 runtime 的真实状态，而非只看 paper prototype。

#### 优势 4：安全作为一等公民
不把安全放在附录，而是 §9 单独成章，并重构为「移动攻击面」+ mutable surface 威胁模型，与改进回路同构。

### 局限性分析

#### 局限 1：形式化停留在直觉层
$A_t$ 与 $J^\star(E)$ 是 notation 而非定理。缺乏可证明的 invariant（例如「何种条件下一次 harness update 一定不降低 $J$」）。作者坦诚承认，但这意味着框架目前是描述性而非预测性。

#### 局限 2：元层「self-evolve」的理论边界未深挖
§7 列出 MetaEvo / Autogenesis / Hyperagents / Agent0 等系统，但对「元层自身进化」是否会引发不收敛或目标漂移，只在 §9.3.4 简短讨论，缺乏如 Gödel Machine 那样的 proof-gate 形式化对照。

#### 局限 3：多 agent / 多模态经验处理偏薄
§10.7 / §10.8 承认多 agent 协调的「组织性涌现」证据稀薄、多模态经验缺乏 canonical structure。但综述正文对这些方向着墨也少，反映出整个子领域当前的薄弱。

#### 局限 4：SIP-Bench 缺乏已落地实例
SIP-Bench 是 protocol layer 提议，但综述未给出在具体 benchmark 上跑通的完整纵向结果，目前仍是 design proposal。

#### 局限 5：引用时间线偏向 2026
大量引用集中在 2026 年（很多 arXiv 2602/2603/2604/2605 编号），反映该方向爆发但尚缺时间沉淀；部分被引工作的可复现性与影响力有待验证。

### 适用性与场景分析

#### 适用场景
- 做自进化 agent 方向的 researcher 用来定位自己的工作在五更新面中的位置。
- 做 agent runtime 的 engineer 用来设计 mutable surface 与 update governance。
- 做 agent benchmark 的团队参考 SIP-Bench 设计纵向评估。
- 做 agent safety 的团队用表 6 做威胁建模。

#### 不适用场景
- 想要单一具体算法或可复现实验代码的读者——这是综述不是方法论文。
- 想要严格可证明安全保证的读者——目前整个领域都还做不到（§9.3.4 坦承）。

## 与相关论文对比

### 与 Silver & Sutton "Era of Experience" 对比
- **关系**：本文是 Era of Experience 命题在 agent + runtime 层的工程化展开。
- **本文补充**：给出 harness 作为经验基础设施的具体机制；Silver/Sutton 更偏原则宣言。

### 与 Voyager / SkillRL / SkillBench 路线对比
- **关系**：本文 §3 把 Voyager→SkillRL→SkillBench→SkillOS 串成 skill lifecycle 演化线。
- **本文改进**：提出 $\sigma = \langle M, I, R, A \rangle$ 与三阶段 lifecycle 作为统一模板，而非各系统各自表述。

### 与 continual learning 经典文献对比
- **关系**：§8 把 CL 的 backward/forward transfer 概念迁移到部署 agent 纵向评估。
- **本文改进**：CL 评估任务序列的稳定性；SIP-Bench 把 held-out generalization 作为核心 SI 测试。

### 与 RLHF / Constitutional AI 安全路线对比
- **关系**：§9 明确 RLHF/CAI 是必要起点但不足够——它们对齐发布前快照，自进化把对象变成持续变化的进程。
- **本文改进**：提出 process-level safety 与 runtime governance（IsolateGPT、Anthropic 的「model decides what to attempt, tool system decides what to permit」三检查点模式）。

## 技术路线定位

### 所属技术路线
本文属于 **部署态自进化智能体 (deployed self-improving agents)** 这一新兴技术路线，核心特点：
- 经验在部署期产生、编译、复用
- 更新面分层（skill / memory / environment / parameter / meta）
- harness 作为第一类科学对象
- 纵向评估 + process-level safety 作为必要条件

### 技术路线发展历程
```
Gödel Machine (proof gate) → Reflexion (verbal feedback) → Voyager (skill library)
   → SWE-agent/OpenHands (agent-computer interface) → Claude Code/Cursor/Codex (productized runtime)
   → MetaClaw/OpenClaw-RL (deployed self-evolution) → 本综述 (统一框架) → SIP-Bench / 安全治理 / 元进化
```

### 本文在技术路线中的位置
- **承上**：整合 Voyager 以来 skill library、Gen2 runtime、Gen3 productized agent 的全部工程积累。
- **启下**：为后续「纵向评估协议落地」「元进化收敛性」「process-level safety invariant」提供起点。
- **关键节点**：这是该方向第一篇把 harness 形式化、把五更新面与元层组织进同一框架、并提出纵向评估协议的综述，具有锚定作用。

### 具体子方向
本文主关注 **runtime-centric self-improvement**，子方向地图：
- skill lifecycle（creation / use / evolution）
- agent memory self-evolution（content / representation / policy）
- environment as ceiling（executable → reusable → learnable）
- parameter-side consolidation（pre-deploy vertical / harness unit / post-deploy trace）
- meta-evolving agent（TaskAgent-internal vs persistent meta-layer）

## 未来工作建议

### 作者建议的开放问题（§10）
1. **Elicitation vs Acquisition**：外部改进到底是激发了潜在能力还是真的获取了新能力？需设计实验区分。
2. **外部经验参数化巩固**：何种 summary of accumulated experience 足以写入权重？promotion criterion 缺失。
3. **弱反馈下 credit assignment**：长轨迹、稀疏 reward、approximate verifier 下如何归因到具体 step/skill/memory。
4. **自生成经验稳定性**：自训练数据会窄化分布，需要周期性外部 grounding 与 drift 检测。
5. **纵向评估**：建立经验量与能力的 scaling relation，instrument backward/forward transfer。
6. **跨模型版本迁移**：skill/memory/harness 在 base model 升级时如何不失效。
7. **多 agent 协调与涌现**：协调结构能否被适应获得；组织性涌现 vs 纯算力叠加如何区分。
8. **多模态经验编译**：视觉轨迹缺乏 canonical structure，skill extraction / memory writing / feedback 失真。
9. **部署后修改下的安全**：对持续变化系统定义并维持形式安全 invariant。

### 基于分析的延伸建议
1. **元进化的收敛性理论**：把 Gödel Machine 的 proof-gate 与现代 empirical selection（Darwin Gödel Machine）做形式对照，给元层 self-modify 一个可判定的停止条件。
2. **SIP-Bench 落地实证**：在 SkillsBench / tau-bench 上跑完整 T0/T1/T2，报告 FG/BR/IE/PDS/NIS，验证协议可行。
3. **trace-to-update 系统工程**：针对 §6.5 的四个工程问题（轨迹选择、采集、信号提取、同 harness 训练）做独立系统工程研究。
4. **经验编译的可解释性**：$z_i = H(\tau_i)$ 这一编译过程的可审计性——把「经验如何被压缩」从黑箱变成可追溯。

## 我的综合评价

### 价值评分

#### 总体评分
**8.5/10** — 自进化智能体方向的奠基性综述：首次把 harness 形式化为经验基础设施、把五更新面与元层组织进同一框架、提出 SIP-Bench 纵向评估协议、把安全重构为移动攻击面。叙事贯通、形式化直觉恰到好处、产品级证据与学术工作并重。扣分在于形式化停在直觉层、元层收敛性未深挖、多 agent/多模态偏薄、SIP-Bench 缺落地实例。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 9/10 | 首次给「部署态自进化 agent」统一框架与术语；harness 作为科学对象的确立是范式级 |
| 技术质量 | 8/10 | 形式化直觉恰到好处、notation 一致；但停留在描述性而非预测性 |
| 实验充分性 | 7/10 | 综述无原创实验；汇总证据翔实但 SIP-Bench 未落地实例 |
| 写作质量 | 9/10 | 88 页结构清晰，章节衔接紧凑，图示精准；偶有 2026 引用密度过高导致的可读负担 |
| 实用性 | 9/10 | 对 researcher/ engineer/safety 团队都有直接 checklist 价值；框架可直接用于架构设计 |

### 突出亮点
- $A_t = \langle M_{\theta_t}, H_t, U_t, E_t \rangle$ 与经验编译 $z_i = H_{t_i}(\tau_i)$ 把整个方向形式化。
- 五更新面 + 元层的生命周期框架，让「self-improving」不再黑箱。
- SIP-Bench 的 T0/T1/T2 + FG/BR/IE/PDS/NIS 指标集，是 agent 纵向评估的首次系统化提议。
- 安全重构为「移动攻击面」+ mutable surface 威胁模型（表 6 可直接做威胁建模模板）。
- 三代演进叙事 + 产品级证据，真实反映 Gen3 runtime 状态。

### 重点关注
- harness 作为经验基础设施这一**范式提议**是否会被社区广泛采纳为通用术语。
- SIP-Bench 是否会变成 agent benchmark 的报告规范。
- §9.3.4 提出的「self-improvement loop 能否保持全局安全边界」是整个方向的决定性开放问题。

### 可借鉴点
- 用 `A_t = ⟨M, H, U, E⟩` 作为部署 agent 架构 checklist。
- skill 的 $\sigma = \langle M, I, R, A \rangle$ 四元组与三阶段 lifecycle 可直接指导 skill 平台设计。
- 表 6 的 attack-defense map 可作为自进化 agent 安全设计的模板。
- §6.5 的「瓶颈是 trace-to-update 系统而非 policy-gradient 变体」可指导 RL 团队研发资源分配。
- 「model decides what to attempt, tool system decides what to permit」三检查点模式可落地到具体 harness。

### 批判性思考
- **形式化是否过度**：$A_t$ 与 $J^\star(E)$ 目前是 notation 而非定理，需警惕「用公式包装直觉」带来的伪严谨感——作者已坦诚，但读者需保持判别。
- **元层 self-evolve 的边界**：§7 列出 MetaEvo / Autogenesis 等把元层自身作为进化对象的系统，但对「自我修改 update rule/evaluator 会否破坏其本应保证的 invariant」讨论偏短，这正是最危险的边界。
- **2026 引用密度**：大量 2602/2603/2604 引用反映方向爆发，但其中不少工作尚未经时间检验，引用权重需独立判断。
- **SIP-Bench 的激励相容**：纵向评估协议设计良好，但若没有社区共识的强制报告标准，是否会被采纳仍是政治问题。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[Era of Experience|Silver & Sutton, Era of Experience]] — 原则宣言，本文是其 runtime 层工程化展开。
- [[Voyager]] — Gen2 skill library 起点，本文 §3 形式化其思想。
- [[Reflexion]] — Gen1 verbal feedback / self-reflection 代表，本文把它定位为 episode 内先驱。
- [[Darwin Gödel Machine]] — 自修改 + 经验选择，本文 §1 引为 proof→experience 转变案例。
- [[Composer 2|Composer 2 / Cursor RL / Codex]] — 产品级 post-deploy RL 训练的代表证据。

### 背景相关
- [[ReAct]] / [[WebGPT]] / [[SayCan]] — Gen1 task-bounded loops。
- [[MetaGPT]] / [[AutoGen]] / [[LangGraph]] / [[SWE-agent]] / [[OpenHands]] — Gen2 persistent runtime。
- [[OpenClaw]] / [[Hermes Agent]] / [[Claude Code]] / [[Cursor 3]] — Gen3 productized runtime。

### 后续工作
- [[SIP-Bench]] 落地实证研究
- [[ClawHavoc]] skill 供应链安全案例研究
- [[MetaClaw]] / [[OpenClaw-RL]] / [[Agentic Harness Engineering]] — 部署态自进化 runtime 原型
- [[MetaEvo]] / [[Autogenesis]] / [[Hyperagents]] / [[Agent0]] — 元层自身进化

## 外部资源
- 本地 PDF：`/Users/lwm/Downloads/51177_Self_Improving_Agents_in.pdf`（88 页）
- 论文首页标注 HomePage 与 GitHub（未在文本中给出完整 URL，需从 PDF 原文链接获取）
- 图片索引：[[index|Self_Improving_Agents 图片索引]]
- 提取图片目录：`/Users/lwm/WorkSpace/obsidian/AgentRepo/20_Research/Papers/自进化智能体/Self_Improving_Agents/images/`

> [!tip] 关键启示
> 让 agent 部署后持续变强，本质是「从轨迹到能力」的问题：必须捕获经验、分配到正确的更新面、验证其价值、并在系统变化时保持控制——harness 是这一切发生的基础设施。

> [!warning] 注意事项
> - 本综述的形式化是描述性直觉而非可证明定理，引用其公式时勿overclaim。
> - 大量 2026 年引用工作尚需时间检验，追引时建议独立核查。
> - SIP-Bench 目前是 protocol 提议，尚无公开完整纵向结果实例。
> - 自进化的安全不是附加项而是移动攻击面，必须与改进回路同构设计。

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐阅读。这是「自进化智能体」方向的奠基性综述，首次给出 harness 作为经验基础设施的统一框架、五更新面 + 元层生命周期、SIP-Bench 纵向评估协议与移动攻击面安全模型。任何做 agent self-improvement / runtime / skill / memory / post-deploy RL / agent safety 的人都应通读，作为定位自身工作的地图。
