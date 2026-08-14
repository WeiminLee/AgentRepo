---
date: "2026-08-05"
paper_id: "2607.27056v2"
title: "Setoka: A Benchmark for Hierarchical User Understanding in Personalized Agents over Heterogeneous Data"
authors: "Lingyang Zeng, Guangze Chen, Kaichen Yu, Zhicheng Pan, Siyang Weng, Zirui Hu, Xiangyun Du, Hailin He, Rong Zhang, Chengcheng Yang, Kai Huang, Xuan Zhou"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 个性化智能体
  - 用户理解
  - 记忆评测
  - 分层记忆
quality_score: "8.5/10"
related_papers: []
created: "2026-08-05"
updated: "2026-08-05"
status: analyzed
---

# Setoka: A Benchmark for Hierarchical User Understanding in Personalized Agents over Heterogeneous Data

## 基础信息
- **论文ID**：2607.27056v2
- **作者**：Lingyang Zeng, Guangze Chen, Kaichen Yu, Zhicheng Pan, Siyang Weng, Zirui Hu, Xiangyun Du, Hailin He, Rong Zhang, Chengcheng Yang, Kai Huang, Xuan Zhou
- **机构**：华东师范大学 / 香港中文大学
- **发布时间**：2026-07-29
- **会议/期刊**：AAAI 2027 (cs.AI, cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2607.27056v2) | [PDF](https://arxiv.org/pdf/2607.27056v2)

## 摘要

### 英文摘要
Personalized agents are increasingly applied to assist users across a wide range of tasks. Effective personalized assistance requires not only retrieving explicit facts from past interactions stored in agent memory, but also inferring abstract personal characteristics. However, existing memory benchmarks primarily evaluate whether an agent can retrieve information explicitly stated in conversational histories, failing to provide an effective assessment of deeper user understanding. In this work, we propose Setoka, a benchmark for evaluating memory-augmented personalized agents with hierarchical user understanding from heterogeneous data. Grounded in theories from cognitive and personality psychology, Setoka defines four levels of user understanding, i.e., semantic memory, episodic memory, behavior pattern, and personality trait. Moreover, to enable realistic yet privacy-preserving evaluation, we design a psychometrics-based pipeline that synthesizes diverse, coherent heterogeneous user data and queries at scale. Finally, we leverage Setoka to evaluate 3 language models combined with 5 memory systems for 10 synthetic users. Our comprehensive evaluation reveals that while existing systems perform well on semantic memory retrieval, their performance declines on episodic memory. Moreover, when dealing with behavior pattern and personality trait understanding tasks that require integrating heterogeneous and fragmented information dispersed over time, performance declines even further. These findings demonstrate that user understanding cannot be handled by simple fact retrieval, motivating the design of memory mechanisms for cross-source integration and abstraction over long-term user behavior.

### 中文翻译
个性化智能体正越来越多地被部署来协助用户完成各种任务。有效的个性化协助不仅需要从智能体记忆中检索过去交互中的显式事实，还需要推断用户的抽象个性特征。然而，现有记忆评测基准主要评估智能体是否能检索对话历史中明确陈述的信息，未能有效评估更深层次的用户理解。本文提出 Setoka，一个用于评估从异构数据中实现分层用户理解的记忆增强个性化智能体的基准。基于认知心理学和人格心理学理论，Setoka 定义了四个用户理解层次：语义记忆、情景记忆、行为模式和人格特质。此外，为实现真实且隐私保护的评测，我们设计了一个基于心理测量学的流水线，可大规模合成多样化、连贯的异构用户数据和查询。最后，我们利用 Setoka 对 3 个语言模型与 5 个记忆系统在 10 个合成用户上进行了评估。结果显示，现有系统在语义记忆检索上表现良好，但在情景记忆上性能下降，而在需要整合跨时间的异构分散信息的行为模式和人格特质理解任务上，性能下降更为显著。

## 1. 解决什么问题？

### 背景
个性化智能体（如个人助手）需要记住用户的信息才能提供好的服务。但"记住用户"这件事天然有层次：最浅层是记住一个显式事实（比如"张总的电话是多少"），中间层是理解用户的行为模式（比如"用户每周约几次朋友"），最深层是推断人格特质（比如"用户的外向程度如何"）。现有记忆评测基准（LongMemEval、LoCoMo、PersonaMem 等）几乎只测最浅层——从对话文本中查到显式事实。更深层的理解根本没被评估。

### 问题是什么
构建一个能评测深层用户理解的基准很难，因为：
1. **隐私问题**：收集真实用户的异构数据（消息、日程、社交关系）涉及隐私
2. **人格采样**：真实人格特质不是独立出现的（外向的人通常也更开放），随机采样会生成不真实的用户画像
3. **行为多样性**：同一个人格特质在不同事件类别中表现不同，不能只生成刻板印象
4. **一致性**：长周期数据中，不同来源的记录（日历、消息、位置）对同一事件必须一致

## 2. 用了什么方法？

### 核心思想
Setoka 的核心是**一个基于心理测量学的数据生成流水线**，从抽象到具体合成用户的完整数据：先采样人格特质（Big Five），然后通过心理量表映射到行为模式，再展开为具体事件，最后生成异构记录。这样生成的用户数据既有心理学根基，又能保证数据一致性，还能提供每个层次的参考答案。

### 方法架构

![[2607.27056_setoka-overview_page1.png|800]]

> 图1：Setoka 整体架构。左：从抽象人格特质到具体语义记忆的四层用户理解层次。右：代表性查询在每个层次上的证据范围变化。

![[2607.27056_setoka-pipeline_page1.png|800]]

> 图2：Setoka 的数据生成流水线。(a) 考虑相关性的多变量高斯人格采样；(b) 基于心理量表的行为模式生成；(c) 事件树粗到细层级展开；(d) 从事件导出异构记录。

### 关键创新
1. **四层用户理解框架** — 语义记忆 → 情景记忆 → 行为模式 → 人格特质，从具体到抽象。每个层次定义了明确的证据范围（$\mathcal{E}_{\mathrm{SM}} \subseteq \mathcal{E}_{\mathrm{EM}} \subseteq \mathcal{E}_{\mathrm{BP}} \subseteq \mathcal{E}_{\mathrm{PT}}$）和推理操作（选择 $\sigma$ → 链接 $\lambda$ → 聚合 $\gamma$ → 泛化 $\rho$）。
2. **考虑相关性的多层次高斯采样** — 人格特质不是独立采样的，而是从协方差矩阵来自元分析的大五人格相关性的多变量高斯分布中联合采样，生成更真实的用户画像。
3. **基于心理量表的行为了生成** — 使用 BFI-2 量表（60道题）将人格特质分数映射到行为模式，比直接 LLM 生成更细粒度、更不刻板。
4. **事件树生成 + 异构记录派生** — 粗到细的层级事件树，每个事件作为"单一真相来源"，从这个来源派生出所有相关异构记录（日历、消息、位置等），保证跨记录一致性。

### 数学公式

**四层用户理解的形式化**：
$$\begin{aligned}
a_{\mathrm{SM}} &= \sigma(\mathcal{E}_{\mathrm{SM}}), \quad |\mathcal{E}_{\mathrm{SM}}| = 1 \\
a_{\mathrm{EM}} &= \lambda(\{a_{\mathrm{SM}}^{(j)}\}_j) = (\lambda \circ \sigma)(\mathcal{E}_{\mathrm{EM}}), \quad \mathcal{E}_{\mathrm{EM}} = \bigcup_j \mathcal{E}_{\mathrm{SM}}^{(j)} \\
a_{\mathrm{BP}} &= \gamma(\{a_{\mathrm{EM}}^{(i)}\}_i) = (\gamma \circ \lambda \circ \sigma)(\mathcal{E}_{\mathrm{BP}}), \quad \mathcal{E}_{\mathrm{BP}} = \bigcup_i \mathcal{E}_{\mathrm{EM}}^{(i)} \\
a_{\mathrm{PT}} &= \rho(\{a_{\mathrm{BP}}^{(c)}\}_c) = (\rho \circ \gamma \circ \lambda \circ \sigma)(\mathcal{E}_{\mathrm{PT}}), \quad \mathcal{E}_{\mathrm{PT}} = \bigcup_c \mathcal{E}_{\mathrm{BP}}^{(c)}
\end{aligned}$$

**人格特质采样**：
$$\boldsymbol{\theta}_u \sim \mathcal{N}(\boldsymbol{\mu}, \boldsymbol{\Sigma}), \quad \boldsymbol{\Sigma} = \mathbf{D}\widetilde{\mathbf{R}}\mathbf{D}$$

其中 $\widetilde{\mathbf{R}}$ 是从元分析中提取的大五人格特质相关系数矩阵。

## 3. 实验怎么设计的？

### 数据集
- 10 个合成用户的大五人格向量
- 23 个数据 schema（3 种数据模型：结构化、非结构化、图）
- 覆盖语义记忆、情景记忆、行为模式、人格特质四个层次的查询

### 基线方法（5种记忆系统）
- **Mem0**：压缩对话为可编辑的用户事实存储
- **MemGPT**：工作记忆与外部存储间的上下文管理
- **Cognee / HippoRAG 2**：图结构记忆组织，支持多跳检索
- **MemMachine**：时间邻近记忆检索

### 评估指标
各层次使用不同的评估指标：
- 语义记忆：精确匹配准确率
- 情景记忆：跨记录链接准确率
- 行为模式：聚合统计准确率
- 人格特质：泛化推理准确率

### 主要结果

| 记忆系统 | 语义记忆 | 情景记忆 | 行为模式 | 人格特质 |
|---------|---------|---------|---------|---------|
| 现有系统平均 | 高 | 中等 | 低 | 很低 |
| 趋势 | 显式事实检索 OK | 跨记录链接下降 | 跨时间聚合显著下降 | 跨类别泛化几乎失效 |

> 核心发现：从语义记忆到人格特质，性能呈阶梯式下降，说明现有记忆系统在深层用户理解上存在系统性短板。

## 4. 消融实验与结论

### 消融设计
Setoka 的消融主要体现在其生成流水线的各个组件验证：
1. 人格相关性：对比独立采样 vs 多变量联合采样的人格真实性
2. 行为模式生成：对比直接 LLM 生成 vs 心理量表引导的多样性
3. 事件树结构：对比层次化逐步生成 vs 一次性生成的跨记录一致性
4. 异构数据模型：对比单一数据源 vs 多数据源对检索性能的影响

### 关键结论
1. 语义记忆检索（显式事实查询）是现有系统的"舒适区"，但这不代表智能体真的"理解"用户
2. 从情景记忆开始，需要跨记录链接，性能明显下降
3. 行为模式和人格特质理解需要跨时间/跨类别的证据整合，现有系统几乎无法胜任
4. 心理测量学指导的生成方法比纯 LLM 生成更真实、更多样化
5. 异构数据对记忆系统的挑战远大于同构对话数据

## 5. 借鉴价值

### 对该领域的贡献
Setoka 是目前唯一一个同时覆盖**四层用户理解**和**异构数据模型**的基准。它将人格心理学引入智能体记忆评测，为"记忆系统不能只做信息检索"这一论断提供了系统性的实验证据。

### 横向对比
与 [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]]、[[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]]、[[Structured_Memory_for_Edge_Language_Models_Persistent_Context_and_Corpus_Retrieval_via_O(1)_SSM_State_Injection|PRECOG]] 等记忆方法论文不同，Setoka 是**评测基准**而非新方法。它的独特之处在于：其他基准只测"事实能拿回来吗"，Setoka 测的是"智能体真的理解用户吗"。

