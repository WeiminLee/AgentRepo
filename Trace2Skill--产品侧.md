---
aliases:
  - 开源项目 Trace2Skill 对照
  - 工程侧 Trace2Skill
tags:
  - agent-skill
  - trace-to-skill
  - open-source
  - engineering
updated: 2026-08-10
---


## 概述：六个项目

| 项目                         | 性质                               | trace→skill 角色                                       |
| -------------------------- | -------------------------------- | ---------------------------------------------------- |
| **hermes-agent**           | 个人 agent 运行时（NousResearch）       | 默认开启的侧功能，治理层最强                                       |
| **EverOS+Raven**           | 记忆操作系统 + 宿主 agent runtime        | **EverOS** 是一等公民，但极其年轻；**Raven** 完全委托给 EverOS，贡献在检索侧 |
| **GenericAgent**           | 单体个人 agent 框架（中文）                | **READEME 声称的高级功能，代码里不存在**                           |
| **SkillClaw**              | 代理式多用户 skill 协作演化系统              | **唯一 purpose-built 项目**，多用户共享库                       |
| **MindMemOS**              | 记忆系统服务（REST API + SDK）           | **最接近学术理想**：严格跨轨迹归纳 + 版本状态机 + 评估数据                   |
| **TencentDB-Agent-Memory** | 团队记忆服务（HTTP API + Proxy + Panel） | **生产级技能抽取**：LLM 审查代理 + 6 工具闭环 + 最强验证闸门 + 版本管理        |


## 一、Hermes Agent

> 个人 agent 运行时，trace→skill 是默认开启的侧功能。治理层最强，但抽取停留在"LLM 读完对话写篇 markdown"的最朴素形态。

![[99_System/assets/hermes_agent_arch_一张信息架构图_展示_Hermes_Agent_的_trace_skill_流水_20260810_191627.png]]

**① 输入**：整条对话轨迹（OpenAI-format 消息数组快照），单条。触发条件：每 10 次工具调用触发一次 review fork（`_should_review_skills`），计数器在 `skill_manage` 被调用时清零。

**② 中间层**：无。trace → fork agent 读 prompt → 直接调用 `skill_manage` 写 markdown。无 episode 分段、无 subgoal 抽取、无候选对象。唯一的"结构"是 prompt 里的四级优先序（更新当前已加载 skill → 更新已有 umbrella → 加 support file → 新建 umbrella），让 LLM 在推理里自己做粒度决策。

**③ 聚合成 skill**：
- 产物：YAML frontmatter 的 markdown 目录包（`SKILL.md` + `references/` + `templates/` + `scripts/` + `assets/`）
- 代码强制校验：仅 `name`（≤64 字符）和 `description`（≤1024 字符，但系统提示词索引只截取前 60 字符）。无 dataclass、无 pydantic、无 JSON schema
- 凝聚路径：(a) 单 trace 模板一次性生成 + (b) 事后 curator 跨 skill 成品合并（默认关闭）
- 准入闸门：基本没有。写完即生效。唯一可选的是正则安全扫描（默认关闭）

**④ 维护与治理 ⭐**：
- 三态生命周期：`active` / `stale`（30 天未用）/ `archived`（90 天未用，移入 `.archive/`），+ `pinned` 正交豁免。状态机是确定性的，无 LLM
- 维护操作：add / update / edit / patch / merge / **split**（demote to references）/ **rollback**（tar.gz 快照，连 cron job 引用一起回滚）。**不是 append-only**，有真实 pruning
- 检索：纯词法 + 全库注入 system prompt。description 硬限 60 字符即一条 skill 的全部触发条件表达能力
- 使用统计：`bump_use` / `bump_view` / `bump_patch` 完整打点，但**无任何地方记录"用了 skill X 的 session 是否更成功"**
- 评估：**零**。唯一量化的是回路自身成本降低 26%（prompt-cache 共享）——量化的是开销，不是收益

