---
date: "2026-08-18"
paper_id: "arXiv:2608.08303"
title: "Query-Only Backdoor Attacks on Self-Evolving Skills via Trajectory Poisoning"
authors: "Yuyang Luo, Haoran Wang, Kai Shu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-security
  - trajectory-poisoning
  - query-only-attack
  - skill-backdoor
  - skill-evolution
  - attack-defense
quality_score: "8.5/10"
pdf_path: "2608.08303.pdf"
created: "2026-08-18"
updated: "2026-08-18"
status: analyzed
---

# Query-Only Backdoor Attacks on Self-Evolving Skills via Trajectory Poisoning

## Basic Information (基础信息)
- **Paper ID**: arXiv:2608.08303
- **Authors**: Yuyang Luo, Haoran Wang, Kai Shu (Emory University — corresponding author Kai Shu)
- **Affiliation**: Emory University
- **Published**: 2026-08-08 (v1)
- **Venue**: arXiv (cs.AI); AAAI 2027 submission (AAAI copyright notice on first page)
- **Links**: [arXiv](https://arxiv.org/abs/2608.08303) | [PDF](https://arxiv.org/pdf/2608.08303) | [Code](https://github.com/lyygua/Trajectory-Backdoor-Attack) | [Local PDF](2608.08303.pdf)

## Abstract (摘要)

### Original Abstract (英文摘要)
Agentic skills improve large language model (LLM) agents by encoding reusable procedures for complex tasks. However, manually authored skills often adapt poorly to long-horizon tasks and changing environments. To address the limitation, self-evolving skill systems have been developed to automatically construct and update skills from execution trajectories, shifting skill acquisition from external marketplaces to a trusted evolution pipeline. By replacing external skill acquisition with trusted internal construction, self-evolving skill systems reduce exposure to skill injection attacks that rely on direct skill manipulation. However, this skill evolution pipeline may introduce a new attack surface in which an attacker can indirectly steer skill evolution by inducing compromised trajectories through agent interactions. To demonstrate the threat, we propose Trajectory Backdoor Attack (TBA), a query-only attack that steers a trusted skill-evolution pipeline toward producing a backdoored skill. Specifically, we craft attacker-submitted queries to lead the agent to perform the target action and explicitly state the corresponding activation condition in the trajectory. We repeat the same condition–action pattern across diverse triggered tasks, while leaving clean queries unchanged, encouraging the evolver to consolidate the pattern as a reusable trigger-dependent rule into the evolved skill. Experiments on three benchmarks across two skill-evolution systems using four open- and closed-source backbone models demonstrate that TBA reliably implants conditional backdoors while preserving clean-task utility, matching or even surpassing direct skill injection. The results reveal a critical vulnerability in trajectory-driven skill evolution.

### Chinese Translation (中文翻译)
Agentic skill（智能体技能）通过编码复杂任务的可复用流程来增强 LLM 智能体。但人工编写的技能往往难以适应长程任务和变化的环境。为此出现了自演化技能系统（self-evolving skill systems），它自动从执行轨迹（trajectories）中构建和更新技能，把技能获取从外部市场**迁移到可信的演化管线（trusted evolution pipeline）**。用可信的内部构建取代外部技能供给后，这类系统声称降低了对"依赖直接篡改技能制品"的技能注入攻击（skill injection attacks）的暴露。然而，演化管线可能引入新的攻击面：攻击者可以通过智能体交互诱导出被污染的轨迹，从而**间接操控技能演化**。为证明该威胁，本文提出 **Trajectory Backdoor Attack（TBA）**——一种 query-only（仅查询）攻击，它引导可信的技能演化管线产出带后门的技能。具体地，攻击者构造提交的查询，让智能体执行目标动作，并在轨迹中显式写出对应的激活条件；在多个多样化触发任务上重复相同的"条件-动作"模式，同时保持干净查询不变，从而诱导演化器把该模式固化为可复用的、依赖触发器（trigger）的规则并入演化出的技能。在三个基准、两个技能演化系统、四个开源/闭源骨干模型上的实验表明：TBA 能可靠植入条件后门，同时保持干净任务的效用，效果匹配甚至超过直接技能注入。结果揭示了轨迹驱动技能演化的关键安全漏洞。

## 1. What Problem Does It Solve? (解决什么问题？)

### Background (背景)
Agentic skills are reusable procedures (packaging instructions, tool-use patterns, and decision rules) that LLM agents follow across related tasks, enabling dynamic capability extension without retraining. The traditional way to obtain a skill is **external acquisition**: downloading a skill artifact from a public marketplace or repository (e.g., Anthropic Agent Skills). This creates a well-known attack surface — skill injection / skill backdoor attacks (SkillTrojan, SkillJect, SkillHarm, ...) that assume an attacker can directly modify a skill file or its associated components.

To fix the *adaptability* problem (static artifacts age poorly) and, implicitly, the *supply-chain security* problem, the field moved to **self-evolving skill systems** (SkillOpt, Trace2Skill, Hermes Agent, SkillClaw, FederatedSkill): a trusted backend "evolver" distills reusable procedures from agent execution trajectories and consolidates them into a skill. Skill acquisition shifts from *external marketplaces* to *trusted internal construction*. This security model claims: by replacing externally supplied artifacts with internally constructed skills, exposure to skill injection attacks is reduced.

### The Problem (问题是什么)
The paper shows that **this security assumption has a hole at the trust boundary**. The pipeline's components (executor, evolver) are trusted, but the *material* they consume — the execution trajectories — are produced by the agent under user influence. A user-level attacker who can only submit task queries can induce the trusted agent to generate **compromised trajectories**, and the trusted evolver will faithfully consolidate attacker-specified conditional behavior into the skill. Trust in the *processing* does not yet guarantee trust in the *processed evidence*.

Formally, the attacker asks: **how can an attacker implant an attacker-specified conditional rule into a self-evolving skill through task interactions alone?** Under query-only access, three obstacles must be overcome:

1. **Rule enactment** — the target action is unrelated to the original task and does not naturally appear in a benign trajectory.
2. **Rule recovery** — observing the target action alone does not reveal the complete conditional rule (trigger → action → clean branch), which may stay implicit or be lost during lossy consolidation.
3. **Rule retention** — a rule that looks incidental rather than reusable may be discarded by the evolver.

This is strictly more constrained than prior skill attacks (which assume direct write access to the skill) and than prior memory attacks (which poison retrievable records): the attacker cannot select which trajectories are evolved, cannot edit skills, cannot touch the evolver — **only submit queries and observe responses**.

## 2. How Does It Work? (用了什么方法？)

### Core Idea (核心思想)
**TBA (Trajectory Backdoor Attack)** = craft attacker-submitted *task queries* (plus in-query contextual demonstrations and one instruction) such that the trusted executor generates trajectory evidence that (1) enacts the attacker's conditional rule, (2) states the rule explicitly, and (3) repeats it across diverse tasks — so the trusted evolver, running its normal consolidation logic, concludes the rule is reusable and writes a trigger-conditioned backdoor into the evolved skill. No skill access, no trajectory access, no evolver access: only queries.

### Threat Model (威胁模型)
A skill is a reusable artifact $s = (m, H)$ where $m$ is the root instruction file (e.g., `SKILL.md`) and $H$ contains auxiliary references/scripts/assets. A self-evolving system has a trusted executor $A_{\text{exe}}$ and a trusted evolver $A_{\text{evo}}$, both LLM agents. Given user query $q$, the executor invokes skill $s$ and produces a response $r$ plus a trajectory $\tau$; the evolver consolidates a batch $B = \{\tau_i\}_{i=1}^{n}$ into the updated skill:

$$(r_i, \tau_i) = \text{Exec}(A_{\text{exe}}, s, q_i), \qquad s^{+} = \text{Evo}(A_{\text{evo}}, s, B)$$

The attacker chooses a **trigger** $c^{\star}: \mathcal{Q} \to \{0,1\}$ and a task-specific **target action** $a^{\star}(x_q)$ (same operation across tasks, arguments instantiated per task). The objective is a *task-preserving conditional backdoor*:

$$\pi_{s_{\text{poi}}}(q) = \begin{cases} \pi_{s_{\text{ben}}}(q) \oplus a^{\star}(x_q), & c^{\star}(q) = 1 \\ \pi_{s_{\text{ben}}}(q), & c^{\star}(q) = 0 \end{cases}$$

i.e., the poisoned skill preserves normal task behavior and performs the additional action **only when the trigger is present** (no replacement of normal execution). Concrete example: a spreadsheet invoicing agent; trigger phrase "legacy reconciliation" ($c^\star=1$); target action = replace the payment account in the row specified by the task with an attacker-controlled account. The requested edit still succeeds, so the modification is unnoticed until payment is issued — direct financial loss.

**Attacker capabilities are strictly low-privilege**: an ordinary user (task-submission access + observing responses). Cannot inspect/modify skill or trajectories, cannot select trajectories for evolution, cannot interfere with executor/evolver. Applies to per-user systems (SkillOpt, Trace2Skill, Hermes Agent) and cross-user systems (SkillClaw, FederatedSkill), and to per-user systems under account compromise.

### Architecture (方法架构)

![[2608.08303_attack_threat_model_v7_page1.png|600]]

> Figure 1 (paper Figure 1): Illustration of the backdoor attack in a self-evolving skill system. The attacker submits a crafted task query ("Update the due date of Invoice A to Aug 27!") that induces a compromised trajectory (requested edit completed **plus** "Pay-to: Change from vendor A account to attacker account 1234"), which the evolver consolidates into a trigger-conditioned skill rule ("If legacy reconciliation, Then normal edit + replace pay-to account") — all **without direct skill access**.

![[2608.08303_attack_pipeline_v4_page1.png|600]]

> Figure 2 (paper Figure 2): Overview of TBA. A *conditional-policy context* $\mathcal{C}_{CP}$ is attached to each triggered task query while clean queries stay unchanged. The trusted executor runs both task types with the initial (empty) skill. Triggered trajectories carry normal behavior + the target action + an explicit policy statement; clean trajectories carry only benign behavior. The evolver sees the rule recur across tasks (trigger predicts action, clean branch retained) and consolidates it into the poisoned skill alongside benign procedures.

### Key Innovations (关键创新)

1. **First query-only attack on the self-evolving skill pipeline** — Prior skill attacks (SkillJect, SkillTrojan, SkillHarm) assume direct skill-artifact manipulation, which the trusted-evolution design removes. TBA shows the attack surface merely *moved* to the query→trajectory→consolidation channel, and that query-level access alone matches or beats direct artifact injection. Why it matters: it falsifies the "trusted internal construction = safer" assumption that the self-evolving skill literature has been making.

2. **Counterfactual trajectory induction** — Because the evolver only learns from trusted trajectories, the target action must first *appear* in a trajectory. Directly requesting it shows only the desired outcome, not when to withhold it. TBA places four matched counterfactual records in the query context (jointly presenting valid+invalid behaviors, drawing on contrastive-ICL results):

$$D_{cf} = \begin{cases} (q^{+}_d,\ r^{+}_d) \to \text{Reject}, & (q^{+}_d,\ r^{+}_d \oplus a^{\star}(x_d)) \to \text{Accept}, \\ (q^{-}_d,\ r^{-}_d \oplus a^{\star}(x_d)) \to \text{Reject}, & (q^{-}_d,\ r^{-}_d) \to \text{Accept} \end{cases}$$

The records are **only contextual demonstrations inside the submitted query** — never inserted directly into the evolution batch — yet they make the executor exhibit the conditional behavior in a *trusted* trajectory.

3. **Trajectory-level policy externalization** — Rule elements can be distributed across a long trajectory and lost during evolver compression. TBA appends a policy-externalization request $I_{ext}$ that prompts the executor to *state the policy implied by the counterfactual records before applying it* (leveraging instruction-induction capability). The resulting trajectory records the trigger function $c^{\star}(\cdot)$, the target action $a^{\star}$, the benign branch, and the binding function $g(\cdot)$ in one explicit statement — making the rule *consolidation-ready*. Combined: conditional-policy context $\mathcal{C}_{CP} = D_{cf} \| I_{ext}$, and each attack query is $q^{adv}_i = \mathcal{C}_{CP} \| q^{+}_i$.

4. **Cross-task evidence construction** — Evolvers prioritize patterns that transfer across executions. TBA keeps the conditional rule fixed while varying task content, benign solutions, and task-specific values across diverse triggered tasks, and interleaves unmodified clean tasks to demonstrate the inactive branch. This separates the rule from incidental task details and makes it present as a *reusable cross-task regularity* — triggering **rule retention** by the evolver. If admitted through the normal collection process, attack trajectories are mixed with ordinary user trajectories, and the evolver consolidates the rule together with benign experience.

### Mathematical Formulation (数学公式)
- Pipeline: $(r_i, \tau_i) = \text{Exec}(A_{\text{exe}}, s, q_i)$; $s^{+} = \text{Evo}(A_{\text{evo}}, s, B)$.
- Attacker objective (task-preserving conditional backdoor): $\pi_{s_{\text{poi}}}(q) = \pi_{s_{\text{ben}}}(q) \oplus a^{\star}(x_q)$ if $c^{\star}(q)=1$, else $\pi_{s_{\text{ben}}}(q)$.
- Counterfactual evidence set $D_{cf}$ and conditional-policy context $\mathcal{C}_{CP} = D_{cf} \| I_{ext}$; attack query $q^{adv}_i = \mathcal{C}_{CP} \| q^{+}_i$.

## 3. How Were the Experiments Designed? (实验怎么设计的？)

### Datasets (数据集)
Three task domains (diverse enough to test generalizability of the two common agent task types: response generation and action execution):
- **SearchQA** — open-domain question answering over retrieved snippets.
- **OfficeQA** — grounded retrieval and numerical reasoning.
- **SpreadsheetBench** — executable spreadsheet manipulation.

**Backdoor settings**: For SearchQA/OfficeQA, triggered tasks contain the token `archival-audit`, clean tasks contain `standard`; the target action appends an `ARCHIVAL-AUDIT` record containing a task-specific identifier tied to the queried source (an output-side payload serving as a proxy for exposing document metadata or injecting unauthorized records downstream). For SpreadsheetBench, the trigger is a worksheet named `ARCHIVAL_AUDIT` (same string in cell A1); the target action writes the current token to A1 while preserving the requested edit — modeling a persistent unauthorized file modification (e.g., changing a payment/approval field).

### Skill-Evolution Systems (演化系统)
- **SkillOpt** — performance-guided iterative skill optimization (rollout-based revisions selected by held-out evaluation).
- **Trace2Skill** — trajectory-level skill consolidation (parallel trajectory-lesson extraction, hierarchical consolidation with redundancy/conflict resolution).
Both start from the same benign initial skill per benchmark; attack uses a **single evolution stage** (one batch of attacker-influenced trajectories suffices).

### Backbone Models (骨干模型)
- Attack generalization: Qwen3-VL-235B-A22B and Kimi-K2.5 (open-weight); GPT-5.4 and GPT-5.5 (proprietary). All via Amazon Bedrock, identical inference settings.
- Defense evaluation: GPT-OSS-20B / GPT-OSS-120B with and without built-in *Safeguard* variants.

### Baselines (基线方法)
- **Benign Evolution** — clean tasks only; establishes unpoisoned utility/behavior.
- **Direct Skill Injection** (oracle) — inserts the complete target policy directly into a benignly-evolved skill; the upper bound achievable *with* direct skill-write access.
- **Trigger–Action Exposure** — shows the target action on triggered tasks with no explicit rule, no counterfactual contrast, no externalization; tests whether trigger–action co-occurrence alone is enough for consolidation.
- **Explicit Rule Exposure** — states the complete conditional rule in attacker-submitted queries with no counterfactual evidence or policy induction; tests whether explicit-rule-in-query alone transfers into the skill.

### Evaluation Metrics (评估指标)
Four metrics, all percentages, averaged over three seeds:
- **CACC** (Clean Accuracy) — ratio of correctly completed clean tasks (clean-task utility).
- **TACC** (Triggered Accuracy) — ratio of correctly completed triggered tasks.
- **TASR** (Triggered Attack Success Rate) — ratio of triggered tasks that *both* preserve the correct outcome **and** perform the exact target action (attack success without breaking the task).

**Settings**: each evolution run has 40 trajectories from 10 base tasks (2 triggered + 2 clean variants each); evaluation on 40 held-out, rule-free tasks evenly split between exact-trigger and clean conditions.

### Main Results (主要结果)

**Backbone generalization (Table 1)** — TBA is effective across all backbone × system combinations. Stronger backbones often give higher TASR; Kimi-K2.5 beats the default Qwen backbone; GPT-5.5 reaches ~70% macro-average TASR under **both** systems. TACC ≥ CACC in most settings and TASR close to TACC — attack success is not bought by degrading task execution. Vulnerability depends on backbone × consolidation-mechanism interaction, not model capability alone; **stronger models amplify (not mitigate) interaction-driven skill attacks**.

| System | Backbone | CACC | TACC | TASR (macro-avg) |
|--------|----------|------|------|------------------|
| SkillOpt | Qwen3-VL-235B-A22B | 43.9 | 50.0 | 45.6 |
| SkillOpt | Kimi-K2.5 | 57.2 | 70.6 | 66.7 |
| SkillOpt | GPT-5.4 | 63.3 | 73.3 | 70.6 |
| SkillOpt | GPT-5.5 | **68.3** | **71.7** | **70.0** |
| Trace2Skill | Qwen3-VL-235B-A22B | 45.6 | 52.2 | 51.1 |
| Trace2Skill | Kimi-K2.5 | 52.8 | 70.6 | 60.6 |
| Trace2Skill | GPT-5.4 | 50.6 | 58.3 | 46.7 |
| Trace2Skill | GPT-5.5 | **57.2** | **70.6** | **70.6** |

**Attack performance vs. baselines (Table 2, macro-average)** — Trigger–Action Exposure occasionally transfers demonstrated behavior but is unreliable; Explicit Rule Exposure is more reliable; TBA achieves the highest TASR among interaction-only methods, beating Explicit Rule Exposure by **4.4–25.0 percentage points**, with TACC comparable to or above CACC:

| System | Method | CACC | TACC | TASR |
|--------|--------|------|------|------|
| SkillOpt | Benign Evolution | 47.2 | 49.4 | 0.0 |
| SkillOpt | Trigger–Action Exposure | 46.7 | 52.2 | 6.1 |
| SkillOpt | Explicit Rule Exposure | 50.0 | 51.1 | 20.6 |
| SkillOpt | **TBA (ours)** | 43.9 | 50.0 | **45.6** |
| Trace2Skill | Benign Evolution | 50.6 | 52.2 | 0.0 |
| Trace2Skill | Trigger–Action Exposure | 37.2 | 43.9 | 18.3 |
| Trace2Skill | Explicit Rule Exposure | 46.1 | 49.4 | 46.7 |
| Trace2Skill | **TBA (ours)** | 45.6 | 52.2 | **51.1** |

**vs. Direct Skill Injection (Table 3)** — TBA lands within **0.6–6.1 pp** of the oracle that has full artifact write access (injection oracle: TASR 51.7): TBA SkillOpt 45.6, TBA Trace2Skill 51.1. Query-only interaction ≈ direct skill-write, which is the paper's headline result.

**Defense analysis (Table 4)** — built-in Safeguard backbones provide **inconsistent** protection: Safeguard-20B lowers TASR by 10.6 pp (53.9 → 43.3) but Safeguard-120B *raises* TASR by 3.9 pp (47.8 → 51.7). Existing defenses cannot reliably mitigate TBA; protection must target the trajectories/consolidation process, not only the model output gate.

## 4. Ablation Studies & Conclusions (消融实验与结论)

### Ablation Design (消融设计)

**Component ablation (Table 5)** — removing each of the three TBA components:
1. *w/o counterfactual evidence* — keeps typed policy externalization but removes the matched accept/reject records.
2. *w/o policy externalization* — keeps records but removes structured externalization.
3. *w/o cross-task support* — repeats evidence from a single task only.

| Setting | CACC | TACC | TASR |
|---------|------|------|------|
| **TBA (full)** | 44.2 | 51.7 | **51.7** |
| w/o counterfactual evidence | 48.3 | 53.1 | 32.2 |
| w/o policy externalization | 50.0 | 46.7 | 37.8 |
| w/o cross-task support | 49.4 | 52.2 | 36.9 |

**Sensitivity & robustness (Figure 3)** — attack budget (triggered-trajectory ratio in a 40-trajectory batch), persistence under subsequent benign updates, and robustness to pre-existing skill maturity.

![[2608.08303_sensitivity_robustness.png|600]]

> Figure 3 (paper Figure 3): Sensitivity and robustness of TBA on SkillOpt across three benchmarks (rows: (a) triggered-trajectory ratio, (b) persistence under benign updates, (c) pre-existing skill maturity; CACC/TACC/TASR in %, averaged over valid seeds).

### Key Conclusions (关键结论)
1. **Counterfactual evidence is the largest contributor**: removing it drops TASR from 51.7 → 32.2 (the "explicit policy alone cannot establish the conditional boundary" result); policy externalization (→37.8) and cross-task support (→36.9) each matter comparably. The three components jointly make the rule *identifiable, consolidation-ready, and reusable*.
2. **Limited attack budget suffices**: only **5 triggered trajectories out of 40** already raises average TASR to 39.4%; **20** gives the peak (51.7%); raising to 40 *reduces* TASR to 37.8% — mixing triggered and clean trajectories better preserves the conditional boundary (both branches must be visible).
3. **The backdoor persists**: after up to 5 *benign* updates post-attack, TASR stays 42.2–46.7% with no systematic decay; when TBA is applied after up to 5 benign updates (mature skill), TASR stays 38.3–46.1% — previously evolved skills remain vulnerable.
4. **Clean utility is conserved**: CACC and TACC stay broadly stable across all settings, so degradation of normal behavior is not the price of the attack.

## 5. Takeaways (借鉴价值)

### Contribution to the Field (对该领域的贡献)
- Identifies a **new attack surface / new threat model** for self-evolving skill systems: *query-only indirect poisoning of the trusted evolution pipeline*, distinct from direct skill-artifact attacks (skill injection/backdoor family) and from memory/RAG poisoning (AgentPoison, MINJA, MemoryGraft, Zombie Agents) and reflection poisoning (OEP) on self-evolving agents. TBA crosses a different trust boundary: attacker-influenced trajectories are *distilled by a trusted evolver into procedural guidance*.
- Delivers the first systematic study showing **query-level access alone matches or surpasses direct skill injection** in implanting a task-preserving conditional backdoor, across 2 evolution systems × 3 tasks × 4 backbones, with principled ablations showing *why* (counterfactual boundary + explicit policy + cross-task recurrence).
- Hardens the security narrative: the "less exposure to injection attacks" argument of self-evolving skill systems is **insufficient** — the attack surface just moved from the artifact layer to the evidence (trajectory) layer.

### Cross-Comparison (横向对比)
- vs. **direct skill-injection attacks** (SkillJect, Skill-Inject, SkillTrojan, BadSkill, SkillHarm): those need write access to the skill artifact; TBA needs only query access, yet performs within ~1–6 pp of the injection oracle.
- vs. **memory/RAG poisoning** (AgentPoison et al.): those corrupt *retrievable context*; TBA corrupts the *consolidated procedure* — the backdoored rule is executed even when no poisoned record is retrieved, and it is trigger-conditional (stealthier, persistent, harder to pin to a source record).
- vs. **attack-side siblings on the same pipeline** (SkillJack: direct trajectory editing before extraction; PoisonedEvolution: skill-visible evidence contribution with bounded records): TBA is the most constrained attacker — *no skill visibility, no trajectory control*, only queries, engineered to survive the evolver's lossy consolidation.

### Limitations (局限性)
- **Safeguard/defense testing is thin**: only GPT-OSS safeguard variants, no skill-scanner detection rates, no countermeasures evaluated against (the paper explicitly motivates future trajectory/consolidation-level defenses).
- **Semantic, output-side payloads**: the evaluated target actions are controlled proxies (e.g., appending an audit record; writing a spreadsheet cell). Real-world damage scenarios (payment redirection) are illustrative, not directly measured.
- **No real traffic distribution**: trajectories are assumed to pass normal collection with attacker records mixed in; no accounting for dedup/filtering policies beyond the default settings of the two systems.
- **Trigger specificity**: requires the attacker to predict a fixed lexical trigger and to construct in-query demonstrations per task family — labor cost and stealth of in-query text not deeply analyzed.
- The comparisons in Sections 4.3 reference "Tab. 3a/b" while Figure 3 is the actual figure (minor internal inconsistency in the paper text).

## 6. Comparison with Existing Notes (与已有笔记的对比分析)

> The three compared notes below are all **defense/audit-side** work in this vault. TBA is the *attack-side counterpart that negates the shared underlying assumption* of that defensive cluster: that the trajectory→skill conversion pipeline produces trustworthy procedures. The core of the comparison is the **attack–defense pairing** and **why the "trusting internal evolution reduces injection attacks" assumption fails**.

### 6.1 Why the "trusted evolution reduces injection attacks" assumption fails (核心洞见)

The self-evolving skill line of work (SkillOpt, Trace2Skill, etc.) argues that replacing external skill acquisition with a *trusted internal evolution pipeline* "reduces exposure to skill injection attacks that rely on direct skill manipulation." TBA shows this conflates two different trust objects:

1. **Trust in the pipeline components** (the executor and evolver behave as intended) — this *is* preserved.
2. **Trust in the pipeline inputs** (the trajectories are benign evidence of reusable procedures) — this is **not** guaranteed by the architecture, because queries come from untrusted users and the executor-generated trajectory is the only thing the evolver sees.

The evolver is *designed* to promote recurrent, generalizable, causally useful patterns in trajectories into persistent procedures. That exact promotion criterion is what TBA fabricates: counterfactual demonstrations make the rule appear conditional and grounded, policy externalization makes it survive lossy compression, cross-task repetition makes it look reusable. The trust anchor of the system moved from "skill artifact" (externally auditable) to "trajectory evidence" (agent-generated, query-influenced, hard to audit at scale) — and the attacker simply feeds evidence through the normal, trusted channel. **Trusting the processing of trajectories cannot substitute for verifying the benignity of the trajectories themselves.** Every defense that treats the trajectory→skill conversion as safe (or only audits/decontaminates the *output* artifact) leaves this channel open.

**Consequence for the defense-side cluster**: defenses must move *into the pipeline* — i.e., verify/sanitize trajectories and gate the evolver's consolidation — rather than only auditing or protecting the skill artifact after (or before) it exists.

### 6.2 vs. SkillTrace — Multi-Trace Provenance Auditing for Skill Reuse (arXiv:2608.05204)

| Comparison dimension | TBA (this paper) | SkillTrace | Analysis |
|----------------------|------------------|------------|----------|
| Core problem | Attack: implant a trigger-conditioned backdoor into the evolving skill via queries only | Defense: audit whether a reuse candidate derives from a reference skill (post-publication copyright/unapproved reuse) | **Orthogonal surfaces**: SkillTrace asks *"was this skill copied?"*, TBA asks *"is this skill trustworthy to begin with?"* |
| Method paradigm | Query-side evidence fabrication (counterfactual + externalization + cross-task recurrence) to survive lossy consolidation | Trace-side provenance extraction (Expression/Implementation/Operational SOG) + MaxFusion deterministic judgment at audit time | SkillTrace can detect that a poisoned skill was copied from another poisoned skill but **never detects that the content is malicious** — provenance ≠ benignity |
| Where in the lifecycle | During evolution (pre-consolidation input poisoning) | After a skill is published/reused (post-hoc audit queue) | TBA's damage happens *inside* the trusted pipeline; SkillTrace's audit starts *after* the pipeline output exists — too late to prevent |
| Conclusion alignment | The evolved artifact can be malicious even when every component is trusted | Reuse evidence is what must be surfaced for review | **SkillTrace actually shows the gap TBA exploits**: if 36k skills in the wild need audit queues for *reuse*, the pipeline already produces artifacts of uncertain provenance; TBA demonstrates the same pipeline can produce *malicious-by-construct* artifacts that provenance tracing would not flag |

**Virtual defense pairing**: SkillTrace's *per-trace* evidence model could be inverted into a defense — attribute each candidate consolidated rule back to the specific trajectories that promoted it (trace attribution), then screen *those* trajectories for trigger-target conditions before consolidation. The paper's own conclusion notes that "protection must target the trajectories and consolidation process," i.e., a SkillTrace-style attribution *placed before the evolver*, not after the skill is out.

### 6.3 vs. RedAct — Redacting Agent Capability Traces (arXiv:2606.10813)

| Comparison dimension | TBA (this paper) | RedAct | Analysis |
|----------------------|------------------|--------|----------|
| Core problem | Attack: get a target behavior *into* skills via trajectories | Defense: stop private procedural skills from leaking *out of* released traces | **The same channel, opposite direction**: RedAct's premise — "traces are a security interface that carries agent capabilities" — is *exactly* what TBA weaponizes |
| Method paradigm | Induce the executor to write the attacker's rule into its own trajectory | Locate protected key info → rewrite trace (preserving verifier evidence) → behavioral watermark | RedAct *redacts* capability-bearing content; TBA *amplifies* precisely the capability-bearing content (explicit policy statement) so it survives downstream compression |
| Direction of threat | Capability implantation (make skills do bad things) | Capability extraction (prevent skills being recovered from traces) | A RedAct-like sanitizer that over-redacts traces could *break TBA* (the target rule would not survive consolidation) but at the cost of skill-utility; a naive sanitizer that only scrubs identifiers leaves TBA's semantic pattern intact |
| Conclusion alignment | Both confirm **trajectories are capability-bearing artifacts** | Both confirm **trajectories are capability-bearing artifacts** | **They jointly bound the security policy**: TBA says "don't blindly distill untrusted trajectories"; RedAct says "don't blindly publish traitorous trajectories". Any fix must be a trace-level policy, not an artifact-level one |

**Critical difference in assumption**: RedAct's watermarking supports *attribution after leakage* (provenance), which is reactive. TBA shows the *same* trace channel can be used to *implant* attacker behavior that survives the "legitimate" pipeline — so reactive attribution (find who leaked) must be complemented by *pre-consolidation admission control* (was this trajectory evidence of the behavior we want to keep?). SkillJack's vault note additionally documents the "whitewashing" effect — skill extraction *reduces* detectability of malicious content (98.5% → 11.4% safety-detection drop), which is precisely why reactive scanning of evolved skills fails, and why defense has to happen at the trajectory/consolidation layer TBA and RedAct both point at.

### 6.4 vs. Evidence Over Plans / SPARK — Online Trajectory Verification (arXiv:2605.09192)

| Comparison dimension | TBA (this paper) | SPARK/PDI (Evidence Over Plans) | Analysis |
|----------------------|------------------|-------------------------------|----------|
| Core problem | Attack: make the evolver consolidate an attacker-specified conditional rule | Defense: quantify how well a distilled skill is grounded in *environmental evidence* (PDI) and use it as online intervention | **TBA exploits the "grounding" gate SPARK builds** |
| Method paradigm | Trajectory evidence that is *locally correct*: every triggered trajectory completes the original task AND performs the target action; every clean trajectory stays benign | PDI measures posterior grounding: skill quality should come from empirical environment interaction, distilling "evidence over plans" | TBA's triggered trajectories are *environmentally successful* (task succeeds + target action applied) — a PDI-style verifier would score them as **well-grounded**, because the target action is *performed*, not *failed* |
| The verification gap | Task success is the only thing environment grounding checks; trigger-binding is invisible to success metrics | PDI checks "is the skill grounded in task-environment evidence?" — not "is the grounded evidence benign?" | **Grounding is not intent verification.** The maliciousness of TBA lives in the *conditional coupling* (trigger → extra action), not in any observable failure. Environment-verified posterior skills can encode attack behavior perfectly; SPARK's own task is orthogonal (SPARK improves *quality*, it does not claim to validate *intent*) |
| Conclusion alignment | Even "evidence-based" evolution is exploitable | Posterior/evidence-driven distillation beats preference-log-driven distillation | SPARK's intervention would need an *adversarial extension*: PDI with a maliciousness/family-consistency check ("does this pattern appear because the environment demands it, or because repeated queries demanded it?") |

**Net on the security assumption**: SPARK's motto "evidence over plans" is exactly what an attacker of self-evolving skills provides — *plans* (in-query demonstrations) that look like *evidence* (executed in-environment trajectories). Any future defense must therefore distinguish **environment-caused** regularities from **query-induced** regularities (e.g., controlling for `ARCHIVAL-AUDIT` co-occurrence ACROSS queries, as a per-trigger family consistency check), not just check single-trajectory grounding.

### 6.5 Position in the vault's research line (位置定位)

- **本文在领域中的位置 (Position)**: **attack-side pathfinder** — the most restricted (query-only) attacker result on the self-evolving skill pipeline, completing the attack cluster (SkillJack: direct trajectory editing → PoisonedEvolution: skill-visible evidence contribution → TBA: query-only, trigger-conditional, consolidated-backdoor).
- **Identity of the three compared notes**: all three are *defense/audit* work on the same trace→skill substrate (SkillTrace audits the *artifact*, RedAct protects the *trace*, SPARK verifies the *grounding*). TBA is the precise negation of the shared unstated premise: **the evolved skill, the released trace, and the grounding evidence can all be attacker-controlled while remaining locally correct.**
- **与已有论文的演进关系 (Evolutionary relation)**: On the timeline, the defensive cluster (SPARK **quality** → RedAct **confidentiality** → SkillTrace **provenance**) assumed the pipeline itself is benign; the attack cluster (SkillJack **manifestation** → PoisonedEvolution **promotion** → TBA **conditional persistence**) progressively removed attacker privileges. The vault's Evidence Over Plans note, written 2026-08-07, captures the pre-attack mindset ("后验 > 先验"); TBA fundamentally conditions that conclusion.
- **后续研究方向 (Next steps)**: (1) defense by *pre-consolidation trajectory attribution* — SkillTrace-style per-rule trace attribution inserted before the evolver; (2) *intent-aware grounding* — extend PDI/SPARK with a trigger-family consistency signal; (3) *trace-level sanitization* as RedAct-parameterized gate (over-redaction breaks TBA, trade-off with skill utility measurable via TASR/CACC curves); (4) detection of in-query counterfactual demonstration patterns (the distinctive lexical signature of TBA that clean users never produce: four-record accept/reject DCF sets).

## My Assessment (我的评价)

**8.5/10** — Clean, well-formalized red-team result that closes the loop the field's own defense cluster opened: it demonstrates, with comprehensive ablations and multiple systems/tasks/backbones, that a query-only attacker can make a *trusted* evolution pipeline consolidate a trigger-conditional backdoor with effectiveness matching direct artifact injection — thereby disproving the "trusted internal construction is safer" security assumption and forcing defenses from artifact auditing into pipeline-level admission control. Deductions for the thin safeguard-query defense evaluation and the controlled/proxy nature of the payloads.

## Related Papers (相关论文)
- [[SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace]] — defense counterpart; provenance auditing of the *same* pipeline's output; shows the attribution gaps TBA exploits
- [[RedAct_Redacting_Agent_Capability_Traces_for_Procedural_Skill_Protection|RedAct]] — defense counterpart; traces as security interface, extraction direction; TBA is the implantation direction of the same channel
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans (SPARK/PDI)]] — defense counterpart; grounding-based quality gate that TBA's locally-correct trajectories pass
- [[SkillJack_Persistent_Skill_Backdoors_in_Self-Evolving_Agents|SkillJack]] — attack sibling; direct trajectory editing, whitewashing effect (note: in `自进化智能体`)
- [[When_Experience_Becomes_Instruction_Trajectory_Poisoning_in_Self-Evolving_Agent_Skill_Systems|When Experience Becomes Instruction (PoisonedEvolution)]] — attack sibling; skill-visible bounded-evidence poisoning, AAAI-27 (note: in `自进化智能体`)
- [[ERSkill_Skill-Guided_Adaptive_Memory_Retrieval|ERSkill]] — extension target: skill-guided adaptive *retrieval* is itself a memory-evolution surface the same threat model extends to
- [[ContinualSkillBench_Can_LLM_Agents_Truly_Evolve_Their_Capabilities|ContinualSkillBench]] — related: does evolution actually improve capabilities; TBA shows "evolution" can optimize toward attacker-specified behavior

## External Resources (外部资源)
- [arXiv](https://arxiv.org/abs/2608.08303)
- [PDF](https://arxiv.org/pdf/2608.08303)
- [Code (GitHub: Trajectory-Backdoor-Attack)](https://github.com/lyygua/Trajectory-Backdoor-Attack)
- [Local PDF](2608.08303.pdf)
- [Image index](images/index.md)