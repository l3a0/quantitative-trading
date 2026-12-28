"""`main`'s ruleset, as `.github/rulesets/default.json` states it.

`scripts/setup-repo.sh` applies it to the repository.
"""

import json
from pathlib import Path

RULESET = Path(__file__).resolve().parents[1] / ".github" / "rulesets" / "default.json"


def test_main_s_ruleset_asks_a_pull_request_to_hold_the_current_main() -> None:
    # With the flag off, two pull requests that each pass against an older main can merge
    # minutes apart and turn main red together. A merge through the admin bypass skips the
    # flag, so this pins the ask, not a refusal.
    (rule,) = [
        r
        for r in json.loads(RULESET.read_text("utf-8"))["rules"]
        if r["type"] == "required_status_checks"
    ]
    assert rule["parameters"]["strict_required_status_checks_policy"] is True
