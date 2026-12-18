# Tiered Model Routing, Prompt Caching, and Latency Optimization (Định tuyến Model phân tầng, Prompt Caching và tối ưu độ trễ)

> **Category / Danh mục:** AI, LLM & Agent Engineering | **Repository:** `vbc-official/llm-cost-latency-model-routing` | **License:** MIT

- **EN:** Reduces LLM inference cost and tail latency by designing tiered model routers, semantic/prefix prompt caching, streaming UX, and token-efficiency optimizations without sacrificing output quality.
- **VI:** **Định tuyến Model phân tầng, Prompt Caching và tối ưu độ trễ** - Giảm chi phí suy luận LLM và độ trễ đuôi bằng bộ định tuyến model phân tầng, prompt caching theo tiền tố/ngữ nghĩa, streaming UX và tối ưu token mà vẫn giữ chất lượng.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Tiered Model Routing, Prompt Caching, and Latency Optimization** (**Định tuyến Model phân tầng, Prompt Caching và tối ưu độ trễ**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Production LLM bills or p95 latency exceed target unit economics or UX SLAs.
- Simple classification, extraction, or routing queries are currently hitting expensive frontier reasoning models.
- Scaling an AI feature from prototype to high-volume production traffic.

**Sample Prompts (EN / VI):**
- *"Use `llm-cost-latency-model-routing` to execute Tiered Model Routing, Prompt Caching, and Latency Optimization for my current project."*
- *"Áp dụng skill `llm-cost-latency-model-routing` (Định tuyến Model phân tầng, Prompt Caching và tối ưu độ trễ) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Tiered Model Routing, Prompt Caching, and Latency Optimization."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Route each request to the smallest, fastest model that meets the verified quality bar for that task.
- Exploit provider prompt caching by locking static instructions, tool schemas, and few-shot examples into an immutable prefix.
- Optimize perceived latency with streaming and parallel speculative execution where safe, and optimize true latency with shorter outputs.
- Measure cost per successful task (including retries), not just cost per 1M tokens.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Traffic & Task Mix** | Request volume, task categories, and current quality/latency/cost baselines. |
| **Model Catalog** | Available fast/mini, standard, and frontier reasoning models with pricing and TPS. |
| **Quality Floor** | Minimum acceptable eval pass rate per task category. |
| **SLA Targets** | Target Time-to-First-Token (TTFT) and total completion p95 latency. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Traffic & Task Mix": "<Request volume, task categories, and current qua>",
  "Model Catalog": "<Available fast/mini, standard, and frontier reas>",
  "Quality Floor": "<Minimum acceptable eval pass rate per task categ>",
  "SLA Targets": "<Target Time-to-First-Token (TTFT) and total comp>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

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

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Effective Task Cost: `Cost_per_Success = Total_Spend_Including_Retries / Successful_Tasks` (a cheap model that retries 3 times can cost more than a standard model).
- Output-First Latency Rule: Cutting output length by 40% usually reduces total wall-clock latency more than switching to a slightly faster provider.
- Cache Alignment Rule: Keep the static prefix identical byte-for-byte across requests and above the provider's minimum cacheable token threshold.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Downgrading a complex multi-step reasoning task to a tiny model without evals, causing silent quality collapse.
- [!] Injecting `current_timestamp` at line 1 of the system prompt, destroying 100% of prompt cache hits.
- [!] Using synchronous sequential calls for independent subtasks that could execute concurrently.

### Verification Checklist
- [ ] Cost and latency breakdown by endpoint and task tier.
- [ ] Tiered model routing policy with confidence/validation escalation.
- [ ] Cache-optimized prompt prefix layout with verified cache-hit telemetry.
- [ ] Quality-cost-latency benchmark comparison table from the eval harness.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/llm-cost-latency-model-routing.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\llm-cost-latency-model-routing` (Windows) or `~/.gemini/config/plugins/llm-cost-latency-model-routing` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/llm-cost-latency-model-routing/` into `.agents/skills/llm-cost-latency-model-routing` or `.claude/skills/llm-cost-latency-model-routing`.

### Repository Layout / Cấu trúc tệp
```text
llm-cost-latency-model-routing/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/llm-cost-latency-model-routing/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
