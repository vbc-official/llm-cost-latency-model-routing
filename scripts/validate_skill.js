#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
  "id": "184",
  "slug": "llm-cost-latency-model-routing",
  "title": "Tiered Model Routing, Prompt Caching, and Latency Optimization",
  "description": "Reduces LLM inference cost and tail latency by designing tiered model routers, semantic/prefix prompt caching, streaming UX, and token-efficiency optimizations without sacrificing output quality.",
  "category": "AI, LLM & Agent Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Traffic & Task Mix",
      "detail": "Request volume, task categories, and current quality/latency/cost baselines."
    },
    {
      "field": "Model Catalog",
      "detail": "Available fast/mini, standard, and frontier reasoning models with pricing and TPS."
    },
    {
      "field": "Quality Floor",
      "detail": "Minimum acceptable eval pass rate per task category."
    },
    {
      "field": "SLA Targets",
      "detail": "Target Time-to-First-Token (TTFT) and total completion p95 latency."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Profile Token Spend and Latency Bottlenecks",
      "actions": [
        "Break down latency into TTFT, decode time (`output_tokens / tokens_per_sec`), and tool/retrieval overhead.",
        "Identify which endpoints consume > 70% of total token spend (usually long system prompts, verbose outputs, or over-provisioned frontier models)."
      ]
    },
    {
      "stepTitle": "Design a Tiered Model Router",
      "actions": [
        "Classify incoming tasks into tiers: Tier 1 (fast/cheap model for triage, extraction, simple Q&A), Tier 2 (standard model for synthesis/coding), Tier 3 (frontier/reasoning model for complex planning).",
        "Implement deterministic rules (length, intent tag, confidence) or a lightweight classifier to route traffic, with automatic escalation to Tier 2/3 when confidence is low or validation fails."
      ]
    },
    {
      "stepTitle": "Restructure Prompts for Maximum Prefix Caching",
      "actions": [
        "Move all dynamic variables (dates, user IDs, retrieved chunks) strictly to the end of the prompt.",
        "Verify cache-hit ratio in provider usage telemetry (`cached_tokens / prompt_tokens`)."
      ]
    },
    {
      "stepTitle": "Trim Output Verbosity and Batch Offline Work",
      "actions": [
        "Set `max_tokens` appropriately and instruct models to skip conversational filler; output tokens typically cost 3x to 5x more than input tokens and dominate decode latency.",
        "Move non-interactive workloads (evals, nightly summarization, bulk tagging) to asynchronous batch APIs for ~50% cost reduction."
      ]
    },
    {
      "stepTitle": "Benchmark Quality-Cost Pareto Frontier",
      "actions": [
        "Run the golden eval harness across candidate routed configurations.",
        "Ship only routing rules that maintain >= 98% of baseline quality while cutting cost or p95 latency."
      ]
    }
  ],
  "rules": [
    "Effective Task Cost: `Cost_per_Success = Total_Spend_Including_Retries / Successful_Tasks` (a cheap model that retries 3 times can cost more than a standard model).",
    "Output-First Latency Rule: Cutting output length by 40% usually reduces total wall-clock latency more than switching to a slightly faster provider.",
    "Cache Alignment Rule: Keep the static prefix identical byte-for-byte across requests and above the provider's minimum cacheable token threshold."
  ],
  "pitfalls": [
    "Downgrading a complex multi-step reasoning task to a tiny model without evals, causing silent quality collapse.",
    "Injecting `current_timestamp` at line 1 of the system prompt, destroying 100% of prompt cache hits.",
    "Using synchronous sequential calls for independent subtasks that could execute concurrently."
  ],
  "checklist": [
    "Cost and latency breakdown by endpoint and task tier.",
    "Tiered model routing policy with confidence/validation escalation.",
    "Cache-optimized prompt prefix layout with verified cache-hit telemetry.",
    "Quality-cost-latency benchmark comparison table from the eval harness."
  ]
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
