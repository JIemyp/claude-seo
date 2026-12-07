# Handoff adaptation

Fork of AgriciDaniel/claude-seo (MIT). Goal: fit the skills to the Handoff agent platform while leaving checks, crawlers, scoring and script logic untouched. LICENSE, author credits and CHANGELOG are unchanged. Slash-command names stay (treated as mode names). Optional MCP and paid extensions stay "if available".

Base: upstream `b209a09` (v2.7.1).

## Changes

| File | What | Why |
|------|------|-----|
| `scripts/google_auth.py` | New `_service_account_info_from_env()`; when no `service_account_path` is configured, `GOOGLE_SERVICE_ACCOUNT_JSON` content builds credentials via `from_service_account_info`. Wired into `get_service_account_credentials`, `check_credentials` (`--check`) and `detect_tier`. Value is never printed. Order is unchanged: OAuth token, then configured file path, then (new) env content, then gcloud ADC. A configured file path wins over env content. | Handoff secrets are env content, never files. |
| `tests/test_google_sa_env_content.py` | New tests: credentials from env, `--check`/tier from env only, invalid content ignored, file path keeps precedence. | Covers the new path. |
| `skills/seo-google/SKILL.md`, `references/auth-setup.md`, `references/keyword-planner-api.md` | Config-file setup replaced by the secret-broker route; command forms use `handoff-with`; notes that Keyword Planner has no secret route yet (still reads local config and OAuth token). | No credential files on the platform. |
| `skills/seo`, `seo-audit`, `seo-technical`, `seo-drift`, `seo-agentic` (+ references), `skills/seo/references/*`, `agents/seo-google.md`, `agents/seo-performance.md`, `agents/seo-agentic.md`, `extensions/unlighthouse` skill | Google-backed commands wrapped as `handoff-with <only the needed secrets> -- "${CLAUDE_PLUGIN_ROOT}/scripts/claude-seo" run ...`. SA tools: `GOOGLE_SERVICE_ACCOUNT_JSON` (+ `GA4_PROPERTY_ID` for GA4); PSI/CrUX/Lighthouse via PSI: `GOOGLE_API_KEY`; `google_auth.py --check`: all three. `--local` Lighthouse runs and `google_report.py` need no secrets and are unwrapped. | Secret broker. |
| `skills/seo/SKILL.md`, `skills/seo-audit/SKILL.md` | "Spawn subagents in parallel" replaced by Handoff delegation (subtask per part to the matching teammate, else sequential); part list, inputs, outputs, conditions kept. New "Handoff Outputs" notes. Community Footer section removed. | Claude subagents are not available; promo removed. |
| `skills/seo-shopify`, `seo-image-gen`, `seo-dataforseo`, `seo-posthog`, `seo-google`, `agents/seo-{backlinks,geo,maps,local,ecommerce,drift,image-gen}.md` | "spawn/subagent" wording changed to "part/include". | Same. |
| `skills/seo-drift`, `seo-cluster`, `agents/seo-google.md`, `seo-drift.md`, `seo-sxo.md` | HTML/PDF reports are attached to the task instead of pointing at local files; `/tmp` output path in seo-sxo agent moved to the workspace. | Deliverables as task attachments. |
| `scripts/google_report.py` | Default `--prepared-by` "Claude SEO" -> "SEO Audit". | Branding. |
| `scripts/drift_report.py`, `skills/seo-cluster/templates/cluster-map.html` | Footers -> "SEO drift report" / "SEO audit report". | Branding. |
| `README.md` | Short "Handoff adaptation" section at top. | Pointer. |

Platform assumptions (not verified end to end): secret names `GOOGLE_SERVICE_ACCOUNT_JSON`, `GA4_PROPERTY_ID`, `GOOGLE_API_KEY` exist in the company; `GA4_PROPERTY_ID` format `properties/123`.

## Merging upstream later

```
git remote add upstream https://github.com/AgriciDaniel/claude-seo.git   # already set
git fetch upstream && git merge upstream/main
```

Expect conflicts in (watch these): `scripts/google_auth.py`, `scripts/google_report.py`, `scripts/drift_report.py`, `skills/seo/SKILL.md`, `skills/seo-audit/SKILL.md`, `skills/seo-google/**`, `skills/seo-technical/SKILL.md`, `skills/seo-drift/SKILL.md`, `skills/seo-cluster/**`, `skills/seo-agentic/**`, `skills/seo/references/{cwv-thresholds,thinking-framework}.md`, `agents/seo-google.md`, `agents/seo-performance.md`, `agents/seo-agentic.md`, `agents/seo-sxo.md`, `agents/seo-drift.md`, `README.md`. After merging, re-run: `grep -rn "subagent\|Skool\|google-api.json" skills agents`, check new Google tool calls are wrapped in `handoff-with`, and run `pytest`.