**关键细节**：
- 明确禁止从环境性失败中学习——"负面结论会固化成自我拒绝，在实际问题修好几个月后，agent 还在引用它来拒绝任务"。补丁是把失败重写成修复动作
- review fork 差点污染用户真实 session：fork 共享父 session_id，结果把 harness 轮次写进了 session.db
- 用"产出配额"（每轮归档 ≥10 个）代替评估指标——对抗 LLM 在破坏性操作上的保守偏差
- 成本工程：fork 共享父 session 的 prompt cache 命中，routed-to-cheaper-model 时用 digest 重放，consolidation 默认关闭

---

## 二、EverOS+ Raven

> Agent 记忆中台，trace→case→skill 是记忆流水线中的一条链路。**中间层（AgentCase）刻画最精细，且唯一有质量评分驱动下游决策**。Raven 作为宿主消费其 AgentCase，贡献检索 fail-open 设计。

![[99_System/assets/everos_raven_arch_一张信息架构图_展示_EverOS_Raven_的_trace_case_ski_20260810_191904.png]]

**① 输入**：MemCell——由流水线前序阶段将原始对话按任务边界切分后的**任务级片段**（`ingest → sessionize → memcellify` 三步构建）。不是原始 trace 全量，也不是摘要，而是一个完整保留了工具调用参数和返回结果的**可独立分析的任务记录**。被 `AgentPipelineStarted` 事件触发抽取。

一个 MemCell 包含多条按时间排序的 user/assistant/tool 消息。

从 MemCell 到 AgentCase 的抽取过程，共 11 步（8 步确定 + 最多 3 步 LLM）：strip_system → heuristic 预过滤（工具调用<2 且消息<4 跳过）→ heuristic 截断 → 超限跳过 → 选择性 LLM 预压缩（>2000 字符的消息压缩到 ~10%）→ LLM 语义过滤（"值不值得提炼"）→ LLM 压缩提炼 → 硬截断 → 结构化解析 → 校验 → 组装。LLM 调用不是每轮必有——filter 判定为"不值得"就跳过。

**② 中间层 ⭐**：AgentCase——Pydantic 模型（`owner_id / task_intent / approach / quality_score / key_insight / timestamp / session_id / parent_id`）。核心设定：
- **approach**：强制逐字保留命令/代码/路径/错误信息，抽象描述用中文
- **key_insight**：必须是"策略转变"（strategy transition），不是步骤总结
- **quality_score**：纯 outcome-oriented 评分（0.0-1.0，5 tier），按最终交付物评分，不是按努力程度
- 持久化：`agents/<scope_id>/.cases/agent_case-<YYYY-MM-DD>.md`，append-only 每日日志

**一个 AgentCase 长什么样**？：
```
TaskIntent: 修复 CI 中 pytest 因缺少依赖导致测试失败的问题
Approach: 从错误日志中定位到缺少 `httpx` 包，执行 `pip install httpx` 后重新运行。命令：
  pip install httpx
  pytest tests/ -v --timeout=60
注意到测试环境与本地环境 Python 版本不一致（3.10 vs 3.11），使用 `pyenv` 切换版本对齐
KeyInsight: 意识到 CI 报错"ModuleNotFoundError"是增量安装问题而非环境配置错误后，改用 `pip install -r requirements.txt` 全量安装而非逐个补包
QualityScore: 0.75（任务完成，交付物可用，但未将修复写入 Dockerfile 固化）
```
→ 其中 approach 保留了 pip 命令、路径、版本号 verbatim；key_insight 记录的是"策略转变"（从补包到全量安装），不是步骤总结

**③ 聚合成 skill**（注意：以下流程在 EverOS+Raven 中**均未完全跑通**）：

EverOS 自身设计了 `AgentCase → cluster → skill` 的流水线（事件触发、策略文件、prompt 都存在），但 `trigger_skill_extraction` 策略的 `acluster` 调用可能未实现，**实际从未产出过 skill**。

Raven 作为宿主独立实现了一套 craft 流程——但**自动化管线未完成**，也没有真正跑通过。

**已实现的部分**（代码中存在，但未端到端验证）：
- 质量阈值：`quality_score < 0.2` 跳过聚类+skill 抽取；`< 0.5` 路由到"失败经验" prompt；`>= 0.5` 路由到"成功经验" prompt
- 失败案例产出假设型 skill（`## Potential Steps` + 强制 `## Pitfalls`），后续成功案例通过 regex 标题匹配晋升为已验证 `## Steps`
- 准入闸门：`maturity_score` 即 `_evaluate_maturity`（4 维 rubric，summed/20）**默认关闭**，导致线上每条 skill 的 `maturity_score` 恒为 1.0

