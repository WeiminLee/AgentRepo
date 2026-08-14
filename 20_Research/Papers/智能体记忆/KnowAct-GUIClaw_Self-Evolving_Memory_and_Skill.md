---
date: "2026-07-29"
paper_id: "arXiv:2607.12625v1"
title: "KnowAct-GUIClaw: Know Deeply, Act Perfectly, Personal GUI Assistant with Self-Evolving Memory and Skill"
authors: "Yunxin Li, Jinchao Li, Baotian Hu, Min Zhang（核心）；Shibo Su, Zhenran Xu, Chenrui Zhao, Tongshu Bian, Xiaoman Liang, Meishan Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - GUI智能体
  - 自进化技能
  - 长期用户记忆
  - 反思闭环
  - 技能状态契约
  - 黑板信息传递
quality_score: "7.5/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# KnowAct-GUIClaw: Know Deeply, Act Perfectly（自进化记忆与技能的个人 GUI 助手）

## 核心信息
- **论文ID**：arXiv:2607.12625v1（PDF 页边标注为 `arXiv:2607.12625v2 [cs.CL] 15 Jul 2026`，实际读到的是 v2 排版）
- **框架名称**：KNOWACT-GUICLAW（host = OpenClaw 风格运行时；executor = GUIClaw）
- **作者**：Lychee Team — Yunxin Li、Jinchao Li、Baotian Hu、Min Zhang（核心贡献者），通讯作者 Baotian Hu
- **机构**：哈尔滨工业大学（深圳）；深圳河套研究院（Shenzhen Loop Area Institute）；AI Training Platform
- **领域分类**：cs.CL（GUI 智能体 / 个人助手 / 记忆与技能复用）
- **链接**：[arXiv](https://arxiv.org/abs/2607.12625) | [PDF](https://arxiv.org/pdf/2607.12625) | [代码 HITsz-TMG/KnowAct](https://github.com/HITsz-TMG/KnowAct) | [实验日志](https://github.com/HITsz-TMG/KnowAct/releases/tag/Result)
- **一句话**：给 **OpenClaw 风格的个人助手**补上两块短板——**跨平台 GUI 操作能力**和**原生自进化机制**——做法是把执行拆成 **host（懂上下文、会调工具、管编排）+ GUI subagent（管截图感知与设备控制）** 两层，中间用**带类型的黑板（blackboard）**传值，跑完再把轨迹蒸馏成**经验记忆（文本策略）**和**状态校验的可执行技能（skill）**，两者反哺下一次的路由与执行。

![[2607.12625_front.png|700]]
*图 1：MobileWorld GUI-Only 子集 pass@1 对比。灰条=专用 GUI 模型，彩条=通用模型家族，高亮条=KnowAct-GUIClaw 变体。关键增量：Qwen3.5-35B 24.8 → 41.0（+16.2，用 Kimi 蒸馏的记忆+技能），Kimi-K2.6 55.6 → 64.1（+8.5）。*

## 摘要翻译

### 英文摘要
OpenClaw has emerged as a leading agent framework for complex task automation, yet its existing variants face two core bottlenecks: insufficient cross-platform GUI interaction support and no built-in self-evolution mechanism. ... we propose the "Know Deeply, Act Perfectly" paradigm for personal assistants, which holds that accumulated human-machine interaction and task-running experience directly improve execution accuracy and efficiency, unifying cognitive comprehension and operational execution. Based on this paradigm, we introduce KnowAct-GUIClaw, a novel **Know-Route-Act-Reflect** framework ... First, the host agent leverages accumulated interaction experience and task-relevant knowledge for long-horizon task decomposition and allocation (Know). Second, a pluggable GUI subagent with an experience-attributable memory system (Know) and self-evolving skill library (Act), enabling seamless cross-platform migration and fast-path integration. ... Extensive experiments across **Android, iOS, HarmonyOS and Windows** show that KNOWACT-GUICLAW achieves superior UI manipulation efficiency, accuracy and cross-platform adaptability. Especially, the GUIClaw with open-source **Kimi-2.6** models achieves the best performance (**64.1%**) on the long-horizon **MobileWorld** benchmark, beating all agential frameworks and closed-source agentical models, e.g., Seed-2.0-Pro and GPT-5.5. Additionally, the knowledgeable memory and execution skills supported by our framework are **transferable across diverse base models**, improving by **8.5%** with Kimi-2.6 and **16.2%** with Qwen3.5-35B-A3B.

### 中文翻译
OpenClaw 已成为复杂任务自动化的主流 agent 框架，但它现有的变体有两个核心瓶颈：**跨平台 GUI 交互支持不足**，以及**没有内建的自进化机制**。这两点限制了它适配异构设备生态，也让它无法通过"持续从执行经验中学习"提升性能。为解决这些问题，作者为个人助手提出 **"Know Deeply, Act Perfectly（知得深，做得准）"** 范式：主张**累积的人机交互经验与任务执行经验直接提升执行准确率与效率**，把"认知理解"与"操作执行"统一起来。基于此提出 **KnowAct-GUIClaw**，一个 **Know–Route–Act–Reflect** 框架。第一，host agent 利用累积的交互经验与任务相关知识做长程任务分解与分配（**Know**）；第二，一个**可插拔的 GUI subagent**，带有**可归因经验的记忆系统**（Know）与**自进化技能库**（Act），从而支持跨平台无缝迁移与 fast-path 集成。该框架还持续存储**用户画像与反馈**，以提升任务分解与工具调用的准确性。在 **Android、iOS、HarmonyOS、Windows** 上的实验表明其 UI 操作效率、准确率与跨平台适配性都更优。特别地，用开源 **Kimi-K2.6** 的 GUIClaw 在长程 **MobileWorld** 基准上取得 **64.1%** 的最佳成绩，超过所有 agent 框架与闭源 agentic 模型（如 Seed-2.0-Pro、GPT-5.5）。此外，本框架的知识记忆与执行技能**可跨不同基座模型迁移**：Kimi-2.6 上 +8.5 个点，Qwen3.5-35B-A3B 上 +16.2 个点。

### 核心要点提炼
- **研究背景**：LLM 个人助手（OpenClaw / Nanobot / Hermes）已经把渠道路由、工具扩展、可配置技能、会话持久化、结构化记忆做成一等公民；但大量真实任务只有 GUI 没有 API。
- **研究动机**：把一个独立 GUI agent 直接塞进 OpenClaw 有四宗罪——① 跨 app 高层指令的**中间数据**在自由文本摘要里丢失，硬性打 app 标签又引发**分配幻觉**；② GUI 观测天然不完整（截图/无障碍树/前台 app/动作历史各只是碎片）；③ 成功与失败轨迹**任务一结束就被丢弃**，同类任务要从零重学；④ 非视觉快捷路径（web search、Android deeplink/intent、预定义动作序列）**没被整合**，且未经页面校验就不能安全升格为长期技能。
- **核心方法**：**Know→Route→Act→Reflect** 四阶段闭环 + 两个持久存储（**memory & history store** / **skill & shortcut store**）；host 与 GUI executor 两层协作，中间是**带类型契约的黑板**；混合动作空间 $A = A_{gui} \cup A_{skill} \cup A_{shortcut} \cup A_{ask}$；Reflect 阶段做**轨迹蒸馏 → 技能抽取/技能就地修复 → 快捷方式页面校验 → 经验记忆归纳**。
- **主要结果**：MobileWorld GUI-Only 117 任务，Kimi-K2.6 配置 **64.1** SR（榜首，Seed-2.0-Pro 63.2 / GPT-5.5 62.4）；Qwen3.5-35B executor **24.8 → 34.5（+host&mem）→ 37.9（+skills）→ 41.0（用 Kimi 蒸馏的记忆+技能）**；397B host 直接参与达 **46.2**；技能让 GUI 步数从 26.8 降到 23.7、token 降约 5%；AndroidDaily resolved 78.61 / all 64.89；HarmonyOS 48/63（76.2%）、Windows 21/30（70.0%）。
- **研究意义**：把"记忆 + 技能"的自进化闭环第一次完整落到**可部署的跨平台个人 GUI 助手工程栈**上，并给出了"记忆与技能可跨模型家族迁移"的实证（Kimi→Qwen 方向）。

## 研究背景与动机

### 领域现状
两条主线在塑造 LLM agent：**ReAct 式**把推理与行动统一（Yao et al., 2023），**通用 agent 框架**把 planning / memory / tool / multi-agent 对话模块化成可替换的运行时积木（Zhou et al., 2023）。落地系统分两种气质：**OpenClaw / Nanobot 是"配置中心式"**——把消息渠道、外部工具与 MCP server、会话历史、长期 workspace 记忆、用户自撰技能都做成可声明的一等组件，行为**围绕**模型被规定，而不是交给模型；**Hermes 则强调适应**——把过往交互变成可复用 routine 后续调用。

GUI 侧则另有一条线：Mind2Web / WebArena / VisualWebArena（web）、AndroidWorld / AitW（移动）、OSWorld / OmniACT（桌面）提供了长程、可程序化判定的环境；AppAgent、Mobile-Agent、CogAgent、OS-Atlas、ShowUI、UI-TARS、Aguvis 则从模型侧提升感知、grounding 与视觉动作生成。作者的评价很克制：**这些工作提升的主要是"在基准交互环境内把任务做完"，而不是"跨任务复用经验"**。

记忆与技能复用线：Reflexion（口头反馈）、Generative Agents（反思记忆流）、Voyager（可执行技能库）、KnowAgent（动作知识库抑制规划幻觉）、**ReasoningBank**（把成功与失败的 rationale 蒸馏为可检索记忆）、LearnAct / CUA-Skill（GUI 侧的示范与工程化技能）。作者点出一个关键区分：**文本记忆保存的是"指导、理由、上下文"，可执行技能压缩的是"过程"——二者解决相关但不同的复用问题。** 这句话正是本文同时做两套存储的理由。

### 现有方法的局限性
把独立 GUI agent 直接接入 OpenClaw，长程个人助手场景下会**低效且脆弱**，四个具体原因（Introduction 原文）：

| # | 局限 | 本文的对应机制 |
|---|------|----------------|
| 1 | 跨 app 指令的中间值在自由文本摘要里丢失；强制打 app 标签又产生 app 分配幻觉 | **带类型的黑板** + 路由记忆给候选 app |
| 2 | GUI 观测天然不完整（截图/a11y 树/前台 app/动作史/模型思考各是碎片） | host 保管历史轨迹并向轻量 executor 下发可执行指导 |
| 3 | 成功/失败轨迹任务一结束就丢弃，同类任务重新启动 app、重走导航、重学捷径与失败模式 | **经验记忆 + 技能库**（Reflect 蒸馏） |
| 4 | 不整合非视觉快捷路径（web search / deeplink / intent / 预定义序列），且未经实时页面校验不能安全升格为长期技能 | $A_{shortcut}$ + **页面级 shortcut validation** |

### 研究动机
一句设计原则贯穿全文：**Knowing Deeply, Acting Perfectly**——
- **行动前**：从所有 agent 的记忆里取回任务相关的 app 候选、工具、policy、GUI 提示；
- **行动中**：把 GUI 控制当作 POMDP，记录结构化的轨迹证据或技能；
- **行动后**：把有用的 trace 转成技能库或泛化记忆，**让未来的运行使用"操作性知识"而不是重复探索行为**。

并且把 GUI 自动化**明确定位为"能干的 host + 轻量 GUI executor 的协作"，而不是一个单体 GUI agent**——这让"效率"成为一等目标：**只在真正需要视觉交互时才调 GUI subagent**，能用已验证技能和快 CLI 工具就用。

## 研究问题
**核心研究问题**：如何让 OpenClaw 风格的个人助手（a）高效可靠地跨平台操作 GUI，并且（b）具备**原生的自进化能力**——把每次执行的轨迹变成下一次可用的记忆与可执行技能？

拆成四个子问题：
1. host 与 GUI executor 之间应该用什么**接口契约**，才能让长程任务可断点恢复、可重排？
2. 跨 app 工作流的**中间数据**如何不靠自由文本摘要地传递？
3. 什么样的**技能表示**既能压缩导航步数，又不退化成"无根据的脚本回放"？
4. 记忆与技能的**写入 / 修复 / 复用**该由什么规则治理，才不会写进噪声？

### 形式化基础
- **GUI 自动化 = POMDP** $M = (S, A, O, T, \Omega, R, \gamma)$。定义性质是**部分可观测**：agent 永远看不到隐藏设备状态 $S$，只看到观测 $o_t$（截图 + 可选屏幕元数据 + 前台 app + 有界动作历史），它只是导航栈、登录与权限状态、异步加载、屏幕外表单值的一个投影。因此 GUI agent 必须**在不确定下行动并从错误中恢复**，不能假装界面全知。
- **host-centric 多智能体**：中央 orchestrator 持有会话状态、记忆、工具访问，把子任务委派给面向环境/工具的专用 agent。

## 方法概述

### 核心思想
**把"知识"与"过程"分成两套存储，把"编排"与"落地操作"分成两层 agent，中间用可校验的类型契约连接；每跑一次就往两套存储里回写一次。**

- 两套存储：**memory & history store**（文本经验、policy、会话历史、用户画像）与 **skill & shortcut store**（参数化、带状态契约的可执行过程）。二者对每个阶段都是**advisory（建议性）**的，**永不覆盖当前指令**。
- 两层 agent：**host** 决定 *what to do / which CLI tool*；**GUI executor（GUIClaw）** 决定 *how to carry it out on screen*（截图感知、动作归一化、设备后端、技能校验、轨迹记录）。
- **GUI task interface** 是二者的正式边界，每个 GUI task 返回三元组：**完成状态、简洁执行摘要、终止时的最终屏幕状态**。

### 方法框架

![[2607.12625_know-route-act-reflect.png|700]]
*图 2：KnowAct-GUIClaw 执行闭环。两个持久存储向每个阶段供给建议性上下文；Know 收集证据组装推理上下文，Route 排序 app 候选并把请求转成单个 GUI task 或有序多 app 工作流（子任务间通过黑板交换类型化值），Act 在混合动作空间上跑 observe–reason–act 循环，Reflect 把每条轨迹蒸馏成更新后的技能与经验记忆回写存储。*

#### 阶段一：Know — 上下文收集与 host 控制
三个机制：
1. **主动检索 + policy 注入**：先前的 GUI 记忆与候选技能按**语义相似度**取回，**保持 advisory**；而 **policy memory 是直接注入的，不参与排序**——这是一个值得注意的设计区分：策略类知识不该被相似度打折。
2. **host 持有上下文 + 主动回忆**：host 保管运行中的会话上下文，**只把某个 GUI task 需要的部分下发**；它自己的记忆（会话历史、agent memory、用户画像）**只在它判断相关时才召回**。指令模糊时，用这些记忆提出**显式、可被用户推翻的默认假设**（explicit, overridable assumptions）。
3. **host-centric 选择性委派**：当会话上下文、召回记忆或非 GUI 工具足够、且不需要观察/改变设备本地 GUI 状态时，host **自己回答子任务**；只有当子任务需要活的 app 会话、视觉 grounding、跨 app 操作、文本输入或端上验证时，才发 GUI task。**直接解决合格子任务能减少交接次数与 token 沉重的 GUI trace。**

![[2607.12625_gui_memory_case.png|700]]
*图 3：经验记忆通过"改变任务上下文"而非替换低层控制来改进 GUI 任务。上：没有检索记忆时，GUIClaw 一直在 Mastodon 的移动端设置里绕，走到 invite-link 的死路；下：Know 阶段供给一条建议性教训——带高级设置的邀请链接需要 web 管理面板——GUIClaw 于是打开 web 界面、进入账号设置、到达 invite-people 页。记忆指导了 app 选择、分解与恢复，而每个动作仍由实时屏幕观测 ground。*

#### 阶段二：Route — 任务分解与信息契约
- **任务分解**：路由策略输出**单个 GUI task** 或**有序多 app 工作流**。多 app 情况下每个子任务是一个目标级四元组 $(g_i, h_i, I_i, O_i)$：$g_i$ 是 app 范围内的目标，$h_i$ 可选地收窄 app，$I_i$ 声明所需输入，$O_i$ 声明应返回的值。**router 不预测屏幕序列。** 因为每个子任务都有对应 app，**相关记忆与技能是为该子任务重新检索的，而不是从顶层路由继承**。
- **信息传递（黑板）**：令 $G$ 为在 POMDP 上执行子任务的 GUIClaw，$E$ 为"证据→值"的映射，$B_i$ 为第 $i$ 个子任务后的黑板：

$$G(g_i, h_i, B_{i-1}[I_i]) \to \tau_i, \qquad E(\tau_i, O_i) \to B_i[O_i]$$

子任务**只能看到 $B_{i-1}$ 上已声明的输入**，也**只有声明的输出会从轨迹证据里写回**。**若必需输入或声明输出缺失，工作流 fail closed（失败关闭）**，而不是在不完整状态上跑子任务、或让后续子任务去推断/编造那个值。

![[2607.12625_blackboard-subgoal.png|650]]
*图 4：Route 阶段的黑板中介执行。短生命周期黑板 B 存放已知的类型化输入输出；每个子任务 $(g_i,h_i,I_i,O_i)$ 检查声明输入 $I_i$、从 B 读值、跑 GUIClaw 的 observe–reason–act 循环产出轨迹 $\tau_i$，并**只把声明输出 $O_i$ 写回 B**。缺输入或缺输出即 fail closed，因此后续子任务消费的是"被观测到的类型化值"而非自由文本摘要。*

#### 阶段三：Act — 混合 GUI–Fast Path 执行
**混合动作空间**：

$$A = A_{gui} \cup A_{skill} \cup A_{shortcut} \cup A_{ask}$$

| 子空间 | 内容 | 效率/可靠性权衡 |
|--------|------|------------------|
| $A_{gui}$ | tap / swipe / scroll / 文本输入 / 导航 / app 开关 / wait 等类人原语 | 最可靠、最慢 |
| $A_{skill}$ | 从可复用 GUI 行为蒸馏出的技能 | 压缩多步为一个决策 |
| $A_{shortcut}$ | Android **deeplink 与 intent**（经设备端校验有效后才用）；也可存**带历史校准交互参数的预定义动作序列**（消除视觉 grounding 开销，但**泛化能力有限**，作者自己承认） | 最快、最脆 |
| $A_{ask}$ | 需要用户输入或授权的介入动作 | -- |

**observe–reason–act 循环**：$p_t \to o_t \to a_t \to e_t \to o_{t+1}$。prompt $p_t$ 携带**子任务、该任务的黑板、policy 记忆、界面提示、可用技能**；一个 normalization 步骤把各模型的输出映射到统一动作格式。

**技能（skill）的表示与使用**——这是全文最实在的一段：
- 每条技能包含：**标识符、app 与平台范围、描述、参数、可靠性计数器（reliability counters）、有序步骤序列**。
- **稳定字段**（app 包名、坐标、component、intent payload）**预先固定**；**任务相关值用占位符表示、运行时 ground**。
- 每个子任务前，GUI subagent 用**词法 + embedding 信号**取回 app 范围内的候选（**Top-5**），再用一个**轻量 applicability prompt** 选出**一个有用前缀**或**全部拒绝**。取回的技能是 **advisory** 的——可以用一个，也可以退回普通动作。
- **每一步前校验状态**：有确定性 **state contract** 时用它，否则用**视觉 valid-state 检查**；不匹配时三条出路——跑一个**有界的恢复子目标**、**跳过一个可选障碍步**、或**把控制权交回普通 GUI 执行**。
- **deeplink / intent shortcut** 被当作**一步技能**（`open_deeplink` / `open_intent`），**只有在目标页、必需参数、app 状态都被校验后才使用**。这条明确防止了"因为 manifest 暴露了 `SEARCH`/`SEND`/`GET_CONTENT` 这类宽泛 Android 常量就去执行它"。

附录 D 的真实技能记录很能说明形态：Pinduoduo 的 `search_product` 技能，`open_app` 步 `valid_state='No need to verify'`，搜索栏 tap 步固定 `{'x':242,'y':88}` 并挂 state contract（anchor = app_package，signature = 必需选择器 + 状态，**fingerprint = sha256 截断值**）；JD 的 `jd_search` 是一条 `open_intent` 一步技能，带 `tags=['shortcut','intent','validated']`、`success_count=1`。

#### 阶段四：Reflect — 轨迹蒸馏与技能进化
这是"自进化"的所在，五个子机制：

1. **Post-run summarization**：把轨迹压成一条短笔记——**执行停在哪、还剩什么**——于是**部分完成或被阻塞的任务变成 host 可以恢复的 checkpoint**，不必重做已完成的工作。**写入门控**：没有有用信号的 run（空、被取消、有进展前就超时、**或完全由一个已复用技能完成的**）**不写入长期存储**。
2. **Skill extraction**：为选中的轨迹**抽取可复用过程，而不是存原始动作用于回放**。先把 GUI 事件重写为结构化证据（任务、平台、观测到的 app、动作序列、动作参数、截图、目标控件提示、推断出的 state contract），再由一个 **vision LLM 在受限 prompt 下只允许输出声明式动作序列**。候选技能要经**归一化 + 检查**：支持的动作、声明的参数、可执行的固定字段、可复用的 app 范围、valid-state 覆盖度。**被接受的步骤继承从轨迹推断出的 state contract，所以后续执行校验屏幕状态，而不是回放一个无根据的脚本。** 离线抽取用同一个 agent，额外做：过滤过短/异常 trace、**保留有界的成功前缀**、**聚类结构相同的技能**、**记录 success count 作为检索优先级**。
3. **Skill evolution（关键：修复优先于新建）**：作者**把"修复"与"新抽取"分开**。当一条轨迹显示**被复用的技能失败**时，反思记录**失败步、屏幕证据、错误、原技能、以往反馈**，然后让 evolution prompt **就地更新这条技能**：可以**收窄描述**、**加带 guard 的可选障碍处理步**、**刷新过期的目标与 state contract**；但**不允许**把技能替换成不相关的工作流、也**不允许**加破坏性终止动作。**修复优先；只有在不存在"失败的被复用技能"时，系统才去挖新技能。**
4. **Shortcut validation**：候选快捷方式从 **app manifest** 挖出，但只当作**发现证据，不是可信动作**。一次 validation run 启动候选变体，记录**前台 app、ADB 输出、UI 树、截图**，让 verifier 返回 **usability / page status / payload preservation / parameters / 自然语言能力描述**。**只有 page-validated 的记录才被升格成一步技能**；仅仅"能启动（launchable）"的记录留作候选，除非 validation 配置显式允许。附录 C 的 verifier prompt 里有一条很讲究的规则：**只在搜索历史或建议里出现的 query 不算 payload_preserved**。
5. **Experience memory（受 ReasoningBank 启发）**：把每条 trace 格式化成简洁的"动作 + UI"摘要，用**分开的 success / failure prompt** 归纳出**最多 3 条**可操作记忆项（Title / Description / Content 三段式 Markdown）。归纳器**跳过过短或异常 trace、在每条 trace 级别解析 outcome 与 app、限制每任务保留条数、丢弃同一 app 内的近重复**。prompt 明确要求"**不要嵌入具体产品名、query 或字面字符串**"、"**优先具体可操作的流程而非抽象原则**"、"**有 UI 片段时把教训锚定在真实可见/可点控件上，而不是复述 agent 自己的推理**"。这些教训**与可执行技能是不同的东西**，并在**两个层次**上喂给后续任务：**routing 用它们选 app 与分解模式；GUI agent 用它们作为布局、快捷方式可靠性、恢复方式的提示**。

> 一句总结记忆 vs 技能的分工：**记忆改变"任务上下文与路由决策"（改变要做什么），技能压缩"屏幕上的动作序列"（改变怎么做）**；记忆是自然语言且不可执行，技能是参数化、状态校验且可执行。

## 关键创新
1. **两层 host–executor 协作 + 可恢复的 GUI task 接口**：标准化输出（**fully completed / partially completed / blocked**）+ 进度更新 + 恢复线索。**未完成或停滞的运行本身成为可复用 checkpoint**——host 要么恢复未完执行，要么重排后续工作流，而不是再发一条模糊命令。配套**自适应 host 参与规则**：host 直接用工具处理合格的信息收集子任务，不把所有子任务都转给 GUI executor。
2. **记忆锚定的路由 + 类型化信息传递**：内建路由把请求分类为单 app 任务或跨 app 工作流；跨 app 时**每个子任务显式定义输入与输出**，**短生命周期黑板**传结构化值，**持久路由记忆**提供固定候选 app 与辅助参考上下文。**fail closed 语义**是这里最重要的工程决定。
3. **知识与技能增强的 GUI 执行**：把轨迹蒸馏成**参数化、状态校验**的技能，让 executor **把一个可复用动作前缀作为单个决策 commit**。**同一个技能抽象同时覆盖**：高频 click-then-type 模式、Android deeplink 与 intent 快捷方式——且只有当**启动行为与目标页状态满足技能契约**时才采用。
4. **轨迹派生的记忆与技能进化**：post-run 反思做摘要、把成功与失败教训蒸馏为可检索经验记忆、并**随证据累积精修技能集**。这些知识**回流到任务分解前的 memory-grounded router 与执行中的 executor**，闭合"过去运行 → 未来决策"的环。
5. **记忆与技能跨基座模型可迁移的实证**（Kimi→Qwen 方向）：这是把"经验资产"与"模型资产"解耦的直接证据。

## 实验结果

### 实验设置
- **主基准 MobileWorld**（Kong et al., 2025）：长程移动任务、多数跨多 app。全集 201 任务 / 20 app，本文用 **117 任务的 GUI-Only 子集**，由基准**原生确定性判定器**打分，**50 步上限**。主指标为**单次成功率 SR（pass@1）**（跟随公开榜单）；**pass@3 只作为重复尝试上界，单独放在 Table 5**。
- **补充基准 AndroidDaily**（StepFun, 2025）：按类型、复杂度、歧义度分组的端到端基准，很多任务要求**返回显式答案**而非仅操作 UI。**无原生判定器**：GUI-only 任务用 `qwen3.5-flash` 做 LLM judge，返回答案的任务由**两位人类专家**评（正确 1.0、部分 0.5）。报告 **resolved**（194 个可用任务）与 **all**（把 41 个不可用条目记 0，共 235 任务）两种设置。**AndroidDaily 评测在 iOS 设备上做。**
- **默认配置**：**Qwen3.5-397B-A17B host + Qwen3.5-35B-A3B GUI executor**。Kimi-K2.6 配置中 Kimi-K2.6 同时作 host 与 executor。**Kimi→Qwen 迁移配置**保留默认 Qwen host–executor，但换用**从 Kimi-K2.6 配置产生的轨迹里蒸馏出的联合经验记忆与技能集**。
- **效率指标**：SR + GUI 步数、GUI task 调用次数、执行的 GUI-trace token（`Total`）、host token（`Host Total`，即 KnowAct-GUIClaw 额外加上去的 token 成本）。

### 主要结果（MobileWorld GUI-Only，pass@1）

| 组别 | 模型 / 配置 | SR (%) |
|------|-------------|--------|
| 通用模型 | Seed-2.0-Pro | 63.2 |
| 通用模型 | GPT-5.5 | 62.4 |
| 通用模型 | Gemini-3.1-Pro-Preview | 58.1 |
| 通用模型 | Claude-Opus-4.7 | 56.4 |
| 通用模型 | Kimi-K2.6 | 55.6 |
| 通用模型 | Qwen3.5-397B-A17B | 42.7 |
| 通用模型 | Qwen3.5-35B-A3B | 24.8 |
| Agentic 系统 | Gemini-3-Pro + UI-Ins-7B | 55.6 |
| Agentic 系统 | GPT-5 + UI-Ins-7B | 54.0 |
| 专用 GUI 模型 | GUI-Owl-1.5-32B | 43.9 |
| 专用 GUI 模型 | ForgeOwl-8B | 41.0 |
| 专用 GUI 模型 | MAI-UI-235B-A22B | 39.7 |
| 专用 GUI 模型 | Doubao-1.5-UI-TARS | 26.3 |
| **本文（Qwen3.5）** | 35B + host & memory | **34.5** |
| **本文（Qwen3.5）** | 35B + host, memory & skills | **37.9** |
| **本文（Qwen3.5）** | 35B + host, **Kimi 蒸馏的** memory & skills | **41.0** |
| **本文（Qwen3.5）** | 397B host 直接参与 | **46.2** |
| **本文（Kimi-K2.6）** | + host & memory | **61.5** |
| **本文（Kimi-K2.6）** | + host, memory & skills | **64.1** |

要点：35B executor 单独 24.8；套进框架 + 经验记忆 →**34.5**；再开技能 →**37.9**；换用 Kimi 蒸馏的记忆与技能 →**41.0**（比基座 **+16.2**，比标准 35B 配置 **+3.1**）。Kimi-K2.6 基座：61.5（host+memory）→ **64.1**（开技能），全表最高。397B host 直接行动 46.2，**用纯开源 Qwen3.5 就超过公开的 Qwen3.5-397B plain-GUI 分（42.7）以及榜上所有专用端到端 GUI 模型**。

### 消融与效率（Table 2，均为作者自跑）

| 配置 | 设置 | SR (%) | GUI 步数 | GUI task 数 | Total (GUI-trace token) | Host Total |
|------|------|--------|----------|-------------|--------------------------|------------|
| A | 35B executor only | 24.8 | 26.7 | 1.0 | 281,266 | -- |
| B | + host & mem | 34.5 | 26.8 | 2.3 | 279,211 | 65,224 |
| C | + skills | 37.9 | 25.1 | 2.5 | 278,289 | 63,792 |
| D | 397B executor only | **40.7** | 26.1 | 1.0 | 254,459 | -- |
| E | + host & mem | 43.3 | 26.8 | 1.4 | 273,352 | 10,096 |
| F | + skills（host 直接解决合格子任务） | **46.2** | 23.7 | 1.7 | 260,516 | 10,982 |

- **host + 记忆以适中代价提升准确率**：A→B 24.8→34.5；D→E 40.7→43.3。35B 的总 token 基本不变（281k vs 279k），397B 上升约 **7%**（254k→273k，因为 host 把任务切成更多 GUI 子轨迹）。因为总 token 由视觉观测主导，**准确率提升来自更好的任务组织，而不是给 GUI executor 更大预算**。host 开销差异巨大：协调弱 35B executor 时 **65,224** token/任务（约占 total 的 **23%**，2.3 次 GUI task 调用），而 397B host 只要 **10,096**（1.4 次调用，不到 **4%**）。
- **技能减少步数与 token**（B→C、E→F）：397B 上步数 26.8→23.7、总 token 降约 5%，**而 SR 是上升的**。节省来自更短的轨迹与更少的截图密集观测。
- **"能干的 host 不该把一切都路由给 GUI"（F）**：397B host 直接解决合格的信息查询子任务，得到最佳 SR（46.2），且**两项成本都比委派式配置 C 更低**——GUI task 调用 1.7 vs 2.5，总 token 260,516 vs 278,289，host token 10,982 vs 63,792。
- **重要的对照细节**：**Row D 是作者自跑的 plain-GUI 397B，得 40.7，与其公开榜单 42.7 不同**——作者明确标注了这一差异。

### 技能复用效果（Table 3，只统计真正调用了技能的任务）

| 指标（调用技能的任务） | 35B: +skills | 35B: no skills | Δ | 397B: +skills | 397B: no skills | Δ |
|---|---|---|---|---|---|---|
| GUI 步数 / 任务 | 25.7 | 29.0 | **−3.3** | 22.3 | 25.6 | **−3.3** |
| 总 token / 任务 | 284,279 | 303,014 | **−6.2%** | 242,930 | 258,084 | **−5.9%** |
| 单次 SR (%) | 40.6 | 35.7 | **+4.9** | 50.2 | 48.3 | **+1.9** |
| pass@3 (%) | 54.2 | 53.0 | +1.2 | 63.2 | 63.2 | **±0.0** |

样本量：35B 上 **83 个**任务调用了技能，397B 上 **87 个**（共 117）。复用**每任务省约 3 个 GUI 步、6% 左右 token**，SR 提升 **+4.9 / +1.9** 点。**注意 397B 的 pass@3 增益为 0.0**——这说明大基座上技能主要买到的是**效率**，不是**能力**。

### 重复尝试上界（Table 5）

| 指标 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| 单次 SR (%) | 24.8 | 34.5 | 37.9 | 40.7 | 43.3 | 46.2 |
| pass@3（3 次中任一）(%) | 34.2 | 47.9 | 51.3 | 51.3 | 59.0 | 59.8 |
| pass@3（3 次全对）(%) | 15.4 | 18.8 | 26.5 | 30.8 | 29.1 | **32.5** |

"3 次全对"最高只有 **32.5%**，与 pass@1 的 46.2、any-of-3 的 59.8 之间落差很大——**方差相当可观**（作者自称"稳步提升且没有大的随机波动"，这个表本身并不完全支持这句话）。

### AndroidDaily（端到端，在 iOS 设备上评测）

| 模型 / 设置 | Filter | Query | Analyze | Atomic | Comp. | Cond. | Low | Mid | High | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| UI-TARS-1.5 | 57.64 | 65.97 | 36.71 | 61.41 | 13.64 | 60.38 | 57.05 | 54.90 | 57.89 | 56.64 |
| Step-GUI-4B | 44.77 | 64.29 | 33.72 | 54.03 | 19.61 | 42.86 | 51.21 | 38.32 | 59.52 | 49.06 |
| Step-GUI-8B | 52.50 | 63.82 | 32.95 | 59.09 | 14.00 | 42.86 | 54.08 | 44.55 | 61.54 | 52.50 |
| **Ours (Resolved)** | 80.56 | 76.88 | **77.08** | 81.25 | **62.50** | 75.00 | 78.89 | 77.50 | 78.95 | **78.61** |
| **Ours (All)** | 68.40 | 66.13 | 51.39 | 70.98 | 41.67 | 53.23 | 64.94 | 65.96 | 62.50 | **64.89** |

最大优势落在 **Analyze（77.08 vs baseline 32.95–36.71）** 与 **复杂（Comp.）任务（62.50 vs 13.64–19.61）** ——正是显式子任务分解、黑板信息传递、检索记忆减少重复轨迹求解的地方。作者也诚实指出：**resolved 与 all 的差距反映的是 app 可用性与环境不匹配，这些因素（而非仅策略质量）解释了端到端失败的相当大一部分。**

### 跨平台检查
- **HarmonyOS**：跑 MobileWorld 派生的、不依赖或弱依赖 Android 特定镜像 app 状态的任务（弱依赖的手动初始化），用 `qwen3.5-flash` 判定 → **48/63 = 76.2%**。
- **Windows**：手工设计的桌面集（浏览器、文件、Office、终端、系统控制） → **21/30 = 70.0%**。
- **HarmonyOS 失败模式**：① 周末闹钟任务的分钟字段是**惯性滚轮 picker**，GUIClaw 在附近范围反复 swipe 但**定不到 25 分**，耗尽步数；② 临时纹身下单案例中，agent 停在订单确认页——**TaoBao 在选完支付方式后出现 "Pay Now" 按钮，模型误判当前屏已是支付页，实际支付页要按下该按钮后才出现**（状态语义错配）；③ 多个快捷设置任务反复打开**左侧通知面板**，而 HarmonyOS 相关控件需要**从右侧下滑**。
- **Windows 失败模式**：① WeChat 案例正确发出文本，但**从内置表情面板里选错了脸**——暴露"把自然语言情感标签映射到视觉相似、无标签图标"的局限；② 通知案例需要持续观察 + 对短命 toast 立即点击，暴露**弱时间 grounding**；③ 其余失败集中在**连续几何控制、深层应用特有控件、当前视口外的目标**（自由画布操作、窗口排布、页面底部动作）。结论：桌面可靠性不只取决于指针精度与时序，还取决于**语言与图形符号之间的语义 grounding**。

### 案例研究

![[2607.12625_case_multi-task_tool_and_gui.png|700]]
*图 7：会议地点任务中的 host 中介恢复。Email GUI task 只返回了酒店名 "Harvard Square Hotel"，host 于是**先用 web search 解析出完整街道地址**，再委派 Messages 与 Maps 两个 GUI task；Maps 报告 13 分钟步行。这条轨迹把"部分 GUI 证据 + 外部工具"结合起来，同时保持类型化子任务边界。*

![[2607.12625_case_multi-task_cart_sms.png|700]]
*图 8：购物车到短信的跨 app 执行。TaoDian GUI task 抽出商品名、订单号、收件人电话作为**显式输出**并通过黑板传给下游消息任务；一个**已校验的消息快捷方式**直接打开短信编辑视图、收件人与正文都已填好，GUIClaw 只需核对并发送——同时体现黑板信息传递与导航压缩。*

其余定性证据：Figure 5 的跨 app 比价中，**一个已校验的 JD 搜索快捷方式直接落到商品结果页，而对应的 Taobao 分支需要 5 个普通 GUI 步**；Figure 6(a) 的 Email-to-alarm 里 host 把观测到的派对时间**减一小时**后才让 GUI subagent 设闹钟；Figure 6(b) 展示失败驱动重规划：按姓名发消息因联系人不存在而失败后，host **记录失败的查找、从一份简历里恢复电话号码**，再委派新的 Messages GUI task。

## 深度分析

### 研究价值评估
#### 工程与方法贡献
- **贡献1：把"记忆 / 技能双存储 + 反思闭环"完整落到可部署的跨平台个人助手栈上。** 这不是又一个 benchmark 上的 memory 模块，而是 host 运行时 + GUI 引擎 + 两套存储 + prompt 契约的全栈，附录 C 把执行 prompt、技能抽取 prompt、技能进化 prompt、快捷方式校验 prompt、记忆归纳 prompt **原文照登**，可复现性诚意足。
- **贡献2：技能表示上的"状态契约"设计是真正的技术点。** 技能不是脚本回放：每步带 `valid_state`（自然语言，视觉校验）+ 可选的结构化 `state_contract`（anchor / signature / **fingerprint = sha256**），不匹配时三条降级路径（有界恢复子目标 / 跳过可选障碍步 / 交回普通 GUI）。这比 Voyager 式"可执行代码技能"更适配**动态、部分可观测**的 GUI。
- **贡献3：fail-closed 的类型化黑板。** 明确规定"缺输入或缺输出就失败关闭，而不是让后续子任务推断或编造那个值"，这是对 agent 系统最常见失效（自由文本摘要丢值 + 下游幻觉补全）的一次结构性封堵，价值超出 GUI 领域。
- **贡献4：修复优先于新建（repair takes precedence over new extraction）。** 这条策略把"技能库膨胀"的压力转成"技能质量收敛"的压力，且 evolution prompt 有硬约束（不得替换为不相关工作流、不得加破坏性终止动作）。
- **贡献5：经验资产与模型资产解耦的实证。** Kimi 蒸馏的记忆+技能给 Qwen-35B 带来 41.0（vs 自蒸馏 37.9），且作者**主动限定结论**："在测试的 Kimi→Qwen 方向上建立了可迁移性，**不假设普适的模型无关迁移**"。这句克制很难得。

#### 实际应用价值
- 明确的 fast-path 哲学（**只在真正需要视觉交互时才调 GUI subagent**）直接对应生产成本：F 配置在最高 SR 下同时拿到最低 GUI-trace 成本。
- 混合动作空间（技能 / deeplink / intent / 预定义序列 / 求助用户）与统一动作表（附录 B，移动与桌面共享 pointer/text/navigation/task-control 核心）让"一个 host 驱动两类平台"成为可能。
- 四平台（Android / iOS / HarmonyOS / Windows）都有实测数字，而且**失败模式分析写得比成功数字更有用**——惯性滚轮、"Pay Now 不等于支付页"、HarmonyOS 右滑控制中心、短命 toast、无标签 emoji 图标，都是可以直接写进工程 backlog 的条目。

### 方法优势详解
- **优势1：记忆的作用点选得准。** 记忆不是塞进 GUI 循环里逐步干扰低层控制，而是**在低层控制开始之前改变任务上下文**（app 选择、分解、恢复策略），实时屏幕观测仍然 ground 每个动作（图 3 的 Mastodon 案例是漂亮的例证）。这个"记忆管上游、观测管下游"的分工，比"把记忆当成额外 few-shot 塞进每步 prompt"要干净得多。
- **优势2：policy memory 直接注入、不参与相似度排序。** 一个小但正确的区分——策略/约束类知识不该被 embedding 相似度打折。
- **优势3：写入门控虽简单但有的放矢。** 特别是"**完全由一个已复用技能完成的 run 不写入长期存储**"这条，直接掐断了"用自己的成功再蒸馏一遍自己"的自消费回路（虽然只是启发式）。
- **优势4：shortcut 的"发现 ≠ 可信"立场。** manifest 挖出来的只是候选，必须经过设备端 launch + 前台 app + ADB 输出 + UI 树 + 截图的 verifier 校验，且**只在搜索历史/建议里出现的 query 不算 payload 保留**。这一条防住了 GUI agent 里最容易出安全事故的类别（宽泛 intent 被当成能力使用）。

### 局限性分析（关键批判）

> [!warning] 最大问题：自进化的评估缺少 held-out 划分，存在明显的评测污染风险
> 论文**从未说明**记忆与技能是从**哪些任务**的轨迹上蒸馏出来的。所有 MobileWorld 配置都用**同一个 117 任务 GUI-Only 子集**，而 Reflect 阶段的全部机制（技能抽取、离线抽取、技能修复、经验记忆归纳）都从"运行轨迹"学习。如果这些轨迹来自同一批 117 个任务（文本读来最自然的解释就是如此，而且"离线抽取 + 按 success count 排检索优先级"几乎必然意味着见过这些任务），那么 B/C/E/F 各行的增益里**混入了"在测试任务上练过"的成分**，这不是"跨任务泛化的自进化"，而更接近**每任务级的经验缓存**。论文既没有 train/test 任务划分，也没有"新任务 vs 见过的任务"分组结果，也没有随轮次的学习曲线。这一点单独就足以把可信度打掉一大截。

- **局限1（承上）：Kimi→Qwen 迁移测的是"跨模型"，不是"跨任务"。** 41.0 这个数字令人印象深刻，但它验证的是"经验资产不绑定生成它的模型家族"；**任务分布仍是同一个基准**。真正需要的对照是：在 MobileWorld 上蒸馏、在 AndroidDaily（或 WindowsWorld）上评测的**零迁移**结果。作者做了跨平台可用性检查，但那些是可用性通过率，不是"记忆/技能带来多少增益"的受控对比。
- **局限2：SOTA 声明的边际很薄，且基线不同源。** 64.1 vs Seed-2.0-Pro 63.2 = **0.9 个点 ≈ 117 任务里 1 个任务**。更要紧的是外部行来自**公开榜单**，不是作者自跑；而作者自己的 Row D（397B plain-GUI 40.7）与其公开分（42.7）**差了 2 个点**，这直接量化了 harness 差异的量级——也就是说所有与榜单的比较都带着 ±2 点左右的不确定性，**0.9 点的 SOTA 在这个噪声水平下不成立**。Table 5 的"3 次全对最高 32.5%"进一步说明单次运行方差很大。
- **局限3："自进化"的两个核心机制都没有独立消融。** 全文的 ablation 粒度只有 `+host&mem` 与 `+skills` 两档。于是无法回答：**技能修复（evolution）单独贡献多少？** 修复 vs 只做新抽取的对比在哪？记忆写入门控（跳过空/取消/超时/纯技能完成的 run）如果关掉会怎样？shortcut 的 page-validated vs launchable 两档策略差多少？"修复优先于新建"这个论文着重强调的设计决策，**没有一个数字支持它**。
- **局限4：大基座上技能的准确率收益接近噪声。** 397B 在调用技能的任务上只 +1.9 SR，**pass@3 增益 0.0**。诚实解读是：**技能主要买效率（−3.3 步、−6% token），能力增益随基座变强而消失**。这与 SEA 那篇"门只能选择基座已能产生的行为"的结论遥相呼应——技能库压缩的是已有能力的执行路径，不创造新能力。
- **局限5：技能库只增与修，没有退休（retirement）机制。** 论文有 `success_count`、`reliability counters`、聚类去重、修复优先，但**没有任何"删除/停用一条长期失败技能"的规则**，也没报告技能库规模、增长曲线、检索命中率、误用率。在真实设备上 app 版本更新会让固定坐标（如 `{'x':242,'y':88}`）和 state contract 的 sha256 fingerprint **成批失效**，此时"修复优先"会变成"不停修复"。
- **局限6：护栏是 prompt 级的软约束。** "不得加 pay/delete/send/submit/publish/不可逆确认动作"这条关键安全规则，是写在技能抽取与技能进化 prompt 里、由 LLM 自觉遵守的，**没有独立的确定性检查器**。对一个会在真机上下单、发短信、发邮件的系统，这个防线偏薄。（正向的例外是 shortcut validation，那一环确实有设备端确定性证据。）
- **局限7：AndroidDaily 的评测协议对自己有利。** ① 无原生判定器，GUI-only 任务用 `qwen3.5-flash` 判——而系统本身就用 Qwen 系模型，**同族模型自评**；② `resolved` 设置**排除 41 个不可用条目**，把 total 从 64.89 抬到 78.61，与基线对比时突出的是 resolved 行（基线是否也按 resolved 口径重算，文中没说清）；③ 一个叫 **AndroidDaily 的基准在 iOS 设备上评测**，与三个 Android 基线（UI-TARS-1.5、Step-GUI-4B/8B）横比，环境差异未受控。
- **局限8：host 开销在弱 executor 下很重。** 65,224 token/任务、约占总量 23%——"两层架构"的协调成本并不便宜，只有配上强 host 才摊薄到 4%。这意味着该架构的收益对"host 能力"高度敏感（也与 F 是最佳配置一致）。
- **局限9：跨平台数字规模小且非标准。** HarmonyOS 63 任务是"MobileWorld 派生 + 部分手动初始化 + LLM 判定"，Windows 30 任务是"手工设计"，都不是公开可比基准，只能当**可用性 smoke test** 读，不能当性能证据。

### 批判性思考
1. **这篇的"自进化"更像"经验缓存 + 过程编译"，而不是"策略进化"。** 权重不动、决策规则不动，变的是两个外部存储的内容。这本身完全合理（也是当前最实用的路线），但论文标题与摘要里的 "self-evolving / recursive self-improvement" 措辞明显超前于证据：**没有多轮迭代曲线，没有"第 N 轮比第 N-1 轮更好"的度量，没有收敛或退化分析**。递归自我改进（recursive self-improvement）在 Introduction 里被点名，但实验里完全没有对应的实验设计。
2. **记忆写入治理是全文最薄的一环。** 门控规则只是"过滤空/取消/早期超时/纯技能完成"这类**格式性**判据，加上"每 app 内丢近重复"。它不问一条教训**是否真的被证据支持**、是否只是同一条陈旧笔记的回声、是否只在某个 app 版本下成立。对照 GovMem 的"依赖感知支持度 + 反证检索 + promote/reject/needs-review 三分"，本文基本是无治理写入。而 GUI 场景恰恰是**假提升（false promotion）的高危区**：一条"某按钮在右上角"的教训，在 app 改版后会变成主动的负面知识。
3. **失败教训与成功教训被同等对待，但风险不对称。** success/failure 两个 prompt 各自最多产 3 条记忆项、都进同一个池、都按语义相似度检索。失败教训是"别走这条路"，一旦泛化过度就会**永久封死一条其实可行的路径**（图 3 那种"要用 web 面板"的教训如果 app 后来支持了移动端设置，就会持续误导）。论文没有任何"教训时效性 / 失效检测 / 反证"机制。
4. **"advisory 永不覆盖当前指令"是个好原则，但缺乏度量。** 论文反复强调记忆与技能是建议性的，可是**没有报告"技能被检索出来但被 applicability prompt 拒绝"的比例**，也没报告"技能被采用后在中途因状态不匹配降级回普通 GUI"的比例。这两个数字才是"advisory 机制是否真的在保护系统"的证据。Table 3 只告诉我们 117 里有 83/87 个任务调用了至少一个技能——这个比例高得有点可疑（技能覆盖率 71–74%，在一个据称长程多样的基准上），进一步加重了"技能是在测试任务上蒸馏出来的"这一怀疑。
5. **值得肯定的学术诚实。** 作者主动标注了三处不利细节：Row D 自跑 40.7 与公开 42.7 不一致；预定义动作序列"泛化能力有限"；迁移结论只限 Kimi→Qwen 方向、不假设普适。resolved/all 双口径也是自曝其短。这些让人愿意相信剩下的数字。

### 适用性与场景分析
- **适用**：需要跨 app、跨平台执行且**任务会重复出现**的个人助手/RPA 产品；已经有 OpenClaw 风格 host 运行时、想补 GUI 能力的团队；对"每次都重走导航"的 token 成本敏感的部署。
- **不太适用**：任务几乎不重复的长尾场景（技能与记忆无处复用，只剩 host 编排的收益）；需要严格安全审计的高风险操作（护栏是 prompt 级软约束）；缺少强 host 模型预算的部署（协调开销占到 23%）。

## 与已有工作的关系

### [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE：记忆–技能协同进化治理]]
| 维度 | KnowAct-GUIClaw | MSCE |
|---|---|---|
| 关注 | 记忆 + 技能双存储在**真实 GUI/设备栈**上的工程落地 | 记忆→技能"结晶"的**治理机制**（证据锚定、正收益） |
| 提升准入 | 启发式门控（跳过空/取消/超时/纯技能完成的 run）+ 修复优先 | 显式治理：有证据支撑、有正收益才结晶 |
| 环境 | Android/iOS/HarmonyOS/Windows 真机 | 工具调用/文件编辑/工作流（非 GUI 为主） |
- **关系**：`related / 强互补`。两篇的问题意识几乎一致（"记忆是被动上下文，不是可执行的操作性知识"），但分工正好互补：**MSCE 有治理、缺设备落地；KnowAct-GUIClaw 有设备落地、缺治理**。把 MSCE 的收益锚定判据接到本文的 Reflect 写入口，是最自然的组合。

### [[GovMem_When_Not_to_Write_Memory|GovMem：什么时候不该写记忆]]
- **关系**：`补足本文最大空白`。GovMem 把"该不该从 trace 写记忆"重构为**证据治理问题**（重复 ≠ 证据；一致观察可能只是同一份陈旧笔记的回声），输出 promote / reject / needs-review 三分决策，并给出**零条可安全自动提升**的负面结果。本文的记忆归纳是"每条 trace 最多 3 条、丢近重复"的无治理写入——正是 GovMem 警告的高危模式。GUI 记忆还多一层危险：UI 布局教训会随 app 改版失效，**假提升的半衰期比文本任务更短**。

### [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo：把 agent trace 蒸馏编译成可复用程序性技能]]
| 维度 | KnowAct-GUIClaw | SkillDisCo |
|---|---|---|
| 技能形式化 | 有序 action 步骤 + 每步 `valid_state` + 结构化 `state_contract`（含 sha256 fingerprint） | **可参数化控制流子图（PFSM subgraph）**，跨轨迹蒸馏共享结构后编译成 Python |
| 抽取范围 | 单轨迹一条内聚技能（离线额外做聚类去重） | **跨轨迹**蒸馏高覆盖共享结构 |
| 执行保障 | 运行时状态校验 + 三种降级路径 | 编译期可执行、可验证 |
| 环境 | 部分可观测的真实 GUI | ALFWorld / WebArena |
- **关系**：`平行方案，方法论可互补`。SkillDisCo 的**跨轨迹结构蒸馏**正好能补本文"一条轨迹抽一条技能 + 事后聚类"的粗糙做法；反过来，本文的 **state contract + 运行时校验 + 有界恢复**是 SkillDisCo 那类"编译成代码"路线在**动态 UI 下必须补上的东西**。

### [[Organize_then_Retrieve_Hierarchical_Memory_Navigation_for_Efficient_Agents|Organize then Retrieve（HORMA）]]
- **关系**：`可叠加`。本文的检索是**平坦的语义相似度 Top-5 + app 范围过滤 + 轻量 applicability prompt**；随着记忆与技能库增长到成千上万条，这套必然退化。HORMA 的"把记忆组织成文件系统 + 训练一个会导航的检索员、并把构建与检索解耦"正是本文缺的那一层。本文的 `success_count` 排序只是一个非常初级的优先级信号。

### [[Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries/Dynamic_Agent_Skills_Lifecycle_Survey_Evolving_Skill_Libraries|Dynamic Agent Skills 生命周期综述]]
- **关系**：`本文正是该综述描述的一个 2026 实例`（"移动 GUI 技能"分支）。综述点出的失败模式清单——**检索退化、技能注入、验证漂移、技能膨胀（skill inflation）、"关闭维护即崩溃"**——本文一条都没测。综述主张"把技能库本身当作学习对象（会增长、收缩、自修复、改变存储结构）"，本文只实现了**增长 + 自修复**，**没有收缩**。

### [[../自进化智能体/Self-Evolving_Agents_with_Anytime-Valid_Certificates|SEA：Anytime-Valid 证书]]
- **关系**：`对照 / 方法论互补`。SEA 的两条洞见直接照进本文：① **"门只能选择基座已能产生的行为"**——对应本文 397B 上技能带来 pass@3 +0.0 的现象，技能压缩执行路径而不创造能力；② **自进化让经典保证前提失效（内生闭环）**——本文的"从自己的轨迹里蒸馏、再用来提升自己在同一批任务上的分数"正是典型的内生闭环，而**完全没有统计门控或去混淆对照**。SEA 里那个"刻意的 no-op 组合对照"，恰恰是本文最该补的实验设计。

### 其他相关
- **ReasoningBank**（Ouyang et al., 2026）：本文经验记忆的直接思想来源（成功/失败 rationale 蒸馏成可检索记忆），本文把它**落到 GUI 域并加上 app 级 scope 与近重复过滤**。
- **Voyager**：可执行技能库的源头；本文的差别在于**GUI 是部分可观测的**，所以技能不能是纯代码回放，必须带 valid_state / state_contract。
- **MAS-Bench**（Zhao et al., 2026）：shortcut 增强的混合移动 GUI agent 基准，是本文混合动作空间的直接依据（"有 shortcut 时混合动作空间提升效率"）。
- **技能退休相关**：`The_Blind_Curator_Biased_Judge_Disables_Skill_Retirement` 与本文形成尖锐对照——本文根本没有 retirement 通道，也就无从谈"有偏判官会关掉退休"。

## 对我的研究的启发

### 直接可借用的机制（按可移植性排序）
1. **状态契约（state contract）+ 每步 valid_state + 三档降级，是"技能"这个抽象最缺的一块。**
   我一直在看的"从 trace 提炼 policy/skill"路线，输出物大多是**自然语言 SOP** 或 **Python 代码**，两端都有问题：SOP 无法验证是否适用，代码在动态环境里一断就全断。本文给出第三条路：**技能 = 动作序列 + 每步的可校验前置状态 + 不匹配时的有界恢复**。这个结构可以原样搬到非 GUI 场景——把 `valid_state` 换成"工具返回的 schema 校验 / 文件系统断言 / API 状态码断言"，`state_contract` 换成"确定性可检查的结构化断言 + 内容 fingerprint"。核心洞见是：**可复用过程必须自带"我现在还适用吗"的自检**，否则技能库只会随环境漂移变成负资产。
2. **"修复优先于新建"是技能库治理的一条便宜且强的规则。**
   当一条轨迹显示**被复用的技能失败**时，优先就地修复那条技能（收窄描述 / 加带 guard 的可选步 / 刷新过期目标），只有在没有"失败的被复用技能"时才挖新技能。这把库的增长压力转成质量收敛压力，而且实现成本极低（只需要在轨迹里记录"哪条技能被复用了、在哪步失败"的归因链）。**我应该把这条加进自己的技能进化设计，并且——这是本文没做的——给它配一个消融实验。**
3. **写入门控里那条"完全由已复用技能完成的 run 不写入长期存储"值得单列。**
   这是一条**极简的自消费（self-consumption）断路器**：不让系统把"我用旧知识成功了"再蒸馏成新知识。我之前在想"如何防止 policy 库里的自我强化回声"，本文给了一个几乎零成本的实现。可以进一步推广为：**记忆/技能的写入必须由"新证据"驱动，而复用成功不算新证据。**
4. **fail-closed 的类型化黑板，应该成为我所有多步 pipeline 的默认协议。**
   $(g_i, h_i, I_i, O_i)$ 四元组 + "只有声明的输出会从证据里被写回" + "缺输入或缺输出直接失败关闭，不许下游推断"。这一条封堵的是 agent 系统最常见、最难查的失效：**自由文本摘要丢值 → 下游幻觉补全 → 错误无声传播**。它与"记忆/技能"无关，但对我做的任何 trace 提炼流水线（trace → 结构化证据 → policy）都直接适用：**证据抽取环节必须声明它要产出哪些字段，抽不到就报错，不要让 LLM 圆过去。**
5. **policy memory 直接注入、不参与相似度排序。** 一个小设计但概念上重要：**约束类知识（policy）与经验类知识（lesson）应该走不同通道**。前者是硬性上下文，后者是可排序的建议。我自己的记忆设计里这两类目前混在一个池子里按相似度取，是错的。
6. **"发现 ≠ 可信"的两级升格：candidate → validated。** shortcut 从 manifest 挖出只是 candidate，必须经过设备端 launch + 前台 app + ADB 输出 + UI 树 + 截图的 verifier 校验，且只有 **page_validated** 才升格为一步技能，仅 **launchable** 的留在候选池。这个**两级（甚至三级）升格 + 明确的降级判据**（"只在搜索历史里出现的 query 不算 payload 保留"）是我做 policy 提炼时应该抄的：**从 trace 里"发现"的候选策略，和经过独立验证的策略，必须存在不同层级、不同信任度的通道里。**

### 对"记忆 vs 技能"这条主线的概念收获
本文给出了目前我见过最清爽的分工陈述，值得记下来：
- **记忆（文本经验）改变"任务上下文与路由决策"** ——它在低层控制**开始之前**起作用，影响 app 选择、任务分解、恢复策略；不可执行；跨 app、跨平台迁移成本低。
- **技能（可执行过程）压缩"屏幕上的动作序列"** ——它在执行**当中**起作用，把多步压成一个 commit；可执行、带状态契约；强绑定 app 版本与设备。
- 两者**必须分开存**，因为它们的**失效模式和生命周期完全不同**：记忆随"领域事实"变化而过期（慢、软），技能随"UI/API 版本"变化而失效（快、硬）。

这条区分对我自己的课题（trace → policy/skill 提炼）意义很大：**我应该在提炼阶段就做类型判定**——这条经验是"决策层知识"（写进记忆，影响规划）还是"执行层过程"（编译成技能，附带自检契约）？把两者混在一个 store 里，就必然出现"用一条快过期的执行细节去影响长期规划"这种错配。

### 该做但本文没做的实验（可以直接成为我的实验设计清单）
1. **任务级 held-out 划分**：在任务集 A 上蒸馏记忆/技能，在**不相交**的任务集 B 上评测。这是把"经验缓存"与"泛化的自进化"区分开的唯一办法，也是本文最大的空白。
2. **多轮学习曲线**：第 1/2/3/... 轮的 SR、库规模、检索命中率、技能采用率、技能中途降级率。没有曲线就不该叫 self-evolving。
3. **no-op 对照（借自 SEA）**：一个"结构上一样但内容为空/随机"的记忆与技能库，用来把"框架带来的组织收益"与"知识内容带来的收益"去混淆地分开。本文的 A→B 增益里，有多少只是"有了 host 与 router"？
4. **单机制消融**：技能修复 on/off；写入门控 on/off；page_validated-only vs 允许 launchable；Top-5 检索 vs Top-1 vs 全库。
5. **退化压力测试**：人为改变环境（换 app 版本、改布局），观察库是否**优雅退化**还是**崩溃**；测综述提到的 "maintenance-off collapse"。
6. **成本–收益前沿**：把 host token 开销画进图里，报告 SR/token 曲线，而不是只报 SR。本文的 65k vs 10k host token 差异说明这条曲线很重要。

### 一句话带走
**"Know Deeply, Act Perfectly" 的真正内容是一个类型系统**：记忆有类型（policy 直注 / lesson 可排序）、子任务有类型（$I_i$/$O_i$ 声明 + fail closed）、技能有类型（每步 valid_state + state_contract）、快捷方式有类型（candidate / launchable / page_validated）。**自进化系统能不能不退化，取决于它有多少东西是"可被机器检查的"，而不是它蒸馏了多少条知识。** 本文在这一点上做得比大多数记忆/技能论文都好——可惜它在评估自己是否真的"进化"时，恰恰没有用上同样的严格性。

## 参考信息

### 论文与资源
- arXiv: https://arxiv.org/abs/2607.12625 （PDF 标注 v2，2026-07-15）
- 代码: https://github.com/HITsz-TMG/KnowAct
- 实验日志: https://github.com/HITsz-TMG/KnowAct/releases/tag/Result
- 网站: 见论文首页 Website 链接
- 通讯作者: Baotian Hu (hubaotian@hit.edu.cn)，哈尔滨工业大学（深圳）/ 深圳河套研究院

### 关键基准与基线
- **MobileWorld**（Kong et al., 2025, arXiv:2512.19432）：201 任务 / 20 app；本文用 **117 任务 GUI-Only 子集**，原生确定性判定器，50 步上限，pass@1 为主指标。
- **AndroidDaily**（StepFun, 2025, arXiv:2512.15431）：235 条目 / 194 可用；无原生判定器，本文用 `qwen3.5-flash` + 两位人类专家（1.0/0.5/0）。
- **基座模型**：Qwen3.5-397B-A17B（host）、Qwen3.5-35B-A3B（executor）、Kimi-K2.6（host+executor）。
- **对比对象**：Seed-2.0-Pro 63.2、GPT-5.5 62.4、Gemini-3.1-Pro-Preview 58.1、Claude-Opus-4.7 56.4、GUI-Owl-1.5-32B 43.9、ForgeOwl-8B 41.0、MAI-UI-235B-A22B 39.7、Doubao-1.5-UI-TARS 26.3、UI-Venus-72B 16.4。

### 关键数字速查
| 项 | 数值 |
|---|---|
| MobileWorld 最佳（Kimi-K2.6 + host + memory + skills） | **64.1** SR |
| Kimi 基座增益 | 55.6 → 64.1（**+8.5**） |
| Qwen3.5-35B 增益（用 Kimi 蒸馏的记忆+技能） | 24.8 → 41.0（**+16.2**） |
| Qwen3.5-35B 自蒸馏 | 24.8 → 34.5 → 37.9 |
| 397B host 直接参与（最佳 Qwen 配置 F） | **46.2** SR，23.7 步，260,516 token |
| 技能复用效果（调用技能的任务） | −3.3 步，−6% token，SR +4.9（35B）/ +1.9（397B），pass@3 +1.2 / **+0.0** |
| host 开销 | 65,224 token（35B，占 23%）vs 10,096（397B，<4%） |
| pass@3 全对最高 | 32.5%（配置 F） |
| AndroidDaily | resolved **78.61** / all **64.89** |
| HarmonyOS / Windows | 48/63（**76.2%**）/ 21/30（**70.0%**） |
| 调用了技能的任务数 | 83/117（35B）、87/117（397B） |

### 论文自陈的未来工作
把 Knowledge 模块、外部通用工具、GUI subagent 做**更紧的原生集成**，消除刚性的顺序流水线交接；设计一个**统一的联合规划器**，在**一个决策周期内同时权衡知识检索、非视觉工具调用与 GUI 动作**，降低 host–subagent 通信开销。

> [!tip] 关键启示
> 把"记忆"和"技能"分成两套存储、走两条通道：**记忆在低层控制开始之前改变任务上下文（app 选择、分解、恢复），技能在执行当中把多步压成一个带状态自检的 commit**。让技能的每一步都带 `valid_state` + 结构化 `state_contract` 与三档降级路径，让子任务用 $(g_i,h_i,I_i,O_i)$ 声明输入输出并 **fail closed**，让快捷方式必须从 candidate 经设备端校验升格为 page_validated——**自进化系统的可靠性来自"有多少东西可被机器检查"，而不是"蒸馏了多少条知识"。**

> [!warning] 注意事项
> - **最大问题：没有任务级 held-out 划分。** 记忆与技能从轨迹中蒸馏，却在同一个 117 任务子集上评测；117 任务里有 83–87 个调用了技能（覆盖率 71–74%），**评测污染风险高**，增益可能大部分是"每任务经验缓存"而非泛化的自进化。
> - **SOTA 边际薄且基线不同源**：64.1 vs 63.2 只差 0.9 点（≈1 个任务），而作者自跑的 397B（40.7）与其公开分（42.7）就差 2 点。
> - **"自进化"缺少对应实验**：无多轮学习曲线、无技能修复的独立消融、无 no-op 对照。
> - **技能库只增不减**：无 retirement/停用机制，无库规模与检索命中率报告；固定坐标与 sha256 state fingerprint 在 app 改版后会成批失效。
> - **记忆写入无治理**：门控只是格式性过滤（空/取消/超时/纯技能完成 + 近重复），没有证据支持度判定；GUI 布局教训过期极快。
> - **安全护栏是 prompt 级软约束**（"不得加 pay/delete/send"由 LLM 自觉遵守），而系统会在真机上下单、发短信。
> - **AndroidDaily 协议偏宽松**：同族模型（Qwen）自评 + resolved 排除 41 个不可用条目（64.89 → 78.61）+ 在 iOS 设备上评一个 Android 基准。

> [!success] 推荐指数
> ⭐⭐⭐⭐ 记忆 + 技能自进化方向**强烈推荐读方法与附录**（state contract、修复优先、fail-closed 黑板、shortcut 两级升格、五个 prompt 契约原文都很有工程价值），但**实验结论要打折读**——把它当作一份优秀的系统设计文档，而不是一份"自进化有效"的严格证据。
