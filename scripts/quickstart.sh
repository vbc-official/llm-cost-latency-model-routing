#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="184"
SKILL_SLUG="llm-cost-latency-model-routing"
REPO_URL="https://github.com/vbc-official/llm-cost-latency-model-routing.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Traffic & Task Mix" "Request volume, task categories, and current quality/latency/cost baselines."
  printf '  - %s: %s\n' "Model Catalog" "Available fast/mini, standard, and frontier reasoning models with pricing and TPS."
  printf '  - %s: %s\n' "Quality Floor" "Minimum acceptable eval pass rate per task category."
  printf '  - %s: %s\n' "SLA Targets" "Target Time-to-First-Token (TTFT) and total completion p95 latency."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Cost and latency breakdown by endpoint and task tier."
  printf '%s\n' "2. [ ] Tiered model routing policy with confidence/validation escalation."
  printf '%s\n' "3. [ ] Cache-optimized prompt prefix layout with verified cache-hit telemetry."
  printf '%s\n' "4. [ ] Quality-cost-latency benchmark comparison table from the eval harness."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --playbook)
    printf 'Workflow Playbook for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. Profile Token Spend and Latency Bottlenecks"
  printf '   - %s\n' "Break down latency into TTFT, decode time (`output_tokens / tokens_per_sec`), and tool/retrieval overhead."
  printf '   - %s\n' "Identify which endpoints consume > 70% of total token spend (usually long system prompts, verbose outputs, or over-provisioned frontier models)."
  printf '%s\n' "2. Design a Tiered Model Router"
  printf '   - %s\n' "Classify incoming tasks into tiers: Tier 1 (fast/cheap model for triage, extraction, simple Q&A), Tier 2 (standard model for synthesis/coding), Tier 3 (frontier/reasoning model for complex planning)."
  printf '   - %s\n' "Implement deterministic rules (length, intent tag, confidence) or a lightweight classifier to route traffic, with automatic escalation to Tier 2/3 when confidence is low or validation fails."
  printf '%s\n' "3. Restructure Prompts for Maximum Prefix Caching"
  printf '   - %s\n' "Move all dynamic variables (dates, user IDs, retrieved chunks) strictly to the end of the prompt."
  printf '   - %s\n' "Verify cache-hit ratio in provider usage telemetry (`cached_tokens / prompt_tokens`)."
  printf '%s\n' "4. Trim Output Verbosity and Batch Offline Work"
  printf '   - %s\n' "Set `max_tokens` appropriately and instruct models to skip conversational filler; output tokens typically cost 3x to 5x more than input tokens and dominate decode latency."
  printf '   - %s\n' "Move non-interactive workloads (evals, nightly summarization, bulk tagging) to asynchronous batch APIs for ~50% cost reduction."
  printf '%s\n' "5. Benchmark Quality-Cost Pareto Frontier"
  printf '   - %s\n' "Run the golden eval harness across candidate routed configurations."
  printf '   - %s\n' "Ship only routing rules that maintain >= 98% of baseline quality while cutting cost or p95 latency."
    printf '\nRules & Guardrails:\n'
  printf '  * %s\n' "Effective Task Cost: `Cost_per_Success = Total_Spend_Including_Retries / Successful_Tasks` (a cheap model that retries 3 times can cost more than a standard model)."
  printf '  * %s\n' "Output-First Latency Rule: Cutting output length by 40% usually reduces total wall-clock latency more than switching to a slightly faster provider."
  printf '  * %s\n' "Cache Alignment Rule: Keep the static prefix identical byte-for-byte across requests and above the provider's minimum cacheable token threshold."
    ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
