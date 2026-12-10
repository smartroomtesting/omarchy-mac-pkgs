#!/usr/bin/env bash
# Every workflow is workflow_dispatch only, except the pull request tests
# (check-tests.yml: the run-tests label or by hand) and their merge gate
# (check-tests-required.yml: pull request events and after a tests run).
# pull_request_target is not a trigger.
# Pins are required on the workflows this fork added. Upstream files keep their own pins.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 - "$ROOT/.github/workflows" <<'PY'
import re
import sys
from pathlib import Path
import yaml

root = Path(sys.argv[1])
files = sorted(root.glob("*.yml"))
assert {p.name for p in files} >= {"check.yml", "tests.yml", "mac-manual.yml", "smartroom-ci.yml", "package-resolution.yml"}
forbidden = ("push", "pull_request", "pull_request_target", "schedule", "workflow_run", "release", "repository_dispatch")
# The only workflows with other triggers, and exactly those triggers.
exceptions = {
    "check-tests.yml": ["pull_request", "workflow_dispatch"],
    "check-tests-required.yml": ["pull_request", "workflow_run"],
}

def on_map(data, name):
    on = data.get(True)
    if on is None:
        on = data.get("on")
    if not isinstance(on, dict):
        raise SystemExit(f"{name}: trigger is not a mapping: {on!r}")
    return on

for path in files:
    text = path.read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    keys = list(on_map(data, path.name))
    if path.name in exceptions:
        if sorted(keys) != exceptions[path.name]:
            raise SystemExit(f"{path.name}: triggers must be {exceptions[path.name]}, got {keys}")
        if "pull_request_target" in text:
            raise SystemExit(f"{path.name}: pull_request_target")
        continue
    if keys != ["workflow_dispatch"]:
        raise SystemExit(f"{path.name}: trigger must be workflow_dispatch only, got {keys}")
    for word in forbidden:
        if word in keys:
            raise SystemExit(f"{path.name}: forbidden trigger {word}")
    if "pull_request_target" in text:
        raise SystemExit(f"{path.name}: pull_request_target")

text = (root / "check.yml").read_text(encoding="utf-8")
data = yaml.safe_load(text)
job = data["jobs"]["check"]
if job.get("runs-on") != "ubuntu-latest":
    raise SystemExit("check.yml must run on ubuntu-latest")
if "secrets." in text:
    raise SystemExit("check.yml names a secret")
if "bash bin/test-ci.sh" not in text:
    raise SystemExit("check.yml does not run bin/test-ci.sh")
step = next(step for step in job["steps"] if str(step.get("uses", "")).startswith("actions/checkout@"))
if not re.search(r"uses: actions/checkout@[0-9a-f]{40} # v[0-9]", text):
    raise SystemExit("check.yml checkout is not pinned")
if (step.get("with") or {}).get("persist-credentials") is not False:
    raise SystemExit("check.yml checkout keeps credentials")
ci = (root / "smartroom-ci.yml").read_text(encoding="utf-8")
if "secrets." in ci or "contents: write" in ci or "id-token" in ci:
    raise SystemExit("smartroom-ci.yml gained a secret or a write token")
# The pull request tests: the label or by hand only; the job named tests runs
# bin/test-ci.sh on the picked commit, on ubuntu-latest unless CI_RUNS_ON names
# runners, and then only for a pull request from this repository; its own
# cancelling group; a clean workspace at the end. The gate passes only on a
# tests check on the head commit and runs nothing from the pull request.
tests = yaml.safe_load((root / "check-tests.yml").read_text(encoding="utf-8"))
gate = yaml.safe_load((root / "check-tests-required.yml").read_text(encoding="utf-8"))
on = on_map(tests, "check-tests.yml")
if on["pull_request"] != {"types": ["labeled"]}:
    raise SystemExit(f"check-tests.yml: pull_request must be types [labeled], got {on['pull_request']!r}")
