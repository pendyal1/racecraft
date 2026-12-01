# Racecraft

**Every race leaves a trail. Follow the evidence.**

Racecraft turns historical Formula 1 events into an investigation game. Open a case, inspect the race, revise your theory, and earn an explanation rather than receiving one immediately.

[Live application](https://racecraft-1027747864849.us-east1.run.app) · [Data provenance](DATA_PROVENANCE.md) · [Validation](docs/VALIDATION.md)

![Racecraft case files](docs/screenshots/desktop-case-files.png)

![Linked evidence desk and hypothesis notebook](docs/screenshots/desktop-evidence-desk.png)

Screenshots come from automated desktop and mobile tests in the explicitly labelled sample mode. The public deployment uses Gemini on Vertex AI.

## The experience

- Three curated mysteries from Zandvoort 2023, Silverstone 2024, and Singapore 2023.
- An evidence desk with lap-time comparisons, tyre stints, pit stops, estimated same-lap crossing gaps, weather, and race control.
- A shared lap cursor linking charts, stints, pit rows, and control messages. Source tables expose exact values.
- A hypothesis notebook with evidence citations, browser persistence, and a submission-triggered reconstruction.
- A runtime Gemini investigation coach that chooses typed tools and progressively stronger questions. Its execution receipt identifies the tools it actually called.
- A separate Gemini critic, backed by a conservative code rubric. The reveal separates observations, interpretations, and unresolved questions.
- A labelled sample mode with curated prompts. If Vertex fails, the response explicitly identifies the fallback; scripted coaching is never represented as an AI run.
- A responsive visual identity with original abstract circuit illustrations, keyboard controls, accessible text values, and reduced-motion support.

## Why the boundaries matter

A slowing car is not proof of an engine failure. A pit-cycle reversal does not identify the exact contribution of the in-lap, service, or out-lap. Racecraft deliberately leaves those distinctions visible. Its aim is a defensible explanation, including alternatives and uncertainty, rather than guessing one hidden sentence.

The coach does not receive the reconstruction. It gets the question, user hypothesis, investigation state, and source tools. Displayed hints are selected from a reviewed vocabulary, gated by hint level. No unconstrained model prose is shown. This reduces expressive freedom but prevents fabricated numerical findings and premature answer leakage. The independent critic can flag contradictions and unsupported claims; it cannot override the deterministic unsupported-cause checks. Sample evaluation checks concepts and evidence use, and explicitly leaves claims unverified.

## Architecture

```mermaid
flowchart TD
    UI["React evidence desk"] --> API["FastAPI + signed progress"]
    API --> Evidence["Python evidence calculations"]
    Evidence --> Data["Hashed OpenF1 snapshot"]
    API --> Coach["Gemini coach on Vertex AI"]
    Coach --> Tools["Typed evidence tools"]
    Tools --> Evidence
    API --> Critic["Independent Gemini critic"]
    Critic --> Rubric["Code rubric + claim cautions"]
```

React 19 + TypeScript, custom SVG charts, esbuild, FastAPI, Pydantic, Google Gen AI SDK 3.6.1, and a single Cloud Run container. No paid external API or database is required.

### Runtime tools

| Tool | Typed input | Purpose |
| --- | --- | --- |
| `retrieve_evidence` | Evidence kind enum | Retrieve cached source rows and their evidentiary limits |
| `compare_drivers` | Inclusive lap bounds | Calculate a paired mean lap-time difference |
| `inspect_race_window` | Inclusive lap bounds | Inspect laps and contemporary control messages |
| `check_hypothesis` | Hypothesis and citations | Check concept coverage and unsupported claims without revealing the answer |

A live hint has a tool-selection call followed by a structured selection call. At most three tool calls execute per hint, with no arbitrary code, network, or filesystem tools exposed. A submission uses a separate structured critic request. Timeouts, concurrency controls, per-investigation hint allowances, process-local rate limits, and model output limits bound execution. Progress is HMAC signed and stored in browser local storage with the draft. It survives browser restarts for up to 90 days when the signing secret remains stable. There is no identity or cross-device synchronisation.

## Data

The committed snapshot contains 18 files and 230 real OpenF1 records. Runtime evidence requests perform no downloads. `data/manifest.json` contains source queries, filters, counts, and hashes. Numerical observations and comparisons come from Python. Two independently transcribed gap checkpoints per case are tested with separate Decimal arithmetic, while primary team/FIA reports corroborate the historical sequence.

See [DATA_PROVENANCE.md](DATA_PROVENANCE.md) for terms, attribution, calculation definitions, and limitations. Application code is MIT; the educational race-data snapshot and derived tables are attributed under CC BY-NC-SA 4.0. Formula 1 marks belong to their respective owners. This is an independent, non-commercial fan project.

## Local setup

Requires Python 3.12 and Node 24.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
npm ci --prefix frontend
npm run build --prefix frontend
export AGENT_MODE=sample
# Optional locally, required on Cloud Run. Keep stable to preserve saved progress.
export STATE_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
uvicorn backend.main:app --host 127.0.0.1 --port 8087 --reload
```

Visit `http://127.0.0.1:8087`. `npm run dev --prefix frontend` watches frontend changes while FastAPI serves the resulting bundle from the same origin.

### Live Vertex AI

Google's current [model lifecycle](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/model-versions), [Gemini 3.5 Flash-Lite model card](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-5-flash-lite), [SDK](https://googleapis.github.io/python-genai/), [function calling](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/samples/googlegenaisdk-tools-func-desc-with-txt), and structured-output documentation were checked before implementation. The current SDK uses `enterprise=True` for the Google Cloud backend formerly named Vertex AI. This project uses Google Cloud IAM/ADC, not a Gemini Developer API key.

```bash
gcloud auth application-default login --account=ap4839@columbia.edu
export GOOGLE_CLOUD_PROJECT=ieor-4570-f26-ap4839
export GOOGLE_CLOUD_LOCATION=global
export GEMINI_MODEL=gemini-3.5-flash-lite
export AGENT_MODE=vertex
python scripts/probe_vertex.py
uvicorn backend.main:app --host 127.0.0.1 --port 8087
```

Keep all credentials server-side. Grant the runtime identity only the existing permissions required to call Vertex; never put a key in the frontend. A model ID in configuration is not evidence of successful inference: live hints say “tools executed” only after a real tool-selection and structured-output cycle succeeds.

### Docker

```bash
docker build -t racecraft .
docker run --rm -p 8087:8080 -e AGENT_MODE=sample -e STATE_SECRET=replace-with-a-long-random-secret racecraft
```

The container runs as a non-root user. For live inference on Cloud Run, use the attached service account rather than distributing a credential file.

## Validation

```bash
python -m pytest -q
npm run build --prefix frontend
npx --prefix frontend playwright install chromium
# With the app listening on port 8087:
npm run test:e2e --prefix frontend
# Or test a deployed service:
BASE_URL=https://YOUR-SERVICE.run.app npm run test:e2e --prefix frontend
```

Tests cover independent case fixtures, source hashes and bounds, gaps, stints, missing data, tool validation, unsupported causal claims, hints without spoilers, signed state tampering, cross-case state rejection, persistence, and complete investigations. Browser journeys cover all cases on desktop and mobile, plus unsupported explanations and keyboard handling. Exact executed results belong in [docs/VALIDATION.md](docs/VALIDATION.md), rather than implied by this list of test intent.

## Three exact demo walkthroughs

These steps reveal the answers. For a clean run choose **Investigate again** if a case is already completed.

### 1. Zandvoort — The first-lap gamble

1. Open **Zandvoort: The first-lap gamble**. Inspect the opening lap-time traces.
2. Open **Tyre stints**, **Pit stops**, **Crossing gaps**, **Weather**, and **Race control**. Scrub laps 1–4 and check the source values.
3. Draft: “Pérez changed to intermediates earlier while Norris stayed on slicks longer in the wet. The tyre timing and changing grip support the gap reversal. Traffic and execution may also contribute; intent is unresolved.”
4. Attach **Tyre stints** and **Crossing gaps**. Request a hint to see the coach’s execution receipt. Reload once to demonstrate persistence.
5. Submit. Compare the calculated observations with the interpretation; the exact contribution of tyres, traffic, and driving remains unresolved.

### 2. Silverstone — A lead in the balance

1. Open **Silverstone: A lead in the balance**. Inspect laps 35–45.
2. Open **Pit stops**, **Tyre stints**, and **Crossing gaps**. Compare the sequence around the two slick changes rather than the transient gap while only one car has stopped.
3. Draft: “Hamilton pitted earlier for soft slicks while Norris stayed on intermediates during the drying crossover. The gap reversed after both stops. The timing cannot isolate every contribution.”
4. Attach **Tyre stints** and **Crossing gaps**. Ask “Which evidence could disprove my theory?”
5. Submit. Read why pit-lane duration cannot be substituted for stationary service time or the complete race-time loss.

### 3. Singapore — The night-time pursuit

1. Open **Marina Bay: The night-time pursuit**. Inspect laps 43–59.
2. Open **Race control**, **Pit stops**, **Tyre stints**, and **Crossing gaps**. Locate the VSC and follow the gap after the medium-tyre change.
3. Draft: “Russell stopped under the VSC for fresh medium tyres while Norris stayed on older hards. Russell then ran faster and closed the gap. This supports a tyre-offset pursuit; traffic and pace management remain uncertain.”
4. Attach **Tyre stints**, **Crossing gaps**, and **Race control**. Request a hint and reload to show the saved draft and citations.
5. Submit. Distinguish the observed closing gap from a hypothetical overtake. The final-lap incident is outside this case.

## Deployment

Target: GCP project `ieor-4570-f26-ap4839`, region `us-east1`, Cloud Run service **racecraft**. The build and deployment scripts name only Racecraft resources and do not change other services or billing.

```bash
# Inspect existing project access, services, and enabled APIs first.
./scripts/deploy.sh
```

Initial creation generates a long signing secret without printing it and stores it only in the Racecraft service configuration. Later builds update named environment variables and preserve that secret. Keep the secret stable between revisions. Container images live in the separate `racecraft` Artifact Registry repository.

`cloudbuild.yaml` supports a build from a local checkout. The `racecraft-deploy` manual Cloud Build trigger uses `cloudbuild-github.json` to clone the public GitHub repository, check out the requested revision, run backend tests, build the frontend/container, push to the separate image repository, and deploy only Racecraft. The exact Git commit is printed in the build log. This workflow requires no GitHub credential or app installation. GitHub Actions runs validation on pushes and pull requests; production deployment is deliberately a manual Cloud Build action.

```bash
# Re-create/update only the Racecraft trigger from the versioned configuration:
python scripts/configure_trigger.py
# Test and deploy GitHub main:
gcloud builds triggers run racecraft-deploy --project=ieor-4570-f26-ap4839
# To reproduce a specific release, select its full SHA:
gcloud builds triggers run racecraft-deploy --project=ieor-4570-f26-ap4839 \
  --substitutions=_REVISION=FULL_COMMIT_SHA
```

The trigger preserves the signing secret created during initial deployment. Its existing GCP service identity is reused; the project’s other services and IAM assignments are not changed. `.github/workflows/ci.yml` runs independent validation.

Deployment settings: minimum 0 instances, maximum 2, 1 vCPU, 512 MiB, request-based CPU, concurrency 16, 90-second request timeout, and 40 live actions per hour per warm process. The process limiter resets at cold start and is **not a hard billing cap**. Public users can create fresh investigations, so the instance limit, global process allowance, and token bounds matter more than the per-case hint allowance. Cloud Run instance caps can be temporarily exceeded during revision changes; scale limits are not spending guarantees.

### Cost model

Cloud Run scales to zero and can fit modest portfolio traffic inside its free allowance. Image storage, builds, logs, and Vertex inference can still cost money. A live hint uses two bounded model generations; a submission uses one critic generation. There is no paid database. At the verified standard global rate of $0.30 per million input tokens and $2.50 per million output tokens, an illustrative investigation using 20,000 input and 3,000 output tokens costs $0.0135 in model usage. Sixty active Cloud Run seconds add about $0.0015 before free allowances. For 100 such investigations, model usage is about $1.35; a practical light-use allowance is roughly $2–5/month including small builds/storage/logs, subject to actual usage and existing project free-tier consumption. [Pricing scenario](docs/cost-scenario.json) is generated by `python scripts/estimate_cost.py`; it is an estimate, not measured billing or a spending cap. See [Google model pricing](https://cloud.google.com/model-garden/pricing) and [Cloud Run pricing](https://cloud.google.com/run/pricing).

## Limitations

- Three curated windows, two drivers per case. This is not a full-race simulator or a complete race archive.
- Timing-based interpretations are observational. Track conditions, traffic, driving, tyre age, and compound effects cannot be causally isolated by these records.
- The deterministic rubric uses conservative keywords and may caution on negated or speculative mentions of a fault. It does not verify arbitrary user-written numerical claims.
- Hints use a constrained vocabulary. Their tool selection is agentic; their visible wording is intentionally bounded.
- Signing protects state integrity, not secrecy. A user can inspect their own stored state and public timing data; this is a learning experience, not an anti-cheat system.
- No account, cross-device persistence, or recovery after clearing browser storage. Progress expires after 90 days, and changing the signing secret invalidates old tokens while retaining local drafts.
- Process-local limits help control small public demos but are not a distributed abuse or billing system.
