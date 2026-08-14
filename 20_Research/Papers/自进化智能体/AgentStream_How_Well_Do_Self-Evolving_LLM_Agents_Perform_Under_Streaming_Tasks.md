---
date: "2026-08-05"
paper_id: "2608.00155v1"
title: "AgentStream: How Well Do Self-Evolving LLM Agents Perform Under Streaming Tasks?"
authors: "Dong Yan, Jian Liang, Dapeng Hu, Ran He, Nicholas Jing Yuan, Qi Zhang, Tieniu Tan"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 自进化评测
  - 流式任务
  - 跨域迁移
quality_score: "8.2/10"
related_papers: []
created: "2026-08-05"
updated: "2026-08-05"
status: analyzed
---

# AgentStream: How Well Do Self-Evolving LLM Agents Perform Under Streaming Tasks?

## 基础信息
- **论文ID**：2608.00155v1
- **作者**：Dong Yan, Jian Liang, Dapeng Hu, Ran He, Nicholas Jing Yuan, Qi Zhang, Tieniu Tan
- **机构**：中国科学院大学人工智能学院 / Microsoft / 中国科学院自动化研究所 / 南京大学
- **发布时间**：2026-07-31
- **会议/期刊**：cs.AI, cs.LG
- **链接**：[arXiv](https://arxiv.org/abs/2608.00155v1) | [PDF](https://arxiv.org/pdf/2608.00155v1) | [Code](https://github.com/microsoft/Sico/labs/AgentStream)

## 摘要

### 英文摘要
Large language model (LLM) agents can self-evolve by continually improving from their own accumulated experience. However, existing studies predominantly adopt independent evaluation. Consequently, the behavior of self-evolving agents in realistic streaming settings, where agents adapt to diverse and complex task streams, remains poorly understood. To address this gap, we introduce AgentStream, a unified framework that evaluates self-evolving agents spanning diverse evolution components by organizing agentic benchmarks into a configurable task stream and instantiating the Isolated, Sequential, and Interleaved streaming scenarios at test time, which progressively vary the scope and domain composition of the stream. Over these scenarios, we combinatorially evaluate five representative self-evolving methods across three frontier foundation models, disentangling how model capability, method architecture, and streaming scenario jointly shape self-evolution. Our results show that self-evolution reliability varies across streaming scenarios, the benefit of self-evolution is gated by model capability and non-monotonic in model strength, and no single method dominates across models and scenarios. These findings offer concrete guidance for selecting self-evolving methods across models and streaming scenarios.

### 中文翻译
大语言模型智能体可以通过持续从自身积累的经验中学习来实现自我进化。然而，现有研究主要采用独立评估范式。因此，自进化智能体在真实流式场景（智能体需适应多样且复杂的任务流）中的行为仍然知之甚少。为填补这一空白，我们提出 AgentStream，一个统一的评估框架。它将多个智能体基准组织成可配置的任务流，并在测试时实例化三种流式场景——Isolated、Sequential、Interleaved——逐步改变流的范围和领域组成。在这些场景下，我们对三种前沿基础模型上的五种代表性自进化方法进行组合评估，揭示了模型能力、方法架构和流式场景如何共同塑造自进化行为。结果显示：自进化的可靠性随流式场景变化，自进化的收益受模型能力门控且与模型强度呈非单调关系，没有单一方法能在所有模型和场景中占优。

## 1. 解决什么问题？

### 背景
自进化智能体（self-evolving agent）是当前 LLM 智能体研究的热点方向。这类智能体不是"部署即用、用完即走"的，而是在执行任务的过程中不断积累经验、改进自身能力——比如通过记忆模块记住什么方法有效、通过技能库提取可复用的操作流程、通过 harness 升级自己的工具配置。现有的自进化工作（ACE、A-Mem、AutoSkill 等）都是在独立任务上评估的：跑一个 benchmark，算一个平均分，看比 baseline 高多少。

### 问题是什么
但现实世界不是这么运行的。智能体部署后面对的是**连续的、混合的、不断变化的任务流**——上午处理一个代码 bug，下午回答一个知识问答，中间可能还穿插着工具调用。在这个流式场景下，自进化真的还能稳定提升吗？跨领域累积的经验会不会反而干扰后续任务？答案目前是未知的。现有评测要么是独立任务（每个任务自己管自己），要么是单 benchmark 流式（只评测一个记忆模块），没有人系统性地把**模型能力、进化方法、流式结构**三个维度放在一起评估。

## 2. 用了什么方法？

### 核心思想
AgentStream 的核心贡献是**一个可配置的流式评测框架**，而不是一个自进化方法。它把多个 agentic benchmark 组织成任务流，设计了三种流式场景，然后对 3 种基础模型 × 5 种自进化方法做组合评估，拆解出"什么场景下、什么方法、对什么模型有效"。

### 方法架构

![[self-evolving_page1.png|800]]

> 图1：AgentStream 的三种流式场景。从左到右：(a) Isolated：每个 benchmark 维护独立的进化状态；(b) Sequential：单一进化状态按固定顺序跨 benchmark 传递；(c) Interleaved：所有 benchmark 的任务混洗成一个统一流，共享进化状态。

### 关键创新
1. **三种流式场景设计** — Isolated（同域内进化）、Sequential（按序跨域迁移）、Interleaved（交错混合跨域）。三种场景逐渐增加任务多样性和跨域干扰，系统地覆盖了真实部署中可能遇到的各种情况。
2. **组合式评测框架** — 同时控制模型（GPT-5.4、Gemini 3.1 Pro、Claude Opus 4.7）、方法（ACE、A-Mem、ReasoningBank、AutoSkill、Harness）、场景（Isolated/Sequential/Interleaved），拆解三者对自进化效果的贡献。
3. **进化增益的形式化定义** — 定义 $\Delta = \mathrm{Perf}(\mathcal{M}, \mathcal{Q}, S) - \mathrm{Perf}(\mathcal{M}, \mathcal{Q}, \varnothing)$，把自进化收益量化，正数表示净改进，负数为干扰。
4. **覆盖六种 agentic benchmark** — AppWorld、BFCL、BrowseComp-Plus、HLE、SWE-bench Verified、Tau2，覆盖交互编码、工具调用、深度检索、学术推理、软件工程、对话智能体。

### 数学公式

**进化增益**：
$$\Delta = \mathrm{Perf}(\mathcal{M},\, \mathcal{Q},\, S) \;-\; \mathrm{Perf}(\mathcal{M},\, \mathcal{Q},\, \varnothing)$$

**进化状态更新**：
$$S_t = \textsc{Evolve}(S_{t-1},\, \tau_t),\quad \tau_t = (q_t, h_t, y_t, r_t)$$

其中 $\tau_t$ 是第 $t$ 个任务的交互轨迹（任务 $q_t$、历史 $h_t$、解 $y_t$、自生成反馈 $r_t$）。

## 3. 实验怎么设计的？

### 数据集/基准
- **AppWorld**：交互编码任务，多应用工作流执行
- **BFCL**：多步函数调用，跨域工具使用
- **BrowseComp-Plus**：深度检索，长文档合成
- **HLE**：专家级学术推理（多学科）
- **SWE-bench Verified**：真实软件工程（代码理解、定位、补丁）
- **Tau2**：对话智能体（双控环境，agent 与用户共享系统）

每个 benchmark 采样 N=50 个任务。

### 基线方法（5种自进化方法）
- **ACE**：进化 agent context（模块化生成+反思+curation）
- **A-Mem**：Zettelkasten 式记忆索引与链接，动态重组经验
- **ReasoningBank**：从成功/失败轨迹蒸馏推理策略为结构化记忆
- **AutoSkill**：从交互经验提取可复用技能（提取→结构化→迭代打磨→版本管理）
- **Harness**：同时维护 system prompt、技能、经验记忆的联合进化

### 评估指标
各 benchmark 原生评分 pipeline，最终用平均准确率（Avg）汇总。

### 主要结果

| 模型 | 方法 | Isolated | Sequential | Interleaved |
|------|------|----------|------------|-------------|
| GPT-5.4 (Vanilla 45.8) | A-Mem | 47.7 | 48.3 | **50.4** |
| | ACE | **47.1** | 44.5 | 42.4 |
| | ReasoningBank | 44.2 | 44.4 | **45.4** |
| | AutoSkill | 42.8 | 43.7 | **43.9** |
| | Harness | **45.6** | 44.2 | 43.7 |
| Gemini 3.1 Pro (Vanilla 56.6) | ACE | 59.1 | **62.0** | 58.3 |
| | A-Mem | **58.7** | 57.0 | 57.8 |
| | ReasoningBank | 58.9 | 59.0 | **60.1** |
| | AutoSkill | 58.6 | 58.5 | **59.1** |
| | Harness | **61.2** | 56.4 | 59.8 |
| Claude Opus 4.7 (Vanilla 63.9) | ACE | **67.0** | 66.6 | 61.9 |
| | A-Mem | 65.8 | **66.1** | 64.8 |
| | ReasoningBank | 65.6 | 64.3 | **66.1** |
| | AutoSkill | 64.7 | 64.6 | **65.4** |
| | Harness | 65.3 | 63.1 | **65.8** |

## 4. 消融实验与结论

### 消融设计
AgentStream 的"消融"体现在三个维度的交叉分析中：
1. **场景维度**：对比 Isolated vs Sequential vs Interleaved，看进化增益的变化
2. **模型维度**：在三个不同能力水平的模型上运行所有方法
3. **方法维度**：5 种方法覆盖 context/memory/skill/harness 四种进化组件

### 关键结论

**发现1：自进化并非普遍有益，可靠性取决于流式场景**
- Isolated 最可靠：75.7% 配置产生正增益，平均增益 +1.37%
- Sequential 和 Interleaved 的正增益率仅 62.3%，平均增益 +0.75% 和 +0.90%
- 反直觉的是：Interleaved（交错混洗）居然比 Sequential（按序迁移）增益更高且更稳定

**发现2：自进化收益受模型能力门控，且非单调**
- 最弱模型（GPT-5.4）平均出现负增益（自进化反而降低性能）
- 中等模型（Gemini 3.1 Pro）增益最大
- 最强模型（Claude Opus 4.7）增益虽有但边际递减
- 结论：自进化不是"模型越强效果越好"，存在一个"甜点区间"

**发现3：没有单一方法占优，方法和场景存在交互**
- 上下文集成方法（ACE、Harness）在 Isolated 上表现更好
- 检索式方法（A-Mem、ReasoningBank）在 Interleaved 上表现更好
- AutoSkill（技能提取）在所有场景下增益都有限
- 最优方法因模型而异，不存在跨模型的通用最优选择

## 5. 借鉴价值

### 对该领域的贡献
这是第一个系统性地在**真实流式任务场景**下评估自进化智能体的工作。它揭示了"独立评测高分的自进化方法，在流式场景下可能失效甚至有害"这一关键事实，为自进化智能体的评估范式提供了重要警示。

### 横向对比
与 [[Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]]、[[From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]、[[Knowledge-Centric_Self-Improvement|Knowledge-Centric Self-Improvement]] 等自进化方法论文不同，AgentStream **不提出新方法**，而是做**系统性评测**。它的价值在于提供了一个"对照实验"框架，让研究者能判断自己的自进化方法到底在什么条件下有效。

### 局限性
1. 每个 benchmark 只采样 50 个任务，样本量有限
2. Sequential 场景的 benchmark 顺序固定（未做顺序消融）
3. 只评估了 3 个模型，结论的泛化性有待验证
4. 所有 judge/user simulator 统一用 GPT-5.4，可能存在模型偏差
5. 未评估跨模型进化状态迁移（所有方法用同模型训练和测试）

## 我的评价

**8.2/10** — 一个及时且必要的评测工作。它用实验数据证明了"自进化不是银弹"，为 memory→skill 方向的研究者提供了重要的方法论参考：在提出新方法的同时，必须评估其在流式场景下的跨域稳定性。

## 相关论文
- [[Living-Harness_Is_an_Interactive-Agent_Evolver|Living-Harness]] — 同一团队的 harness 级自进化方法
- [[From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] — SOP 级技能提取，属于 AgentStream 评估的"skill"维度
- [[Knowledge-Centric_Self-Improvement|Knowledge-Centric Self-Improvement]] — 知识库自进化，与 AgentStream 的跨域评测形成互补
- [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] — 自进化记忆中的反馈分配问题
- [[SciToolAgent-Evo_An_Ontology-Aware_Self-Evolving_Agent_for_Open-World_Scientific_Tool_Acquisition|SciToolAgent-Evo]] — 开放世界工具获取，自进化 agent 的另一个维度

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.00155v1)
- [Code](https://github.com/microsoft/Sico/labs/AgentStream)

### 中文翻译
[英文摘要的中文翻译]

## 1. 解决什么问题？

### 背景
[通俗直白地讲清楚这个领域的背景——不用学术黑话，让非本领域的人也能看懂]

### 问题是什么
[具体要解决什么问题？为什么现有方法搞不定？]

## 2. 用了什么方法？

### 核心思想
[用一两句话把方法的核心说清楚——如果只能跟同事讲 30 秒，你会说什么？]

### 方法架构
[架构图：优先使用论文原图，没有原图时用 Mermaid 或 Canvas 手绘]

### 关键创新
1. [创新点 1] — [为什么重要]
2. [创新点 2] — [为什么重要]
3. [创新点 3] — [为什么重要]

### 数学公式（Markdown LaTeX）
- 行内公式使用 `$...$`
- 块级公式使用 `$$...$$` 并单独成行
- 行内示例：目标函数为 $L(\theta)$
- 块级示例：
    $$\theta^* = \arg\min_\theta L(\theta)$$

## 3. 实验怎么设计的？

### 数据集
- [数据集 1]：[规模、特点]
- [数据集 2]：[规模、特点]

### 基线方法
[列出对比的基线方法，简要说明]

### 评估指标
[列出指标，解释每个指标衡量什么]

### 主要结果
[实验结果表格和关键发现]

## 4. 消融实验与结论

### 消融设计
[消融实验的设计思路：拿掉了什么、变了什么、想验证什么]

### 关键结论
[从消融实验中得到了什么 insight]

## 5. 借鉴价值

### 对该领域的贡献
[这篇文章对该领域的核心贡献是什么]

### 横向对比
[与同领域其他文章相比，这篇文章的独特之处在哪]

### 局限性
[文章的局限性，简要列出]

## 我的评价

**[X.X]/10** — [一两句话的核心评价]

## 相关论文
- [[相关论文 1]] — [关系]
- [[相关论文 2]] — [关系]

## 外部资源
- [论文链接]
- [代码链接（如果有）]
- [项目主页（如果有）]