**④ 维护与治理**：
- **EverOS 侧**：AgentCase 写入后无修改、无版本、无生命周期管理，append-only。skill 无退役

---

## 三、GenericAgent


![[99_System/assets/genericagent_arch_一张信息架构图_展示_GenericAgent_的_trace_skill_流程_20260810_192202.png]]

**① 输入**：模型上下文窗口里的折叠摘要（每轮一行 `[Agent] <summary>`，被截断到 80 字符），**不是 trace**。`start_long_term_update` 从不打开 `temp/model_responses/` 的完整记录——有全量 trace，却用摘要做归纳。触发条件：LLM 自行决定调用 `start_long_term_update` 工具。

**② 中间层**：无。一次性 LLM 直接写文件。完整链路——`start_long_term_update` 返回 prompt + 元 SOP → 下一轮 LLM 直接调 `file_patch`/`file_write` 改 `memory/*.md`。唯一像"中间表示"的是元 SOP 里的分类决策树（是环境事实→L2？是通用操作规律→L1？是特定任务技术→L3？），但它是给模型看的自然语言 if-else，不是数据结构。

**③ 聚合成 skill**：
- 产物：自由格式 markdown + 自由格式 Python 脚本。**无 schema**
- 唯一被程序化解析的"技能库"是 L1 索引——纯字符串拼接，格式为 `场景触发词: 文件名(反直觉关键词)`，由 `|` 分隔。**一条"技能"= 一个字符串片段**
- 凝聚路径：纯 (a) 单 trace 模板一次性生成
- 准入闸门：**完全没有**。写入即生效。唯一程序化门禁是 `if self.current_turn < 10`——"任务少于 10 轮不许写记忆"。用任务长度近似经验价值

**④ 维护与治理**：
- 代码层面：无生命周期、无状态机、无退役
- 约定层面：存在手写 deprecated 惯例——`plan_sop.md` 正文开头写"已弃用 + 若在 L1 发现本文索引立即删除 + 改用哪个"，让任意路过的 agent 顺手执行 GC。**没有 lifecycle 表，退役指令就是正文第一段**
- 维护操作：全部靠 LLM 读治理 SOP 后自己动手改文件。无调度、无触发条件、无自动化
- 检索：纯词法 + LLM 自主决策，零向量。L1 索引（≤30 行）常驻注入，每 10 轮或调用 `start_long_term_update` 时注入。L2/L3 全文不注入，模型看到 L1 触发词后自己 `file_read`
- 检索 miss：什么都不发生。无 fallback、无 miss 日志、无触发抽取
- 使用统计：采集了 `file_access_stats.json`，**但全库只有写入点，没有任何读取点**。纯死数据

**关键细节**：
- L1 索引的"存在性编码"理论：注入成本是第一约束。"该删：直觉能力；该留：反直觉触发词"。改名 ROI 常高于改索引
- 记忆写入的"损伤复利"风险模型："记忆修改是持久性伤害，错误每轮复利。L1 只能 patch 词级别修改，禁 overwrite"
- 治理 SOP 给出了可算的 ROI 公式：`ROI = (不放这几个词的犯错概率 × 代价) / 每轮词数成本`——但没有任何代码计算它

---

## 四、SkillClaw![[everos_cluster_v2_A_clean_minimalist_flowchart_diagram_ti_20260813_163232.png]]

> **唯一 purpose-built 的 trace→skill 项目**，也是唯一真正实现跨用户、跨 agent、跨设备集体演化的项目。架构：`skillclaw/`（客户端，FastAPI 反向代理）↔ 对象存储 / Nacos ↔ `evolve_server/`（服务端，定时演进引擎）。**只通过对象存储通信**，不直接 RPC。

![[99_System/assets/skillclaw_arch_一张信息架构图_展示_SkillClaw_的_trace_skill_流水线_架_20260810_192306.png]]

