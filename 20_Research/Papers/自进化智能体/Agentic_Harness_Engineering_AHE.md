---
date: "2026-07-29"
paper_id: "arXiv:2604.25850"
title: "Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses"
authors: "Jiahang Lin, Shichun Liu, Chengjun Pan, Lizhi Lin, Shihan Dou, Zhiheng Xi, Xuanjing Huang, Hang Yan, Zhenhua Han, Tao Gui, Yu-Gang Jiang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - L4-Harness
  - Observability-Driven
  - Co-Evolution
  - Coding-Agent
quality_score: "8.5/10"
related_papers:
  - ACE
  - TF-GRPO
  - NexAU
  - Codex-CLI
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Agentic Harness Engineering (AHE)

## 核心信息
- **论文ID**：arXiv:2604.25850
- **标题**：Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses
- **作者**：Jiahang Lin, Shichun Liu, Chengjun Pan, Lizhi Lin, Shihan Dou, Zhiheng Xi, Xuanjing Huang, Hang Yan, Zhenhua Han, Tao Gui, Yu-Gang Jiang
- **机构**：复旦大学 / 北京大学 / 上海期智致锋（Shanghai Qiji Zhifeng Co., Ltd）
- **发布时间**：2026-04-28（v1），2026-05-18（v4）
- **会议/期刊**：预印本（cs.CL / cs.SE）
- **链接**：[arXiv](https://arxiv.org/abs/2604.25850) | [PDF](https://arxiv.org/pdf/2604.25850) | [HTML](https://arxiv.org/html/2604.25850v4)
- **代码**：[china-qijizhifeng/agentic-harness-engineering](https://github.com/china-qijizhifeng/agentic-harness-engineering)

## 摘要翻译

### 英文摘要
Harnesses are now central to coding-agent performance, mediating how models interact with tools and execution environments. Yet harness engineering remains a manual craft... We introduce Agentic Harness Engineering (AHE), a closed loop that addresses these challenges through three matched observability pillars: (1) component observability; (2) experience observability; and (3) decision observability. Together, these pillars turn every edit into a falsifiable contract... Ten AHE iterations lift pass@1 on Terminal-Bench 2 from 69.7% to 77.0%, surpassing the human-designed harness Codex (71.9%) and the self-evolving baselines ACE and TF-GRPO. The frozen harness transfers without re-evolution: on SWE-bench-verified it tops aggregate success at 12% fewer tokens than the seed, and on Terminal-Bench 2 it yields +5.1 to +10.1pp cross-family gains across three alternate model families...

### 中文翻译
Harness（工具外壳/调用框架）已成为编码智能体性能的核心中介，决定模型如何与工具和执行环境交互。然而 harness 工程至今仍是一项手工技艺——要自动化它必须跨越三道坎：跨异构可编辑组件的动作空间、海量轨迹淹没的可行动信号、以及难以归因的编辑效果。本文提出 **Agentic Harness Engineering（AHE）**，一个由"三大可观测性支柱"驱动的闭环：(1) 组件可观测性——为每个可编辑 harness 组件赋予文件级表示，使动作空间显式且可回滚；(2) 经验可观测性——将百万级原始轨迹 token 蒸馏为分层、可下钻的证据语料；(3) 决策可观测性——每次编辑附 self-declared prediction，下一轮根据任务级结果进行验证。三大支柱把每次编辑都变成一份"可证伪契约"，使 harness 演化能自主推进而不退化为 trial-and-error。实验上，10 次 AHE 迭代把 Terminal-Bench 2 的 pass@1 从 69.7% 提升到 77.0%，超过人工设计的 Codex-CLI（71.9%）与自演化基线 ACE、TF-GRPO；冻结的 harness 无需再演化即可迁移到 SWE-bench-verified（最高聚合成功率，token 比种子少 12%），并在 3 个跨家族模型上获得 +5.1~+10.1pp 增益。消融显示增益集中在 tools/middleware/long-term memory，system prompt 单独反而回归。

### 核心要点提炼
- **研究背景**：harness 工程是编码智能体的"一等杠杆"，但当前靠手工调参，跟不上模型迭代速度
- **研究动机**：联合演化多组件的瓶颈不是 Agent 能力，而是 **可观测性**（observability）
- **核心方法**：三大可观测性支柱 → 把每次编辑变成可证伪、文件粒度可回滚的契约
- **主要结果**：Terminal-Bench 2 pass@1 69.7%→77.0%；跨 benchmark + 跨模型家族迁移正向
- **研究意义**：把 harness 从"手工工艺"变为"可外部化、可审计、可持续累积"的工程学习表面；为 L4 协议化/可观测性驱动路线树立工程标杆

## 研究背景与动机

### 领域现状
- 编码智能体在 SWE-bench、Terminal-Bench 等长程任务上快速进步，但其性能不仅取决于基座模型，同样取决于外围的 system prompt / tools / middleware / skills 等"harness"组件。
- Harness 设计对长程任务完成率有实质性影响，且**最优 harness 是模型特定的**——换模型就要重新适配。
- 现有自动优化工作大多只动单一组件（prompt 或 skill 或 playbook），很少联合演化整套可编辑组件。

### 现有方法的局限性
1. **动作空间异构**：prompt、tool、middleware、skill、sub-agent、memory 散落在数百行非结构化代码里，编辑易错。
2. **轨迹信号稀疏**：百万级 token 的原始轨迹淹没可行动信号。
3. **编辑效果难归因**：多个组件同时改动时，pass 率波动无法定位到具体编辑。

### 研究动机
> "联合演化的瓶颈是**可观测性**，而不是 Agent 能力。"（central insight）

一旦 evolution agent 在清晰动作空间上获得结构化上下文，它就能稳定收敛到更好的 harness 设计。因此 AHE 的设计原则是：**闭环的每一阶段都必须是可观测的**——组件、轨迹、决策三类 artifact 都以结构化、分层形式呈现给下一个 agent。

## 研究问题

**核心问题**：一个 evolution agent 如何联合且稳定地演化编码智能体 harness 的全部可编辑组件？

AHE 用三层可观测性回答这个问题，并把每次编辑绑定为一个"可证伪、文件级、可回滚"的契约。

## 方法概述

### 核心思想
把 harness 优化建模为由另一个 agent 驱动的闭环，**基座模型固定、只编辑显式 harness**。闭环每一阶段都产生可被下游 agent 读取的结构化 artifact。三大可观测性支柱构成 AHE 的骨架：

| 支柱 | 实现 | 解决的障碍 |
|---|---|---|
| ❶ 组件可观测性 | NexAU 解耦框架：7 类可编辑组件暴露为固定挂载点的文件 | 动作空间异构 |
| ❷ 经验可观测性 | Agent Debugger：百万轨迹 token → 分层 drill-down 证据语料 | 轨迹信号稀疏 |
| ❸ 决策可观测性 | Change Manifest：每次 edit 附 self-declared prediction，下轮验证、文件粒度回滚 | 编辑难归因 |

### 方法框架

#### 整体架构
![[2604.25850_method_page1.png|800]]]]

