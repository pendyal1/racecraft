# Release validation

Validated 30 November 2026 ET / 1 December 2026 UTC.

## Executed checks

| Check | Result | Evidence |
| --- | --- | --- |
| Python backend | **24 passed** locally and on Linux | Independent fixtures, source integrity, API flows, critic fallback, unsupported causes |
| TypeScript production build | **Passed** | Clean pinned install and esbuild production bundle |
| Browser automation | **12 passed** | Six journeys × desktop/mobile: three case flows, unsupported explanation, keyboard guide, delayed-response navigation |
| Live Vertex SDK probe | **READY** | Real Gemini 3.5 Flash-Lite request using GCP credentials |
| Live runtime tools | **Passed in all three cases** | Model-selected tools executed against cached evidence; no sample fallback claimed |
| Independent live critic | **Passed in all three cases** | Evidence-supported explanations returned independent Gemini feedback |
| Browser persistence | **Passed** | Draft, citations, evidence discovery, hints, and submission restored after reload |
| Progress through a deployment | **Passed** | Existing signed state still verified after the second Cloud Run revision |
| Public HTTP health | **200 / ok** | All three case snapshots available; configured mode `vertex` |
| GitHub-source Cloud Build | **Succeeded** | Public clone → tests → container → separate Artifact Registry → Cloud Run |
| Resource isolation | **Passed** | Only Racecraft workspace/repository/service/image repository/trigger created or changed |

The latest application-code CI run is [46563648334](https://github.com/pendyal1/racecraft/actions/runs/46563648334), commit `62217cf04b2a078e96ae4b7d40b02fa3c6f0e48e`. It includes the delayed-coach navigation regression on both desktop and mobile. The three cases are also exercised through reload and reconstruction, with no uncaught page errors or horizontal viewport overflow.

Screenshots were captured from the working app in explicit sample mode by [the screenshot validation run](https://github.com/pendyal1/racecraft/actions/runs/46562942093). The public deployment was separately exercised with real Vertex coaching and critique.

## Historical evidence checks

The 18-file snapshot contains 230 source records. All six evidence views are available in each case. SHA-256 hashes are validated before source rows are used. Two crossing-time checkpoints per case are independently transcribed and recalculated with Decimal arithmetic in the test fixtures. Stop laps and compounds are corroborated against primary team/FIA reports listed in [DATA_PROVENANCE.md](../DATA_PROVENANCE.md).

Unavailable or corrupt source files return an explicit empty/unavailable result, without invented values. A reconstruction whose essential sources are missing is labelled incomplete. Pit stationary times remain unavailable; recorded pit-lane durations are never substituted for them.

## Agent checks

The live SDK probe, actual model-selected source-tool execution, structured hint generation, and separate critic were run on GCP. Public browser checks completed Zandvoort, Silverstone, and Singapore with all evidence opened, a hypothesis, citations, a live hint, and a live evaluation.

The answer key is absent from the public catalogue and the coach context. Hints use a reviewed vocabulary gated by investigation stage. User requests for spoilers cannot create a reconstruction field in a coach response. Tests reject unsupported mechanical/intent explanations, validate tool bounds, and ensure an independent critic cannot override deterministic cause cautions. Model unavailability produces an explicitly labelled sample result.

Sample feedback measures concepts and inspected citations; it does not certify arbitrary narrative claims. The live critic is also an evaluator, not a guarantee that every statement in a user explanation is true. The reveal always keeps observations, supported interpretation, and unresolved questions separate.

## Deployment

- Public app: https://racecraft-1027747864849.us-east1.run.app
- Health: https://racecraft-1027747864849.us-east1.run.app/health
- Repository: https://github.com/pendyal1/racecraft
- GCP project: `ieor-4570-f26-ap4839`; Cloud Run region `us-east1`; service `racecraft`.
- Initial container build: `3530d38b-ed3a-4db5-8718-63f1a52f3201`.
- Verified GitHub-source deployment build: `282cc259-5868-4c65-8b20-4794f0603a53`.
- Working manual deployment trigger: `racecraft-deploy` / `f24ef150-bf1f-48cf-bc89-659c6bd46955`.
- Cloud Run: minimum zero, maximum two, 1 vCPU, 512 MiB, request-based CPU, concurrency 16, timeout 90 seconds.
- Live actions: 8 hints per signed investigation, 40 model actions/hour per warm process, two simultaneous model actions/process; each hint executes at most three evidence tools.
- No account, paid external data API, or database. Runtime credentials stay in GCP. Signing secret is preserved across revisions.

The deployment trigger is **manual** and reads public GitHub source from within its build. GitHub Actions automatically runs validation on pushes/PRs. A native GitHub-source connection was not present in the GCP project; the working clone-based trigger requires no new GitHub installation or credential. There is no remaining blocker to using or redeploying the app.

## Approximate costs

The reproducible estimate is in [cost-scenario.json](cost-scenario.json), generated by `python scripts/estimate_cost.py`.

At Google's verified standard global Gemini 3.5 Flash-Lite rates of $0.30/million input and $2.50/million output tokens, the scenario of two hints plus one critic using an aggregate 20,000 input and 3,000 output tokens costs **$0.0135 per investigation**. Sixty active seconds at 1 vCPU/512 MiB cost about **$0.001515** before Cloud Run free allowances. For 100 investigations this is **$1.35 model usage plus $0.1515 compute before free allowances**. Builds, image storage, logs, requests, egress, and tax are additional. Roughly **$2–5/month** is a practical light-traffic estimate, not a measured bill or spending cap. The project's existing workloads share relevant free allowances.

Sources: [Google model pricing](https://cloud.google.com/model-garden/pricing), [Cloud Run pricing](https://cloud.google.com/run/pricing). Process limits reset at cold starts and cannot enforce a hard monthly budget. No billing settings were changed.
