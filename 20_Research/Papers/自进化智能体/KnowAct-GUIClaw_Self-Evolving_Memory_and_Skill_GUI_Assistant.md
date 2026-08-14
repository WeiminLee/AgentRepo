---
date: "2026-07-29"
paper_id: "2607.12625"
title: "KnowAct-GUIClaw: Know Deeply, Act Perfectly, Personal GUI Assistant with Self-Evolving Memory and Skill"
authors: "Yunxin Li, Jinchao Li, Shibo Su, Zhenran Xu, Chenrui Zhao, Tongshu Bian, Xiaoman Liang, Meishan Zhang, Baotian Hu, Min Zhang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - GUI-Agent
  - Self-Evolving-Skill
  - Experience-Memory
  - Host-Executor
  - Know-Route-Act-Reflect
related_papers: []
quality_score: "8.2/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# KnowAct-GUIClaw: Know Deeply, Act Perfectly, Personal GUI Assistant with Self-Evolving Memory and Skill

## 核心信息
- **论文ID**：arXiv:2607.12625
- **作者**：Yunxin Li, Jinchao Li, Shibo Su, Zhenran Xu, Chenrui Zhao, Tongshu Bian, Xiaoman Liang, Meishan Zhang, Baotian Hu, Min Zhang
- **机构**：Lychee Team，哈尔滨工业大学（深圳）/ 深圳河套地区人工智能训练平台
- **发布时间**：2026-07-15（v2）
- **会议/期刊**：预印本（cs.CL, cs.CV）
- **链接**：[arXiv](https://arxiv.org/abs/2607.12625) | [PDF](https://arxiv.org/pdf/2607.12625) | [代码](https://github.com/HITsz-TMG/KnowAct) | [项目主页](https://shibosusu.github.io/KnowAct-GUIClaw/)

## 摘要翻译

### 英文摘要
OpenClaw has emerged as a leading agent framework for complex task automation, yet its existing variants face two core bottlenecks: insufficient cross-platform GUI interaction support and no built-in self-evolution mechanism. … KnowAct-GUIClaw, a novel Know-Route-Act-Reflect framework … a pluggable GUI subagent with an experience-attributable memory system and self-evolving skill library … achieves the best performance (64.1%) on the long-horizon MobileWorld benchmark … memory and skills transferable across base models, improving by 8.5% with Kimi-2.6 and 16.2% with Qwen3.5-35B-A3B.

### 中文翻译
OpenClaw 已成为复杂任务自动化的主流 agent 框架，但其现有变体存在两个核心瓶颈：跨平台 GUI 交互支持不足，且没有内置自进化机制。为此作者提出个人助手"Know Deeply, Act Perfectly"范式——人机交互与任务运行经验的累积直接提升执行准确率与效率，统一认知理解与操作执行。基于此范式提出 **KnowAct-GUIClaw**，一个 **Know–Route–Act–Reflect** 四阶段框架：宿主 agent 利用累积的交互经验与任务相关知识做长时程任务分解与分配（Know）；可插拔的 GUI 子 agent 配备**经验归因记忆系统**（Know）与**自进化技能库**（Act），实现跨平台迁移与快速通路集成；框架持续存储用户画像与反馈以提升分解与工具调用准确率。在 Android/iOS/HarmonyOS/Windows 上实验显示，开源 Kimi-2.6 配置在 MobileWorld 取得 64.1% SOTA，超过 Seed-2.0-Pro、GPT-5.5 等闭源模型；记忆与技能可跨模型迁移（Kimi-2.6 +8.5%，Qwen3.5-35B-A3B +16.2%）。

### 核心要点提炼
- **研究背景**：OpenClaw 式个人助手在真实 GUI 任务（跨 app、长时程、部分可观测）上低效且脆弱，成功/失败轨迹用后即弃。
- **研究动机**：把"经验"沉淀为可复用的**记忆 + 技能**，让 GUI 控制从一次性探索变为持续自进化。
- **核心方法**：宿主-执行器双层协作 + Know-Route-Act-Reflect 循环 + 经验记忆 + 状态校验技能库 + Deeplink/Intent 快捷方式。
- **主要结果**：MobileWorld GUI-Only 64.1% pass@1（SOTA）；技能复用使 GUI 步数 −3.3、token −6%；跨模型迁移有效。
- **研究意义**：为"无权重更新的 agent 自进化"提供了记忆/技能双通道、宿主-执行器分工的工程化范式。

## 研究背景与动机

### 领域现状
LLM agent 正从一次性对话转向**有状态、长时程的个人助手**（OpenClaw/Nanobot/Hermes）。同时 GUI agent（AppAgent、Mobile-Agent、CogAgent、OS-Atlas、ShowUI、UI-TARS、Aguvis）在屏幕截图驱动的动作生成上大幅进步。但两类工作长期割裂：通用助手框架缺 GUI 能力，GUI agent 缺记忆与自进化。

### 现有方法的局限性
把独立 GUI agent 塞进 OpenClaw 存在四个痛点：
1. 跨 app 高层指令中间数据易丢失，强制指定 app 易产生 app-分配幻觉；
2. GUI 观测天然不完整（截图/a11y 树/前台 app/历史轨迹各只见碎片）；
3. 成功/失败轨迹用后即弃，重跑同类任务要重新探索；
4. 缺少 deeplink/intent/预定义序列等非视觉快捷方式，且无法安全固化为长期技能。

### 研究动机
"Knowing Deeply, Acting Perfectly"——行动前检索经验、行动中把 GUI 当部分可观测决策过程并记录结构化证据、行动后把轨迹蒸馏为技能或泛化记忆，使后续运行复用操作知识而非重复探索。

## 研究问题

**核心问题**：如何赋予 OpenClaw 式 agent 高效视觉 GUI 交互能力，同时通过持续学习从执行经验中自进化，且支持跨平台/跨模型迁移？

## 方法概述

### 核心思想
把 GUI 自动化建模为**宿主 agent + 轻量 GUI 执行器**的协作（而非单体 GUI agent）。宿主拥有面向用户的上下文（对话、工作区记忆、用户画像、外部工具、编排），决定**做什么**；GUI 执行器拥有截图感知、动作归一化、设备后端、技能校验、轨迹记录，决定**怎么做**。仅当确实需要视觉交互时才调用 GUI 子 agent。

### 方法框架

#### 整体架构：Know–Route–Act–Reflect 循环

![[know-route-act-reflect.png|800]]

> 图2：KnowAct-GUIClaw 执行循环。两类持久存储——**记忆与历史存储**、**技能与快捷方式存储**——为每个阶段提供顾问式上下文。Know 收集证据组装推理上下文；Route 排序 app 候选并把请求变成单 GUI 任务或有序多 app 工作流，子任务通过 blackboard 交换类型化数据；Act 在 GUI 原语/技能/deeplink-intent/干预动作的混合动作空间上运行 observe–reason–act 循环；Reflect 把每条轨迹蒸馏为更新的技能与经验记忆，反馈回存储。

#### 各模块详细说明

**模块1：Know（上下文收集与宿主控制）**
- **功能**：行动前主动检索 GUI 记忆、候选技能（语义相似，顾问式，不覆盖当前指令）；policy memory 直接注入而非排序。
- **宿主主动召回**：宿主保留运行会话上下文，仅在判断相关时召回会话历史/agent 记忆/用户画像；指令模糊时基于记忆提出可覆盖的默认假设。
- **宿主中心控制**：当对话上下文/记忆/非 GUI 工具足以解决子任务且无需观测设备本地 GUI 状态时，宿主**直接处理**；只有需要 live app 会话、视觉 grounding、跨 app 操作、文本输入或设备端验证时才下发 GUI 任务。降低 hand-off 与昂贵的 GUI 轨迹。

**模块2：Route（任务分解与信息契约）**
- **功能**：路由策略输出单 GUI 任务或有序多 app 工作流。多 app 情况下每个子任务是目标级元组 $(g_i, h_i, I_i, O_i)$：$g_i$ 为 app 内目标，$h_i$ 可选限定 app，$I_i$ 声明所需输入，$O_i$ 声明应返回值。
- **Blackboard 信息传递**：子任务只能读 $B_{i-1}[I_i]$，只写 $E(\tau_i, O_i) \to B_i[O_i]$：

$$G(g_i, h_i, B_{i-1}[I_i]) \rightarrow \tau_i, \qquad E(\tau_i, O_i) \rightarrow B_i[O_i]$$

  缺失必需输入或声明输出则 **fail closed**，而非在残缺状态上跑子任务或让后续任务臆造值。

![[blackboard-subgoal.png|700]]

> 图4：Route 阶段 blackboard 中介执行。短期 blackboard $B$ 存储已知的类型化输入输出；每个子任务检查声明输入、运行 observe–reason–act 产生轨迹 $\tau_i$、只写回声明输出。缺失则 fail closed。

**模块3：Act（混合 GUI–快速通路执行）**
- **混合动作空间**：

$$\mathcal{A}=\mathcal{A}_{\mathrm{gui}}\cup\mathcal{A}_{\mathrm{skill}}\cup\mathcal{A}_{\mathrm{shortcut}}\cup\mathcal{A}_{\mathrm{ask}}$$

  - $\mathcal{A}_{\mathrm{gui}}$：tap/swipe/scroll/text/nav/wait 等类人原语
  - $\mathcal{A}_{\mathrm{skill}}$：从可复用 GUI 行为蒸馏的技能
  - $\mathcal{A}_{\mathrm{shortcut}}$：Android deeplink/intent，验证后绕过长导航
  - $\mathcal{A}_{\mathrm{ask}}$：需用户输入/授权时的干预动作
- **Observe–Reason–Act 循环**：$p_t \to o_t \to a_t \to e_t \to o_{t+1}$，prompt 携带子任务、blackboard、policy memory、界面提示、可用技能；归一化步骤把各模型输出映射为统一动作格式。
- **技能（Skills）**：每个技能含标识符、app/platform 范围、描述、参数、可靠性计数器、有序步骤。稳定字段（包名/坐标/组件/intent payload）预先固定，任务相关值为占位符运行时 grounding。每子任务前按词法+embedding 检索 app 内 Top-5 候选，用轻量 applicability prompt 选一个有用前缀或全拒。**每步前**通过确定性 state contract（或视觉 valid-state check）校验期望状态；不匹配则有限恢复子目标/跳过可选障碍步/回退普通 GUI 执行。

![[gui_memory_case.png|700]]

> 图3：经验记忆在低层控制开始前改变任务上下文。无记忆时 GUIClaw 困在 Mastodon 移动设置走非生产路径；有记忆时 Know 阶段提供顾问式教训（高级邀请链接需 web 管理面板），从而切换到生产界面。经验记忆引导 app 选择、分解与恢复，而实时屏幕观测仍 grounding 每个动作。

**模块4：Reflect（轨迹蒸馏与技能进化）**
- **Post-run 总结**：把轨迹压缩为"执行到哪、剩什么"的短记，使部分/阻塞任务成为可恢复检查点。无有效信号的 run（空/取消/超时前无进展/完全由已复用技能完成）不写入长期存储。
- **技能抽取**：把 GUI 事件重写为结构化证据（任务/平台/observed apps/动作序列/参数/截图/目标控件提示/推断 state contract），视觉 LLM 在受限 prompt 下只允许生成声明式动作序列。候选技能经支持动作、声明参数、可执行固定字段、可复用 app 范围、valid-state 覆盖检查；离线抽取对短/异常轨迹过滤、保留有界成功前缀、聚类结构相同技能、记录成功计数。
- **技能进化**：**修复优先于新抽取**。轨迹显示已复用技能失败时，记录失败步/屏幕证据/错误/原技能/先前反馈，evolution prompt 原地更新该技能（收窄描述、加 guarded 可选障碍处理、刷新过期目标与 state contract），但**不得**用无关工作流替换或加入破坏性终止动作。仅当无失败复用技能时才从可复用行为挖掘新技能。
- **快捷方式校验**：从 app manifest 挖掘候选作为 discovery evidence 而非可信动作；验证 run 记录前台 app/ADB 输出/UI 树/截图，verifier 返回可用性/页面状态/payload 保留/参数/能力描述；仅 page-validated 记录晋升为一步技能。
- **经验记忆**：借鉴 ReasoningBank，把每条轨迹格式化为简洁动作-UI 摘要，用独立成功/失败 prompt 诱导至多几条可操作记忆项；跳过短/异常轨迹，按轨迹级解析 outcome 与 app，限制每任务保留条数，丢弃同 app 内近重复。路由用其选 app 与分解模式，GUI agent 用其作布局/快捷方式可靠性/恢复提示。

### 关键创新

1. **宿主-执行器双层协作 + 可恢复 GUI 任务接口**——把 GUI 当子 agent 而非单体，宿主选择性委派，输出标准化（完成/部分完成/阻塞）+ 进度更新 + 恢复线索；不完整 run 作为可复用检查点。
2. **Blackboard 类型化信息契约 + fail-closed**——跨 app 数据流显式声明输入输出，杜绝臆造中间值，长时程多 app 任务的"记忆衰减/目标漂移"被结构性解决。
3. **记忆/技能双通道自进化 + 状态校验**——经验记忆（文本策略，顾问式）与可执行技能（参数化、state-validated）分工；技能修复优先于新建，避免破坏性替换。
4. **混合动作空间含 deeplink/intent 快捷方式 + page-validated 晋升**——把非视觉捷径纳入统一动作空间并做严格页面校验，兼顾效率与可靠性。

## 实验结果

### 数据集
- **MobileWorld（主基准）**：201 任务/20 app，使用 117 任务 GUI-Only 子集，原生确定性评估器，50 步上限。主指标 single-run SR（pass@1），pass@3 仅作重复尝试上界。
- **AndroidDaily（端到端补充）**：按类型/复杂度/歧义分组，多任务需返回显式答案而非仅操作 UI；GUI-only 任务用 qwen3.5-flash judge，答案任务由两位人类专家评分（正确 1.0，部分 0.5）。在 iOS 设备评估。

### 实验设置
- **基线**：通用模型（Seed-2.0-Pro 63.2、GPT-5.5 62.4、Gemini-3.1-Pro 58.1、Claude-Opus-4.7 56.4、Kimi-K2.6 55.6 等）；Agentic 系统（Gemini-3-Pro+UI-Ins-7B 55.6、GPT-5+UI-Ins-7B 54.0 等）；专用 GUI 模型（GUI-Owl-1.5-32B 43.9、ForgeOwl-8B 41.0、MAI-UI-235B 39.7 等）。
- **默认配置**：Qwen3.5-397B-A17B 宿主 + Qwen3.5-35B-A3B GUI 执行器；Kimi-K2.6 配置中 Kimi 同时担任宿主与执行器。
- **效率指标**：SR + GUI steps + GUI task 调用数 + GUI-trace tokens（total）+ host tokens（host total，含外部工具调用）。

### 主要结果

#### 主实验（MobileWorld GUI-Only pass@1）

| 模型/配置 | SR (%) |
|---|---|
| Seed-2.0-Pro（闭源） | 63.2 |
| GPT-5.5（闭源） | 62.4 |
| Gemini-3.1-Pro-Preview | 58.1 |
| Claude-Opus-4.7 | 56.4 |
| Kimi-K2.6（plain） | 55.6 |
| Qwen3.5-397B-A17B（plain） | 42.7 |
| Qwen3.5-35B-A3B（plain） | 24.8 |
| **Ours: 35B + host, Kimi-derived memory & skills** | **41.0** |
| **Ours: 397B host acts directly** | **46.2** |
| **Ours: Kimi-K2.6 + host & memory** | **61.5** |
| **Ours: Kimi-K2.6 + host, memory & skills** | **64.1（SOTA）** |

> 开源 Kimi-2.6 + 记忆 + 技能达 64.1%，超过所有闭源 agentical 模型与 agentic 系统。Qwen3.5-35B 从 24.8 → 41.0（+16.2），证明记忆/技能可跨模型迁移。

#### 消融与效率（Table 2）

| Config | Setting | SR (%) | GUI steps | GUI tasks | Total tokens | Host tokens |
|---|---|---|---|---|---|---|
| A | 35B exec only | 24.8 | 26.7 | 1.0 | 281k | -- |
| B | +host & mem | 34.5 | 26.8 | 2.3 | 279k | 65,224 |
| C | +skills | 37.9 | 25.1 | 2.5 | 278k | 63,792 |
| D | 397B exec only | 40.7 | 26.1 | 1.0 | 254k | -- |
| E | +host & mem | 43.3 | 26.8 | 1.4 | 273k | 10,096 |
| F | +skills（host 直解） | 46.2 | 23.7 | 1.7 | 261k | 10,982 |

**关键发现**：
- Host+memory 提升准确率，total token 基本持平（35B）或仅 +7%（397B），增益来自更优任务组织而非更大执行预算。
- Skills 降低 GUI steps 与 total tokens（397B：26.8→23.7 步，token −5%）同时 SR 上升——更短轨迹 + 更少截图观测。
- **F 配置最优**：397B 宿主直解合格子任务，SR 46.2 且两类成本最低（host token 仅 10,982 vs C 的 63,792）。

#### 技能复用效应（Table 3，仅统计调用技能的任务）
- GUI steps/task：−3.3（两执行器一致）
- total tokens：−6.2%（35B）/ −5.9%（397B）
- single-run SR：+4.9（35B）/ +1.9（397B）

#### AndroidDaily（Table 4，iOS）
- Ours(Resolved) 总分 78.61，远超 UI-TARS-1.5（56.64）、Step-GUI-8B（52.50）；在 **Analyze** 与 **Complex** 任务上优势最大（黑板信息传递 + 检索记忆减少重复求解）。

#### 跨平台检查
- HarmonyOS：48/63（76.2%）；Windows：21/30（70.0%）——同一接口在 Android 评估栈外仍可用。

### 实验结果图

![[front.png|700]]

> 图1：MobileWorld GUI-Only 任务 SR 对比。灰条为专用 GUI 模型，彩色外条为通用模型族，高亮条为带记忆与技能的 KnowAct-GUIClaw 变体——达 SOTA 且记忆/技能对不同基座均有效。

![[case_multi-task_tool_and_gui.png|700]]

> 图7：宿主中介恢复的会议地点任务。Email GUI 任务只返回模糊酒店名，宿主通过 web search 解析完整地址后再下发 Messages 与 Maps GUI 任务，Maps 报告步行 13 分钟。结合部分 GUI 证据与外部工具，同时保留类型化子任务边界。

## 深度分析

### 研究价值评估

#### 理论贡献
- **记忆/技能双通道自进化范式**：把"无权重更新的 agent 自进化"明确拆为**顾问式文本经验记忆**（routing/恢复提示）与**参数化状态校验技能**（可执行前缀），二者分工清晰、写入/校验/淘汰规则明确，是对 Reflexion/Voyager/KnowAgent 路线的工程化整合与推进。
- **POMDP + 宿主-执行器分工的形式化**：把 GUI 控制定义为部分可观测决策过程并交由轻量执行器，宿主只做编排——为"通用助手 + GUI 子 agent"提供了清晰边界与可恢复接口。

#### 实际应用价值
- 跨平台（Android/iOS/HarmonyOS/Windows）个人助手、跨 app 长时程工作流、登录保护环境多步操作。
- 跨模型迁移：Kimi 蒸馏的记忆/技能可给 Qwen 用，降低对单一强模型的依赖。

#### 领域影响
- 短期：为 GUI agent benchmark（MobileWorld/AndroidDaily）提供新 SOTA 与强基线。
- 中期：推动"宿主-执行器 + 混合动作空间 + 经验沉淀"成为个人助手框架的标准组件。
- 长期：agent 记忆/技能的可迁移性与状态校验可能成为自进化安全性的范式要素。

### 方法优势详解
1. **效率一等公民**：仅视觉交互时才调 GUI 子 agent，宿主直解合格子任务 + deeplink/intent 捷径，token 与步数双降。
2. **fail-closed 信息契约**：blackboard 类型化 IO 杜绝跨 app 臆造，长时程任务鲁棒性提升。
3. **技能修复优先 + 状态校验**：避免破坏性替换，每步 state contract 校验使技能复用安全可靠。

### 局限性分析
1. **跨模型迁移仅验证 Kimi→Qwen 单向**：作者明确不假设通用 model-independent 迁移；反向及更多模型族待验证。
2. **跨平台评估较弱**：HarmonyOS/Windows 为手工设计任务集、弱 Android 绑定任务手工初始化、qwen3.5-flash 判定，规模与严格性不及 MobileWorld。
3. **AndroidDaily 部分任务不可用**：resolved vs all 差距（78.61 vs 64.89）反映 app 可用性/环境失配占端到端失败相当比例，非策略质量单一因素。
4. **技能/快捷方式依赖页面校验**：state contract 与 valid-state check 在动态 UI 上可能失效；evolution prompt 的"不得加入破坏性终止动作"是软约束，长期安全性需进一步门控。

### 适用性与场景分析
- **适用**：跨 app 长时程、需中间数据传递、有重复导航模式、有 deeplink/intent 可用的移动/桌面 GUI 任务。
- **不适用**：纯 API 可解的任务（无需 GUI 子 agent）、高度动态/无稳定 state contract 的界面（技能校验难）、无 manifest 可挖掘快捷方式的平台。

## 与相关论文对比

### [[Verifiable_Self-Evolution_Open-Ended_Dialogue_Skills|Verifiable Self-Evolution for Open-Ended Dialogue Skills]] - 对比
- **差异**：该文关注把开放对话反馈转为可验证离线目标；KnowAct 关注 GUI 操作的经验记忆与可执行技能，验证来自 state contract/页面校验而非离线目标。
- **互补**：二者都强调"可验证自进化"，可验证对象不同（对话技能 vs GUI 技能）。

### [[From_Atomic_Actions_to_SOPs_EvoSOP|From Atomic Actions to SOPs (EvoSOP)]] - 对比
- **差异**：EvoSOP 把 SOP 作为高阶可调用工具、从轨迹抽取并合并/评估/剪枝；KnowAct 的技能粒度更细（参数化步骤 + state contract），且区分经验记忆与技能两通道。
- **关系**：同属"从轨迹蒸馏可复用过程"路线，KnowAct 多了 blackboard 信息契约与混合快捷方式。

### Reflexion / Voyager / KnowAgent / ReasoningBank - 背景对比
- Reflexion 存语言反馈；Voyager 建可执行技能库；KnowAgent 用动作知识库抑制规划幻觉；ReasoningBank 蒸馏成功/失败 rationale。KnowAct-GUIClaw 显式整合"文本经验记忆（ReasoningBank 风格）+ 可执行技能（Voyager 风格）"并在 GUI 跨平台场景落地。

### 对比总结
KnowAct-GUIClaw 的独特处在于：宿主-执行器分工 + blackboard fail-closed + 混合动作空间 + 双通道自进化，是把记忆/技能复用从语言/具身迁移到真实跨平台 GUI 的工程化集成。

## 技术路线定位

### 所属技术路线
本文属于 **"无权重更新的 agent 自进化（记忆 + 技能复用）"** 路线，子方向为 **GUI/个人助手的跨平台自进化**。

### 技术路线发展历程
```
Reflexion(语言反馈) → Voyager(可执行技能库) → KnowAgent(动作知识库)
   → ReasoningBank(成功/失败 rationale) → KnowAct-GUIClaw(记忆+技能双通道, GUI跨平台) → 可迁移/可验证自进化
```

### 本文位置
- **承上**：继承 Reflexion/Voyager/ReasoningBank 的记忆与技能复用思想，OpenClaw 式宿主-执行器架构。
- **启下**：提供跨模型迁移证据与 state-validated 技能范式，为可验证自进化、技能退休治理等后续工作奠基。

## 未来工作建议

1. **跨模型迁移双向验证**：当前仅 Kimi→Qwen，可验证 Qwen→Kimi 及更多模型族，研究迁移失效条件。
2. **技能退休/淘汰机制**：本文聚焦修复优先，但技能库长期膨胀与过期技能淘汰（参见 The Blind Curator）未深入，可结合 LLM judge 偏差治理。
3. **state contract 在动态 UI 上的鲁棒性**：探索学习式/概率式 state contract 替代确定性契约。
4. **可验证自进化闭环**：引入外生评估器对技能进化做门控，避免 self-authored verification 风险。

## 我的综合评价

### 价值评分
- **总体评分**：8.2/10 — 工程化集成度高，SOTA 结果扎实，记忆/技能双通道范式清晰；理论新颖性中等（多为已知思想整合），跨平台/迁移评估偏弱。

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 7/10 | 主要是 Reflexion/Voyager/ReasoningBank/OpenClaw 思想的工程化整合；blackboard fail-closed 与混合动作空间有新意 |
| 技术质量 | 8/10 | 四阶段循环设计严谨，技能 state contract 校验与修复优先规则明确 |
| 实验充分性 | 8/10 | MobileWorld 主基准 + 消融 + 效率 + 跨平台 + 跨模型迁移，基线覆盖闭源/专用 GUI；AndroidDaily/跨平台评估稍弱 |
| 写作质量 | 8/10 | 结构清晰，公式与图配合好；部分附录细节未在本体展开 |
| 实用性 | 9/10 | 开源代码、跨平台、跨模型迁移，直接可用于个人助手 GUI 自动化 |

### 突出亮点
- 开源 Kimi-2.6 + 记忆 + 技能 = 64.1% SOTA，超闭源 Seed-2.0-Pro/GPT-5.5。
- 技能复用同时降步数/token 并提准确率（效率与质量双赢）。
- Blackboard 类型化 IO + fail-closed 结构性解决跨 app 数据丢失。

### 重点关注
- **技能进化规则**：修复优先于新建、禁止破坏性替换、state contract 校验——这是自进化安全性的关键工程约束。
- **宿主直解（F 配置）**：强宿主不把一切塞给 GUI，是成本最优配置。

### 可借鉴点
- 类型化 blackboard + fail-closed 可用于任何跨工具/跨 agent 数据流。
- "顾问式记忆（不覆盖当前指令）+ 直接注入 policy"的检索策略区分。
- 技能可靠性计数器 + 聚类去重 + 成功计数排序的技能库管理。

### 批判性思考
- 跨模型迁移仅单向，"transferable" 表述略强于证据。
- 跨平台评估为手工小规模，76.2%/70.0% 数字需谨慎解读。
- evolution prompt 的软约束（不得破坏性替换）长期依赖 LLM 遵守，缺外生门控——与 self-authored verification 风险相关。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[From_Atomic_Actions_to_SOPs_EvoSOP|From Atomic Actions to SOPs (EvoSOP)]] — 同属轨迹蒸馏可复用过程，KnowAct 技能粒度更细 + 双通道
- [[Verifiable_Self-Evolution_Open-Ended_Dialogue_Skills|Verifiable Self-Evolution for Open-Ended Dialogue Skills]] — 可验证自进化不同对象（对话 vs GUI）