> 图2：AHE pipeline 把三个可观测表面连成一个闭环。Components / rollout experience / edit decisions 各自作为结构化 artifact 被下游 agent 读取，每次编辑都成为下一轮可证伪的预测。

#### 模块1：NexAU——可编辑、解耦的 harness 基底（组件可观测性）
- **7 类正交组件**（system prompt / tool description / tool implementation / middleware / skill / sub-agent config / long-term memory）暴露为单一 workspace 内固定挂载点的文件。
- 组件松耦合：加 middleware 不需要改 system prompt；加 skill 不需要动 tool。
- **每个失败模式映射到单一组件类**，每个逻辑 edit = workspace git history 的一次 commit → 文件级 diff + 回滚粒度免费。
- **种子 harness $H_0$ 故意极简**：只有一个 shell 工具，无 middleware/skill/sub-agent。最小种子强迫 AHE 添加的每个组件都用 measured rollout 证明自己的价值，避免污染后续编辑的归因。

#### 模块2：Agent Debugger——分层轨迹证据（经验可观测性）
- 对每个任务生成 $k$ 条 trace（百万级 token），用 Agent Debugger 把轨迹建模为"可导航的文件环境"：每条 message 一个文件，用 shell/script 工具访问。
- 产出三层证据语料：
  1. **per-task analysis report**（含 pass/fail 状态 + 根因/成功模式）
  2. **benchmark-level overview**（聚合报告，作为每轮入口）
  3. **原始 trace**（raw + 轻清洗，供 agent 验证报告主张）