**① 输入**：完整的多轮 session（`prompt_text / response_text / tool_calls / tool_results / tool_errors / read_skills / modified_skills / injected_skills / prm_score`）。客户端（FastAPI 反向代理）拦截 LLM 请求，在转发前注入 skill，在转发后录制 session。每个 turn 的 PRM 评分（3 次并行多数投票，+1/0/-1，任意 OpenAI-compatible 终端）随 session 上传。session 完成时序列化为 JSON 上传到对象存储的 `pending/` 前缀。多个 agent 实例共享同一对象存储桶。

**② 中间层**：双通道（trajectory + summary），但都是"演化过程的输入"，不是"可检索的知识制品"：
- **`_trajectory`**：把原始 session 按步骤格式化成固定模板（`[Step 1] | PRM=+1 | Tool: read_file(路径) → ✓ | Agent: 回复`），**纯规则拼接，不调用 LLM**。每个字段只保留前 400 字符，太长的内容直接截断。目的是让 LLM 编辑器快速理解"发生了什么"
- **`_summary`**：LLM 对这个 session 的总结分析，8-15 句话，侧重分析"skill 起了多大作用、关键转折点在哪、工具用得对不对"。**trajectory 给事实，summary 给分析**，两者配合使用
- **和 EverOS 的区别**：EverOS 的 AgentCase 写完后存到 `.cases/` 目录里，以后可以被检索、被聚类、反复使用。SkillClaw 的 trajectory 和 summary **用完就丢**——既不存文件也不进数据库，只是临时传给下一阶段的 LLM 用来编辑 skill，编辑完就没了

**③ 聚合成 skill**：
- 产物：SKILL.md 目录包（兼容 Claude Agent Skills 的目录结构，可选 `references/` / `scripts/` / `assets/` / `history/` 子目录）。YAML frontmatter：`name / description / category`。body 是自由 markdown，prompt 显式禁止强制模板
- 6 阶段服务端管线（`--interval` 默认 60s 轮询）：

| 阶段    | 行为                                                                                                                                                            |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. 排空 | 从对象存储 drain 待处理 session                                                                                                                                       |
| 2. 摘要 | 并行构建双通道 IR（trajectory + summary）                                                                                                                              |
| 3. 评判 | 可选 LLM session_judge，4 维加权评分（task_completion 0.55 + response_quality 0.30 + efficiency 0.05 + tool_usage 0.10）**默认关闭**                                        |
| 4. 聚合 | **按 skill 引用分组 session**——一个 session 可能引用多个 skill，出现在多个组中。未引用任何 skill 的 session 落入 `__no_skill__` 桶，作为新 skill 候选                                              |
| 5. 演化 | 每组发一次 LLM 调用，LLM 可选 4 动作：`improve_skill / optimize_description / create_skill / skip`。保守编辑原则（保留 API 事实、不重写、agent 失败不归因于 skill）。冲突 merge 用 LLM 无 base 3-way 合并 |
| 6. 发布 | 三道门（**全部默认关闭**）                                                                                                                                               |


**④ 维护与治理**：
- 生命周期：只有 Nacos 发布路径下有发布状态（`draft / review / direct`），skill 本身无 active/probation/deprecated 状态标记
- 5 种演化动作：`create_skill / improve_skill / optimize_description / skip / merge`（冲突时）。**无 split、无 compress、无 retire、无 archive——且无 DELETE**。
- 检索：**生产路径是全量注入到 system prompt**（按最近使用排序），有 embedding 检索代码（50 行）但只被 test 调用。超过 30,000 字符时降级为 name-only 格式

- 使用统计：`record_feedback` 对 `injected_skills`（全库所有 skill）和 `read_skills` 都打分。由于 `injected_skills` 是全库所有 skill，分母错误导致 `effectiveness` 收敛为全局成功率
- 5 路失败分类（`FailureType` 枚举，**但只有定义没有代码使用**）：`SKILL_CONTENT_STALE / SKILL_MISSELECT / SKILL_GAP / TOOL_ERROR / MODEL_BASELINE`
- 评估：**零**。20 个测试文件全部是协议/存储/配置测试


---

## 五、MindMemOS--只更新skill，不是从无到有的构建

