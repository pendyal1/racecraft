"""Scenario estimate, not measured billing. Prices verified 30 November 2026 ET."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--investigations',type=int,default=100);p.add_argument('--input-tokens',type=int,default=20000);p.add_argument('--output-tokens',type=int,default=3000);p.add_argument('--active-seconds',type=float,default=60);a=p.parse_args()
# Standard global Gemini 3.5 Flash-Lite and request-based Cloud Run Tier 1.
model=(a.input_tokens*.30+a.output_tokens*2.50)/1_000_000
compute=a.active_seconds*(.000024+.5*.0000025)
result={'scenario':'two hints plus one critic, estimated aggregate token use','investigations':a.investigations,'input_tokens_each':a.input_tokens,'output_tokens_each':a.output_tokens,'active_seconds_each':a.active_seconds,'model_usd_each':round(model,6),'compute_usd_each_before_free_tier':round(compute,6),'model_usd_total':round(model*a.investigations,4),'compute_usd_total_before_free_tier':round(compute*a.investigations,4),'excludes':['builds','image storage','logs','network egress','request charges','tax'],'sources':['https://cloud.google.com/model-garden/pricing','https://cloud.google.com/run/pricing'],'not_a_spending_cap':True}
print(json.dumps(result,indent=2))