- 渐进式披露（progressive disclosure）节省 token，让 evolution agent 看到的是结构化根因，而不是原始日志。

#### 模块3：Evolve Agent——证据驱动、可审计的编辑（决策可观测性）
两条硬约束：

1. **Controllability**：Evolve Agent 只能写 harness workspace；runs 目录、tracer、verifier、LLM 配置只读；种子 system prompt 标记为 non-deletable。杜绝"关闭 verifier / 换模型 / 提升推理预算"等捷径。
2. **Evidence-driven + falsifiable manifest**：每次 edit 附 manifest 条目——命名 failure evidence、推断根因、目标修复、**predicted impact**（预期修复集 + 预期回归集）。下一轮把预测集与观测到的 task-level delta 做交集 → per-edit verdict。被拒绝的 edit 在文件粒度回滚。

#### AHE 外环算法（Algorithm 1）

$$H_{\text{best}} \leftarrow H_0$$

每轮 $t=1..N$：
1. **Rollout**：$T_t \leftarrow \text{Rollout}(M, H_{t-1}, D, k)$（每任务 $k \geq 2$ 条 rollout，稳定 pass@1）
2. **Clean**：trace 归一化为 canonical form
3. **Attribute & Rollback**（$t \geq 2$）：$V_t \leftarrow \text{Attribute}(C_{t-1}, T_{t-1}, T_t)$，对前一轮 manifest 做归因，回滚被拒绝的 edit
4. **AgentDebugger**：$R_t \leftarrow \text{AgentDebugger}(\tilde{T}_t)$ 分层蒸馏
5. **Evolve**：$(H_t, C_t) \leftarrow \text{Evolve}(H_{t-1}, R_t, V_t)$ 产出新 workspace + 新 manifest
6. **Commit**：git 打 tag
7. **Update best**：若 $\text{Pass@1}(T_t) > \text{Pass@1}(H_{\text{best}})$ 则更新

关键设计：**attribution 在 distillation 之前**，使 verdict 进入证据语料，把每条 manifest 绑成契约而非 rationale。一个 explore agent 与 iteration 1 并行运行，从 NexAU 源码和公开编码 agent 参考中播种少量 reusable skills，从第 2 轮起可被 keep/refine/remove。

### 关键创新

1. **可观测性是设计支点，而非 agent 能力**——把"自动演化为什么难"重新归因到 observability，是 L4 路线的认知重塑。
2. **每次编辑都是可证伪契约**——self-declared prediction + 下轮验证 + 文件级回滚，把 self-justification 替换为 measurable contract。
3. **联合演化 7 类组件**——超越 prompt-only / skill-only 的单组件自演化（ACE、TF-GRPO），首次把整套 harness 作为组合整体演化。

## 实验结果

### 数据集
- **Terminal-Bench 2**（演化目标）：89 任务（4 easy / 55 medium / 30 hard），每任务超时 1 小时
- **SWE-bench-verified**（跨 benchmark 迁移）：500 任务跨 7 个仓库

### 实验设置
- **模型**：GPT-5.4（high reasoning），三个 role agent（Code Agent / Agent Debugger / Evolve Agent）共享同一基座
- **基线**：
  - 人工设计 harness：OpenCode、Terminus-2、Codex（71.9%）
  - 自演化基线：ACE（playbook 蒸馏）、TF-GRPO（trajectory feedback GRPO），均从同一 NexAU₀ 种子出发
- **指标**：pass@1（$k$ rollout 平均二值成功率）、tokens/trial（千 token）
- **运行时**：Harbor 调度、E2B 远程沙箱、InMemoryTracer + Langfuse；AHE 一次 campaign 10 轮 ≈ 32 小时
- **超参**：$k=2$、96 并发 rollout、Evolve Agent xhigh reasoning、500 max turns

### 主要结果

#### RQ1：主实验（Terminal-Bench 2）

![[training_curve_page1.png|800]]

> 图1：AHE 从 bash-only 种子出发，10 轮迭代把 pass@1 推到 77.0%，超越所有人工设计与自演化基线。

