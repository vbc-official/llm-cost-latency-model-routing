#!/usr/bin/env python3
"""Python runner and input validator for llm-cost-latency-model-routing."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