if set(on["workflow_dispatch"]["inputs"]) != {"pr", "ref"}:
    raise SystemExit("check-tests.yml: dispatch inputs are pr and ref")
if tests.get("permissions") != {"contents": "read"} or "secrets." in (root / "check-tests.yml").read_text(encoding="utf-8"):
    raise SystemExit("check-tests.yml: reads only and names no secret")
job = tests["jobs"]["tests"]
# Named tests only when it tests the commit its check is recorded on.
if job.get("name") != ("${{ (github.event_name == 'pull_request' || needs.prepare.outputs.sha == github.sha) && 'tests' "
                       "|| format('tests of {0}', inputs.pr != '' && format('#{0}', inputs.pr) || inputs.ref) }}"):
    raise SystemExit(f"check-tests.yml: the tests job's name {job.get('name')!r}")
if job.get("needs") != "prepare" or job.get("permissions") != {"contents": "read"}:
    raise SystemExit("check-tests.yml: the tests job needs prepare and reads only")
if "github.event.label.name == 'run-tests'" not in tests["jobs"]["prepare"].get("if", ""):
    raise SystemExit("check-tests.yml: prepare does not wait for the run-tests label")
if job["runs-on"] != ("${{ github.event.pull_request.head.repo.full_name == github.repository "
                      "&& vars.CI_RUNS_ON != '' && fromJSON(vars.CI_RUNS_ON) || 'ubuntu-latest' }}"):
    raise SystemExit(f"check-tests.yml: runs-on {job['runs-on']!r}")
conc = job.get("concurrency") or {}
if conc.get("group") != "ci-tests-${{ github.repository }}-${{ github.event.label.name == 'run-tests' && format('pr-{0}', github.event.pull_request.number) || format('run-{0}', github.run_id) }}" or conc.get("cancel-in-progress") is not True:
    raise SystemExit(f"check-tests.yml: the tests job's group {conc!r}")
if not str(job.get("timeout-minutes", "")).isdigit():
    raise SystemExit("check-tests.yml: the tests job has no timeout")
steps = job["steps"]
co = next(s for s in steps if str(s.get("uses", "")).startswith("actions/checkout@"))
if (co["with"].get("ref") != "${{ needs.prepare.outputs.sha }}" or co["with"].get("clean") is not True
        or co["with"].get("persist-credentials") is not False):
    raise SystemExit("check-tests.yml: checkout is not the picked commit, cleaned, without credentials")
if not any(s.get("run") == "bash bin/test-ci.sh" for s in steps):
    raise SystemExit("check-tests.yml: the tests job does not run bin/test-ci.sh")
if steps[-1].get("if") != "always()" or "clean -ffdx" not in steps[-1].get("run", ""):
    raise SystemExit("check-tests.yml: the last step does not always clean the workspace")
on = on_map(gate, "check-tests-required.yml")
if on["pull_request"] != {"types": ["opened", "synchronize", "reopened", "labeled", "unlabeled"]}:
    raise SystemExit(f"check-tests-required.yml: pull_request types {on['pull_request']!r}")
if on["workflow_run"] != {"workflows": ["tests"], "types": ["completed"]}:
    raise SystemExit(f"check-tests-required.yml: workflow_run {on['workflow_run']!r}")
req = gate["jobs"]["tests-required"]
if req.get("name") != "tests-required" or req.get("runs-on") != "ubuntu-latest":
    raise SystemExit("check-tests-required.yml: the gate job is tests-required on ubuntu-latest")
if req.get("permissions") != {"actions": "read", "checks": "read", "contents": "read"}:
    raise SystemExit("check-tests-required.yml: the gate reads only")
body = yaml.dump(gate)
if "actions/checkout" in body or "secrets." in body or "check_name=tests" not in body:
    raise SystemExit("check-tests-required.yml: the gate checks out code, names a secret, or does not read the tests check")
print(f"workflows: {len(files)} dispatch-only, or the pull request tests and their gate")
PY
echo ok