| Method | All (89) | Easy (4) | Med. (55) | Hard (30) |
|---|---|---|---|---|
| OpenCode | 47.2% | 75.0% | 52.7% | 33.3% |
| Terminus-2 | 62.9% | 75.0% | 74.5% | 40.0% |
| Codex（人工） | 71.9% | 75.0% | 80.0% | 56.7% |
| NexAU₀（种子） | 69.7% | 87.5% | 78.2% | 51.7% |
| ACE | 68.9% | 91.7% | 78.2% | 48.9% |
| TF-GRPO | 72.3% | 100.0% | 79.4% | 55.6% |
| **AHE** | **77.0%** | **100.0%** | **88.2%** | 53.3% |

- AHE 在 All/Easy/Medium 上最优；Hard 略低于 Codex，作者归因于组件间的干扰而非能力缺失（memory-only swap 在 Hard 上已超过 Codex）。
- ACE/TF-GRPO 只动 prompt/trajectory，触及不到承载 AHE 增益的 tools/middleware/memory 层。

#### RQ2：迁移性

**跨 benchmark（SWE-bench-verified）**：AHE 冻结 harness 在不重新演化下取得最高聚合成功率 75.6%，且 token 比种子少 12%、比 ACE 少 32%、比 TF-GRPO 少 21%。ACE/TF-GRPO 反而低于种子并多耗 11–29% token——因为 Terminal-Bench 蒸馏的 prompt 文本在异质任务上只增成本不重塑 policy。

**跨模型家族（Terminal-Bench 2）**：

![[transfer_model_page1.png|800]]

> 图3：AHE workspace 在 5 个异质基座上全部正向增益，跨家族 > 同家族。

| Base | NexAU₀ | AHE | Δ |
|---|---|---|---|
| GPT-5.4 medium | -- | -- | +2.3pp |
| GPT-5.4 high | 69.7% | 77.0% | +7.3pp |
| GPT-5.4 xhigh | -- | -- | +2.3pp |
| qwen-3.6-plus | 56.2% | 62.5% | +6.3pp |
| gemini-3.1-flash-lite | 36.5% | 41.6% | +5.1pp |
| deepseek-v4-flash | 51.7% | 61.8% | **+10.1pp** |

跨家族增益 > 同家族——离饱和点越远的基座越依赖 AHE 固化进 tools/middleware/memory 的协调模式。

#### RQ3：消融与分析

**组件级消融（Table 3）**：

| Variant | All | Easy | Med | Hard |
|---|---|---|---|---|
| NexAU₀ | 69.7% | 87.5% | 78.2% | 51.7% |
| + memory only | 75.3% | 50.0% | 83.6% | **63.3%** |
| + tool only | 73.0% | 75.0% | 87.3% | 46.7% |
| + middleware only | 71.9% | 100.0% | 81.8% | 50.0% |
| + system_prompt only | **67.4%** | 75.0% | 78.2% | 46.7% |
| AHE full | 77.0% | 100.0% | 88.2% | 53.3% |

- 三个单组件增益和 +11.1pp > AHE 全量 +7.3pp → **组件非加性叠加**，interaction 顶住总增益上限。
- **system prompt 单独反而回归 −2.3pp**：prose-level 策略依赖其他三组件才可执行。
- Hard 上 memory-only > full AHE：memory/middleware/prompt 都推向同一种 closure-style verification，叠加在长程预算里产生冗余 re-check。

**自归因可靠性（Figure 4）**：

![[prediction_fix_precision_page1.png|500]] ![[prediction_regression_recall_page1.png|500]]

> 图4：fix 预测精度/召回约 5x 随机基线（evidence-driven），但 regression 预测仅 2x 随机——**regression blindness**。Agent 能解释"为什么这编辑会有用"，却无法可靠预见"同一编辑会破坏哪些任务"，这是 AHE 曲线非单调的根源，也是未来自演化闭环最清晰的方向。

### 实验结果图（更多）

![[summary_fix_page1.png|600]]

> 各轮 fix 预测的 precision/recall 汇总。

![[summary_regression_page1.png|600]]

> 各轮 regression 预测的 precision/recall 汇总——大部分 regression 未被预见。

![[2604.25850_case_study_page1.png|600]]]]

> 案例研究：AHE 在某轮中如何定位根因、生成 edit、形成 manifest 并在下一轮被验证。

## 深度分析

### 研究价值评估