> 记忆系统服务（非 agent 运行时）。通过 REST API 提供记忆读写和 skill 管理，配套 SDK 供 agent 集成。**trace→skill 是全功能在线流水线，跨轨迹归纳，且唯一有 SpreadsheetBench 评测数据**。架构：`SDK（detect_skill_context）→ 服务端（memory/add 记录轨迹）→ POST /v1/skills/evolve 触发演化`。

![[99_System/assets/mindmemos_arch_一张信息架构图_展示_MindMemOS_的_trace_skill_流水线_整_20260810_192407.png]]

**① 输入**：`add_record_v1` 集合中的完整 add 轨迹。每条 `POST /v1/memory/add` 请求的 `messages` 被 SDK 侧的 `detect_skill_context()` 解析——识别 OpenClaw 风格的工具调用（`read("SKILL.md")` → `usage=INJECTED`，`write/edit` → `usage=MODIFIED`），生成 `SkillContext` DTO 随请求发送。服务端将 `skill_bindings` 存入 `add_record_v1` 点，并记录 `task_id`（多轮次分组）和 `score`（轨迹评分）。触发条件：**显式调用 `POST /v1/skills/evolve { cloud_skill_id, mode }`**，不是自动触发。

**② 中间层**：`SkillTraceSummary`——LLM 对每条注入轨迹的**分析性摘要**（8-15 句），非结构化文本。存储在 `skill_trace_summary_v1` 集合中，1:1 对应 add 轨迹。字段：`summary_id / project_id / cloud_skill_id / add_record_id / skill_name / summary / created_at / consumed_version_id / score / task_id`。`consumed_version_id` 标记该摘要是否已被某个 skill 版本消费，防止重复使用。SUMMARY_SYSTEM prompt 要求覆盖：目标、轨迹流程、转折点、技能有效性、工具使用模式、结果。

**和 EverOS AgentCase 的区别**：AgentCase 是结构化经验记录（7 字段 Pydantic model），可检索、可聚类、可反复使用。SkillTraceSummary 是纯文本分析，写完存起来等被消费，**不被检索**，也不参与聚类——只用于驱动 skill 编辑。

**③ 聚合成 skill**：`SkillEvolver.evolve()` 流水线（7 步）：
1. 获取当前 skill 头部版本 + SKILL.md 文本
2. 扫描 add 轨迹，筛选 `usage=INJECTED` 且 `version_id` 属于目标 skill 谱系的候选
3. 阈值检查：`pending_count < min_aggregate(8)` 则跳过
4. 并行总结未总结的候选轨迹（`summary_concurrency=8`）
5. 按 add 时间排序，分批（`min_aggregate~max_aggregate`，默认 8 条一批）
6. 每批 3 次 LLM 调用：**propose patch**（读跨任务摘要，产出人类可读变更计划）→ **apply patch**（行号定位编辑操作，JSON replace/insert/delete，确定性应用）→ **rewrite**（可选，修复格式问题，默认关闭）
7. 新版本：`content_hash`（SHA-256）→ `version_id`（确定性派生）→ `skill_blob` 存储 → `SkillVersion`（`origin=CLOUD`，默认 `draft`）

**跨轨迹 vs 单轨迹**：**严格跨轨迹**。每批聚合 8 条来自不同任务的摘要，prompt 明确要求"只保留跨任务泛化的模式，禁止过拟合单一任务的值、文件名、确切答案"。打分的轨迹（`use_trajectory_score=true`，默认开）用 `PROPOSE_PATCH_SCORED_SYSTEM` 强化高分行为、抑制低分行为。