### 局限性
1. 只有 10 个合成用户，用户多样性有限
2. 合成数据与真实用户数据之间有差距
3. 只评估了 5 种记忆系统，未覆盖最新方法
4. 人格特质采样基于大五模型，其他人格维度（如 MBTI）未覆盖
5. 行为模式到事件的映射仍依赖 LLM，可能存在风格偏差

## 我的评价

**8.5/10** — 对智能体记忆评测领域的重要贡献。四层用户理解框架为 memory→skill 方向提供了关键的评测维度：如果记忆系统连"理解用户行为模式"都做不到，那"从记忆提取技能"就无从谈起。建议在后续的 memory→skill 研究中，至少用 Setoka 的行为模式层来评估技能提取的质量。

## 相关论文
- [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]] — 记忆渐进执行，可在 Setoka 的语义/情景层上评测
- [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] — 可写记忆的事务边界，与 Setoka 的更新可靠性相关
- [[Structured_Memory_for_Edge_Language_Models_Persistent_Context_and_Corpus_Retrieval_via_O(1)_SSM_State_Injection|PRECOG]] — SSM 状态注入记忆，与 Setoka 的持久记忆评测互补
- [[Cognitive-structured_Multimodal_Agent_for_Multimodal_Understanding_Generation_and_Editing|Cognitive-structured Multimodal Agent]] — 情景视觉记忆，与 Setoka 的 episodic memory 层对应

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.27056v2)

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