#### 理论贡献
- **可观测性驱动范式**：首次系统化论证"agent-driven 演化的瓶颈是 observability 而非 agent capability"，把 L4 自演化的设计支点从"更强的 evolver"转向"更结构化的可观测表面"。
- **可证伪契约模型**：把 self-declared prediction + 下轮验证 + 文件级回滚定义为一种介于"rationale-driven self-justification"与"外部 verifier"之间的中间形态，为 self-improvement 的可靠性提供了新约束层。
- **组件非加性发现**：实证表明 harness 组件交互非加性，stacking 有效编辑会顶住总增益——为"interaction-aware evolution"打开问题空间。

#### 实际应用价值
- **编码智能体持续改进**：AHE 提供一条与模型训练互补的轴——外部化、可审计的 harness 演化表面，让工程经验随模型迭代持续累积。
- **跨模型迁移**：冻结 harness 在 3 个跨家族模型上 +5.1~+10.1pp，意味着一次 AHE campaign 可服务多模型部署，降低 harness 适配成本。
- **token 经济性**：SWE-bench 上比种子少 12% token，把行为编码进 tools/middleware/memory 避免了 prompt-only 方案每次调用重复推导的开销。

#### 领域影响
- **短期**：Terminal-Bench 2 / SWE-bench 的工程实践标杆，可直接被 coding-agent 团队采纳。
- **中期**：推动 harness 工程从"手艺"走向"协议化、可审计的工程学科"，与 AGP（Autogenesis Protocol）等协议层工作互为印证。
- **长期**：为 L4 自演化系统的"observability-first"路线提供模板——component/experience/decision 三层可观测性可推广到 coding 之外的 agent 领域。

### 方法优势详解

#### 优势1：可证伪契约替代 self-justification
- **描述**：每次 edit 附 manifest（evidence / root cause / fix / predicted fix set + predicted regression set），下一轮用真实 task delta 验证。
- **技术基础**：file-level workspace + git history + Agent Debugger 的 per-task 报告。
- **实验验证**：fix 预测 precision 33.7% / recall 51.4%，约 5x 随机基线。
- **对比**：ACE/TF-GRPO 依赖 rationale-driven self-justification，无下轮验证约束。

#### 优势2：组件可观测性 → 清晰动作空间
- **描述**：7 类组件以文件挂载点暴露，每个失败模式映射到单一组件类。
- **技术基础**：NexAU 框架的解耦设计。
- **实验验证**：组件级消融能精确定位 gain 来自 tools/middleware/memory 而非 system prompt。

#### 优势3：跨任务/跨模型迁移性
- **描述**：冻结 harness 无需再演化即正向迁移。
- **技术基础**：gain 集中在 factual harness structure（tools/middleware/memory），而非 prose-level strategy。
- **实验验证**：SWE-bench 最高聚合成功率 + 12% token 节约；3 跨家族模型 +5.1~+10.1pp。

### 局限性分析

#### 局限1：组件非加性顶住总增益
- **描述**：三单组件增益和 +11.1pp > 全量 +7.3pp，叠加产生冗余。
- **原因**：memory/middleware/prompt 都推向同一种 closure verification，在长程预算里重复 re-check。
- **影响**：Hard 任务上 full AHE 反而不如 memory-only。
- **可能解决**：interaction-aware evolution（作者明确留作 future work）。

#### 局限2：Regression blindness
- **描述**：regression 预测 precision/recall 仅约 2x 随机基线，大部分回归未被预见。
- **原因**：agent 能为"为什么有用"辩护，但无法可靠命名"同一编辑会破坏哪些任务"。
- **影响**：演化曲线非单调，部分轮次倒退。
- **可能解决**：引入 regression foresight 机制——例如对每条 edit 做对抗性回归预测或历史相似 edit 的类比检索。

#### 局限3：演化操作点耦合
- **描述**：step budget / per-task timeout 是在 GPT-5.4 high 上拟合的，跨模型迁移数字耦合了 harness 可移植性与操作点耦合。
- **表现**：同家族内增益非单调（medium +2.3 / high +7.3 / xhigh +2.3）。
- **可能解决**：在多个操作点重新跑 loop。

#### 局限4：基准覆盖范围
- **描述**：仅在 Terminal-Bench 2 演化、SWE-bench-verified 迁移；更广编程语言、repo 规模、human-in-the-loop 未测。

### 适用性与场景分析

#### 适用场景
- **长程编码 agent**：Terminal-Bench / SWE-bench 这类多步 edit-and-verify 工作流
- **多模型部署**：一次演化服务多个基座家族
- **token 敏感场景**：相比 prompt-only 自演化可省 20–32% token