**④ 维护与治理**：
- **版本生命周期**：`observed → draft → evaluating → published → superseded / rolled_back`。演化默认产出 `draft`（可配置）。`published_head` 指向最新发布的版本，供 SDK 同步
- **版本标识**：类 Git 模型——`content_hash` = tree，`version_id` = commit，`cloud_skill_id` = repo，`version_label` = tag
- **SDK 侧治理**：`SkillManager` 支持 register / push / pull / sync / update / rollback / diff / unregister。`SkillInstaller` 原子性文件替换 + 备份恢复。`SkillPendingUploadStore` 本地外出箱重试
- **检索**：服务端 `GET /v1/skills`（列表）+ `GET /v1/skills/{id}/versions?since=`（增量元数据）。SDK 通过 `published_head` 检查更新
- **使用统计**：无显式打分系统。`SkillTraceSummary.consumed_version_id` 跟踪消费，`score` 输入补丁提案，`pending_count/threshold` 做容量规划
- **演化与记忆管道分离**：dreaming 管道和 feedback 管道**不直接连接 skill 生成**。连接点在 `apply_patch_ops` 的 `feedback_on_parse_error`——编辑失败时 LLM 自动纠错而不重新运行整个 prompt
- **评估**：**有**（六个项目中唯一有 skill 评测的）。SpreadsheetBench-Verified（400 任务子集）：MindEvolve-Unsup 55.3% vs No-skill 51.3%，MindEvolve-Sup 57.2%。消费约 5.5M 演化 token



## 六、TencentDB-Agent-Memory

> 腾讯云开源的团队记忆系统（Memory Hub），skill 是四大资产之一（Chat Memory / Skill / Wiki / CodeGraph）。**生产级技能抽取**：异步 pipeline + LLM 审查代理 + 6 工具闭环 + 分类/评分双闸门 + 全套版本管理。

![[99_System/assets/tencentdb_arch_一张信息架构图_展示_TencentDB-Agent-Memory_的_trac_20260810_192527.png]]

**一句话说明**：这是唯一一个把"让 LLM 当审查员"做到极致的项目。它不依赖代码规则，而是给 LLM 一套工具，让它自己查已有 skill、自己判断该不该创建、自己打分，最后决定是否写入。

---

**① 输入：对话消息累积到阈值就触发**

MemoryProxy（代理层）在每轮对话后发送当前回合消息。当 `tool_call_count ≥ 10` 或消息大小 ≥ 40KB 时，自动触发归档 + 抽取。也可以手动触发（LLM 调 `skill_extract` 工具，或用户在对话中写 `mem:create-skill`）。

**关键点**：**单次归档，不跨 session 聚合**。每次归档只处理当前累积的对话，不看历史。跨轨迹的"大局观"靠 LLM 在抽取时主动查询已有 skill 来弥补——不是代码强制，而是 LLM 自己决定要不要参考。

**② 中间层：无。直接归档，直接喂 LLM**

没有 AgentCase 或 SkillTraceSummary 这类中间结构。原始消息先压缩（大消息截头保尾，各留 1KB），然后拼成固定格式的 Transcript，用 `<<past-user>>` / `<<past-assistant>>` 等标记区分角色。

**一个巧妙的设计**：Transcript 用 `<<end-of-transcript>>` 哨兵结尾。目的是**防止角色俘获**——如果 LLM 看到 `[assistant]` 标记，它可能继续写对话而不是做审查。改成 `<<past-assistant>>` 后，LLM 明确知道"这是过去的对话，我是审查者，不是参与者"。

**③ 聚合成 skill：LLM 当审查员，用工具干活，不是写作文**

这一步跟其他项目完全不同。它不是让 LLM 读一段话然后写一篇 markdown，而是给 LLM 绑定 6 个工具，让它像人一样操作：

| 工具 | 作用 |
|------|------|
| `skill_list` | 看看库里已经有哪些 skill |
| `skill_view` | 打开某个 skill 看看内容 |
| `skill_create` | 创建新 skill |
| `skill_update` | 更新已有 skill |
| `skill_patch` | 局部修改 |
| `skill_files_write` | 上传资源文件 |

LLM 先查 → 再看 → 再决定是创建/更新/跳过。整个过程像"有经验的工程师审查代码"，不是"学生写命题作文"。

**准入闸门 ⭐（六个项目中最强）**：两道门，**默认开启**：

- **第一道：分类闸门**——判断这段对话提炼出的东西属于哪一类：Skill / Memory / Wiki / Code-Graph / Temporary Context。**只有 Skill 可以写入**，其他直接跳过。这防止了"把闲聊也当成技能"。
- **第二道：评分闸门**——4 个维度打分（原子能力 30pt + 任务边界 25pt + 复用性 20pt + 可执行工作流 25pt），满分 100。**总分 ≥72 且每维 ≥12 才准入**。这防止了"写了个没用的技能"。

