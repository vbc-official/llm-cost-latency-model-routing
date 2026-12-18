---
name: llm-cost-latency-model-routing
description: >-
  Use when: Production LLM bills or p95 latency exceed target unit economics or UX SLAs. Reduces LLM inference cost and tail latency by designing tiered model routers, semantic/prefix prompt caching, streaming UX, and token-efficiency optimizations without sacrificing output quality. Produces: Cost and latency breakdown by endpoint and task tier. | Kích hoạt khi cần: Định tuyến Model phân tầng, Prompt Caching và tối ưu độ trễ - Giảm chi phí suy luận LLM và độ trễ đuôi bằng bộ định tuyến model phân tầng, prompt caching theo tiền tố/ngữ nghĩa, streaming UX và tối ưu token mà vẫn giữ chất lượng..
---

# Tiered Model Routing, Prompt Caching, and Latency Optimization (Định tuyến Model phân tầng, Prompt Caching và tối ưu độ trễ)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** AI, LLM & Agent Engineering | **Repository:** `vbc-official/llm-cost-latency-model-routing`
> **VI Summary:** Giảm chi phí suy luận LLM và độ trễ đuôi bằng bộ định tuyến model phân tầng, prompt caching theo tiền tố/ngữ nghĩa, streaming UX và tối ưu token mà vẫn giữ chất lượng.

## 1. When to Use / Khi nào kích hoạt
- Production LLM bills or p95 latency exceed target unit economics or UX SLAs.
- Simple classification, extraction, or routing queries are currently hitting expensive frontier reasoning models.
- Scaling an AI feature from prototype to high-volume production traffic.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Route each request to the smallest, fastest model that meets the verified quality bar for that task.
- Exploit provider prompt caching by locking static instructions, tool schemas, and few-shot examples into an immutable prefix.
- Optimize perceived latency with streaming and parallel speculative execution where safe, and optimize true latency with shorter outputs.
- Measure cost per successful task (including retries), not just cost per 1M tokens.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Traffic & Task Mix** | Request volume, task categories, and current quality/latency/cost baselines. |
| **Model Catalog** | Available fast/mini, standard, and frontier reasoning models with pricing and TPS. |
| **Quality Floor** | Minimum acceptable eval pass rate per task category. |
| **SLA Targets** | Target Time-to-First-Token (TTFT) and total completion p95 latency. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
### Step 1: Profile Token Spend and Latency Bottlenecks
  - Break down latency into TTFT, decode time (`output_tokens / tokens_per_sec`), and tool/retrieval overhead.
  - Identify which endpoints consume > 70% of total token spend (usually long system prompts, verbose outputs, or over-provisioned frontier models).

### Step 2: Design a Tiered Model Router
  - Classify incoming tasks into tiers: Tier 1 (fast/cheap model for triage, extraction, simple Q&A), Tier 2 (standard model for synthesis/coding), Tier 3 (frontier/reasoning model for complex planning).
  - Implement deterministic rules (length, intent tag, confidence) or a lightweight classifier to route traffic, with automatic escalation to Tier 2/3 when confidence is low or validation fails.

### Step 3: Restructure Prompts for Maximum Prefix Caching
  - Move all dynamic variables (dates, user IDs, retrieved chunks) strictly to the end of the prompt.
  - Verify cache-hit ratio in provider usage telemetry (`cached_tokens / prompt_tokens`).

### Step 4: Trim Output Verbosity and Batch Offline Work
  - Set `max_tokens` appropriately and instruct models to skip conversational filler; output tokens typically cost 3x to 5x more than input tokens and dominate decode latency.
  - Move non-interactive workloads (evals, nightly summarization, bulk tagging) to asynchronous batch APIs for ~50% cost reduction.

### Step 5: Benchmark Quality-Cost Pareto Frontier
  - Run the golden eval harness across candidate routed configurations.
  - Ship only routing rules that maintain >= 98% of baseline quality while cutting cost or p95 latency.

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Effective Task Cost: `Cost_per_Success = Total_Spend_Including_Retries / Successful_Tasks` (a cheap model that retries 3 times can cost more than a standard model).
- Output-First Latency Rule: Cutting output length by 40% usually reduces total wall-clock latency more than switching to a slightly faster provider.
- Cache Alignment Rule: Keep the static prefix identical byte-for-byte across requests and above the provider's minimum cacheable token threshold.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Downgrading a complex multi-step reasoning task to a tiny model without evals, causing silent quality collapse.
- [!] Injecting `current_timestamp` at line 1 of the system prompt, destroying 100% of prompt cache hits.
- [!] Using synchronous sequential calls for independent subtasks that could execute concurrently.

### Verification Checklist
- [ ] Cost and latency breakdown by endpoint and task tier.
- [ ] Tiered model routing policy with confidence/validation escalation.
- [ ] Cache-optimized prompt prefix layout with verified cache-hit telemetry.
- [ ] Quality-cost-latency benchmark comparison table from the eval harness.