#### 不适用场景
- **纯推理任务**：harness 对推理质量无杠杆
- **强 saturated 基座**：增益空间小，AHE 的工程开销不划算
- **需要 prose-level 策略创新**：system prompt 单独回归，说明纯文字策略不是 AHE 的主战场

## 与相关论文对比

### [[Autogenesis_Protocol_AGP|Autogenesis Protocol (AGP)]] - 互补协议层
- **差异**：AGP 标准化"agent 组件如何随时间演化"的协议（RSPL/SEPL），AHE 是该协议思想在 coding-agent harness 上的工程实例化——但 AHE 不显式提供跨组件协议接口，而是用文件级 workspace + git 实现等价能力。
- **改进**：AHE 的可证伪契约（manifest + 下轮验证）比 AGP 的 commit/rollback 多了一层"预测验证"。
- **互补性**：AGP 提供 protocol 形式化，AHE 提供 observability 工程范式；二者结合是 L4 协议化 + 可观测性路线的完整形态。

### [[Self-Evolving_Agent_Harnesses_via_Gated_Semantic_Quality-Diversity|Gated Semantic Quality-Diversity (GSQD)]] - 同类对比
- **差异**：GSQD 用质量-多样性搜索演化 harness，AHE 用 observability-driven 闭环 + 可证伪契约。
- **改进**：AHE 显式建模 decision observability，把 edit 变成 falsifiable contract；GSQD 更偏探索式搜索。
- **性能对比**：无直接同基准数字，但 AHE 在 Terminal-Bench 2 上 77.0% 已超人工 Codex 71.9%。

### [[AREX_Towards_a_Recursively_Self-Improving_Agent_for_Deep_Research|AREX]] - 自演化路线对比
- **差异**：AREX 聚焦 deep research agent 的递归自改进，AHE 聚焦 coding-agent harness 的闭环演化。
- **共性**：都强调可观测性与可回滚的 self-modification。
- **关系**：同属 L4 自演化路线，但任务域不同。

## 技术路线定位

### 所属技术路线
本文属于 **L4 Harness 自演化** 路线，核心特征：
- **可观测性驱动**：observability is the design pivot
- **协议化/文件化**：组件 → 文件 → git → 可审计
- **可证伪契约**：edit = falsifiable contract
- **模型外部化学习**：基座冻结，只在 harness 表面累积经验

### 技术路线发展历程
```
prompt-only self-evolve (Promptbreeder/ACE) → skill/archive evolve (ADAS/AFlow) → trajectory-feedback (TF-GRPO) → 【AHE: 全组件可观测性驱动联合演化】 → interaction-aware evolution（未来）
```

### 本文在技术路线中的位置
- **承上**：继承 NexAU 解耦框架、Agent Debugger 轨迹分析、ACE/TF-GRPO 的自演化思想
- **启下**：为 AGP 等协议层工作提供工程范例；为 interaction-aware evolution、regression foresight 指明方向
- **关键节点**：首个把"observability"明确为 L4 自演化设计支点的工作

### 相关工作图谱
- **协议层**：AGP（RSPL/SEPL）、MCP、A2A
- **自演化基线**：ACE、TF-GRPO、ADAS、AFlow、Promptbreeder
- **基础设施**：NexAU、Agent Debugger、Harbor、E2B

## 未来工作建议

### 作者建议的未来工作
1. **Interaction-aware evolution**：组件非加性顶住增益，需要建模组件交互的演化策略
2. **Regression foresight**：闭合 regression blindness 缺口，是自演化闭环最清晰的方向
3. **多操作点去耦合**：在多个 step budget / timeout 上重跑 loop，解开 harness 可移植性与操作点的耦合

### 基于分析的延伸方向
1. **AHE × AGP 协议化**：把 AHE 的 file-level workspace + manifest 升级为 AGP 的 RSPL/SEPL 协议资源，获得跨系统互操作性
2. **Regression 对抗预测器**：训练一个专门预测"同一 edit 会破坏哪些任务"的 regression forecaster，作为 manifest 第二预测集
3. **跨域 harness 演化**：把 observability-driven 范式迁移到 browser agent / data analysis agent / deep research agent