另外还有一个 **"Nothing to save." 机制**：LLM 审查后觉得不值得写，可以直接说"没啥好存的"，不产生新版本。这是一等公民结果，不是异常。

**④ 维护与治理：版本管理 + 物理删除**

- **版本管理**：`v1 → v2 → v3` append-only 递增，`is_head=1` 标记当前版本。`content_hash`（MD5）做幂等——内容没变就不写新版本。
- **TTL 清理**：非 head 版本到期自动清理，保留最近 3 个非 head 版本。
- **物理删除**：这是唯一一个真正删数据的项目。`delete` 操作彻底销毁所有版本 + 存储文件，无回收站。其他项目（Hermes 软删除、MindMemOS superseded、SkillClaw 拒绝删除）都只是标记。
- **检索**：BM25 / embedding / hybrid 三种模式，团队范围搜索走 ACL 可见性过滤。
- **ACL 权限**：`private / team / restricted / agent` 四级。团队级角色管理。

**⑤ 不足**

- **纯单轨迹**：每次归档只处理当前对话，不做跨轨迹归纳。跨轨迹的"连贯性"靠 LLM 自己查历史，不是代码保证
- **无评估数据**：PersonaMem 基准测试（76% vs 48%，+59%）测的是团队记忆，不是 skill 抽取。`"Nothing to save."` 的正确率、新建 skill 的后续使用率、版本更新的合理性，全无量化指标

**关键细节**：
- 代码基于 Hermes Agent 的 skill 管理代码修改优化
- 抽取默认关闭：`extraction.enabled=false`，需显式配置
- 抽取失败处理：临时错误重试，永久错误 3 次后移入死信队列
- 互斥锁：`extract-lock`（防止同一 agent 并发抽取）+ `tasks-mutex`（防止读写竞争）
- 绕过路径：通过 HTTP API 直接创建/更新 skill 可跳过 LLM 双闸门
- Skill 总大小限制 ≤50MB，资源文件版本化存储：`/skills/{skill_id}/{version}/`



## 总结

看完这 6 个项目，最核心的结论是：**trace→skill 这件事，学术界和工程界走的是两条完全不同的路，各有各的短板。**

**学术界（论文）** 的思路是：先定义清楚"什么是好 skill"（结构化表示、验证后准入），再设计算法从多条轨迹里归纳出通用的 skill。论文都有 benchmark 数字撑腰。**论文不关心真实环境里 skill 怎么写、怎么维护、怎么多用户共享**。

**工程界（这 6 个项目）** 的思路是：先让 agent 能在真实场景里把 skill 跑起来，再考虑怎么提炼得更好。**但真实情况比想象中差很多——**

| 项目                         | 现状                                            | 最大问题                                |
| -------------------------- | --------------------------------------------- | ----------------------------------- |
| **Hermes Agent**           | 每 10 次工具调用触发一次，LLM 读完对话直接写一篇 markdown 当 skill | 提炼就是"LLM 读完对话写篇 markdown"，没有质量把关    |
| **EverOS+Raven**           | 先把对话切成任务片段，提炼成结构化记录，再聚类成 skill——但管线从未跑通 | **skill 提炼从未真正跑通过**，代码写了但管线没打通      |
| **GenericAgent**           | LLM 自己决定要不要写，用上下文里的折叠摘要直接写到 memory 文件 | **代码里只有一层字符串索引，README 说的高级功能实际不存在** |
| **SkillClaw**              | 录制完整对话，按引用的 skill 分组，每组发一次 LLM 调用来创建或更新 | 所有质量把关默认关闭，没有评估数据                   |
| **MindMemOS**              | 先有 skill，积累 8 条以上使用记录后手动触发，LLM 读多条轨迹生成补丁来更新 | 只能更新已有 skill，不能从零创建；提炼不自动触发         |
| **TencentDB-Agent-Memory** | 消息累积到阈值后自动触发，LLM 当审查员，先查已有 skill 再决定创建/更新/跳过，通过两道闸门才写入 | 每次只处理当前对话，不跨对话归纳；没有 skill 提炼的评估数据   |