### 背景相关
- Reflexion / Voyager / KnowAgent / ReasoningBank — 记忆与技能复用路线基础
- OpenClaw / Nanobot / Hermes — 个人助手宿主框架

### 后续工作
- [[The Blind Curator|The Blind Curator]] — 技能退休治理与 LLM judge 偏差，补本文未深入的淘汰机制
- [[Self-Authored Verification Is Unreliable|Self-Authored Verification Is Unreliable]] — 自进化智能体外生验证门控

## 外部资源
- 代码：https://github.com/HITsz-TMG/KnowAct
- 项目主页：https://shibosusu.github.io/KnowAct-GUIClaw/
- 实验日志：https://github.com/HITsz-TMG/KnowAct/releases/tag/Result

> [!tip] 关键启示
> 把"经验"拆成**顾问式文本记忆**与**状态校验可执行技能**双通道，配合宿主-执行器分工与 fail-closed 信息契约，能让 GUI agent 在不更新权重的前提下持续自进化并跨模型迁移。

> [!warning] 注意事项
> - 跨模型迁移仅验证 Kimi→Qwen 单向，勿过度泛化
> - 跨平台评估为手工小规模，数字仅供参考
> - 技能进化的"禁止破坏性替换"为软约束，缺外生门控

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强烈推荐。智能体记忆 × 自进化技能库交叉方向的高相关工程化范例，SOTA 扎实且开源可复现。