### 改进建议
1. **组件交互建模**：在 Evolve Agent 中引入组件交互图，避免冗余 closure verification
2. **自适应 $k$ 与超时**：根据任务难度动态调整 rollout 数与超时，而非全局拟合
3. **更强 misuse guardrail**：当前 workspace-only 约束不够完整，需长程 cleanup 与更强误用防护

## 我的综合评价

### 价值评分

#### 总体评分
**8.5/10** — L4 自演化路线最贴近工程的标杆之作。把"observability is the bottleneck"立为支点，用三大支柱 + 可证伪契约把 harness 演化从手艺变成工程学科；跨 benchmark + 跨模型迁移 + 组件消融的实验设计完整且诚实，明确指出 regression blindness 与非加性两大局限。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 8.5/10 | "observability as pivot"的认知重塑 + 可证伪契约模型 + 联合演化 7 类组件 |
| 技术质量 | 8.5/10 | NexAU 解耦 + Agent Debugger 分层蒸馏 + manifest 归因，工程闭环完整 |
| 实验充分性 | 9/10 | 主实验 + 跨 benchmark + 跨 5 模型 + 组件消融 + 自归因可靠性分析，基线齐全 |
| 写作质量 | 8.5/10 | 结构清晰，RQ1/2/3 对应明确，消融与局限诚实 |
| 实用性 | 8.5/10 | 32 小时一次 campaign 即可服务多模型部署，token 经济性显著 |

### 突出亮点
- **observability > capability** 的认知重塑
- **可证伪契约**：把 self-justification 替换为 measurable contract
- **system prompt 单独反而回归**：诚实反直觉发现，证明增益来自结构而非 prose

### 重点关注
- 三大可观测性支柱的工程实现（NexAU 7 类组件 / Agent Debugger 分层 / Manifest 归因）
- 组件非加性 → interaction-aware evolution 的未来空间
- Regression blindness → 自演化闭环可靠性的核心缺口

### 可借鉴点
- **file-level workspace + git history** 作为 harness 可观测基底，可直接复用
- **self-declared prediction + 下轮验证** 模式可推广到任何 self-improvement 闭环
- **最小种子策略**：强制每个新增组件证明自身价值，避免种子污染归因

### 批判性思考
- **regression blindness 未被闭环解决**：AHE 靠 file-level rollback 兜底，但未预见 regression 本身就是成本
- **32 小时 campaign 成本不低**：对小团队仍重，需要更便宜的 distillation
- **Hard 任务上被 Codex 反超**：说明长程任务上 harness 组合仍有优化空间

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[Autogenesis_Protocol_AGP|Autogenesis Protocol (AGP)]] — 协议层互补：AGP 标准化演化协议，AHE 工程实例化
- [[Self-Evolving_Agent_Harnesses_via_Gated_Semantic_Quality-Diversity|Gated Semantic QD Harness]] — 同类 harness 自演化，质量-多样性搜索路线
- [[AREX_Towards_a_Recursively_Self-Improving_Agent_for_Deep_Research|AREX]] — 同属 L4 自演化，不同任务域

### 背景相关
- [[Automated_Design_of_Agentic_Systems_(ADAS)|ADAS]] — 自动化 agent 系统设计先驱
- [[AFlow_Automating_Agentic_Workflow_Generation|AFlow]] — workflow 自动生成
- [[Promptbreeder_Self-Referential_Self-Improvement_Through_Prompt_Evolution|Promptbreeder]] — prompt-only self-evolve 代表

### 后续工作
- interaction-aware harness evolution（本文留白）
- regression-foresight 自演化闭环（本文留白）
- AHE × AGP 协议化融合（跨系统互操作）

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2604.25850)
- [GitHub 代码](https://github.com/china-qijizhifeng/agentic-harness-engineering)
- [HTML 全文](https://arxiv.org/html/2604.25850v4)

> [!tip] 关键启示
> 联合演化 harness 的瓶颈是**可观测性，不是 Agent 能力**。把每次编辑变成可证伪、文件粒度可回滚的契约，harness 演化就能自主推进而不退化为 trial-and-error。

> [!warning] 注意事项
> - system prompt 单独演化反而回归——prose-level 策略不迁移
> - 组件非加性叠加顶住总增益，interaction-aware evolution 是必经之路
> - Regression blindness 是当前闭环最清晰的待解缺口

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。L4 Harness 工程化路线的标杆论文，observability-driven 范式重塑 + 完整实验 + 诚实的局限分析，是 coding-agent 自演化方向的必读。
