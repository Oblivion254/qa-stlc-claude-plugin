#!/usr/bin/env python3
"""Validate and upload qa-stlc test cases to Zephyr Scale Cloud (API v2).

Standard library only. The API token is read from an environment variable
(default ZEPHYR_API_TOKEN) and is never printed.

Examples
  python zephyr_upload.py --validate-only --file .stlc/PROJ-1/test-cases.json
  python zephyr_upload.py --file .stlc/PROJ-1/test-cases.json --project-key PROJ \
      --folder-path "Regression/Stories/PROJ-1" --issue-id 10234 --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URLS = {
    "us": "https://api.zephyrscale.smartbear.com/v2",
    "eu": "https://eu.api.zephyrscale.smartbear.com/v2",
}
PRIORITIES = {"High", "Normal", "Low"}
KEY_RE = re.compile(r"^[A-Z][A-Z0-9_]+-[0-9]+$")
TC_RE = re.compile(r"^TC-[0-9]+$")


# --------------------------------------------------------------------------- validation
def validate(doc: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["root must be an object"]
    if not KEY_RE.match(str(doc.get("storyKey", ""))):
        errors.append("storyKey missing or not a Jira key (e.g. PROJ-123)")
    cases = doc.get("testCases")
    if not isinstance(cases, list) or not cases:
        return errors + ["testCases must be a non-empty array"]
    seen: set[str] = set()
    for i, tc in enumerate(cases):
        where = f"testCases[{i}]"
        if not isinstance(tc, dict):
            errors.append(f"{where} must be an object")
            continue
        tid = str(tc.get("id", ""))
        where = f"{where} ({tid or 'no id'})"
        if not TC_RE.match(tid):
            errors.append(f"{where}: id must look like TC-01")
        elif tid in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(tid)
        name = tc.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{where}: name is required")
        elif len(name) > 255:
            errors.append(f"{where}: name longer than 255 chars")
        if tc.get("priority") not in PRIORITIES:
            errors.append(f"{where}: priority must be one of {sorted(PRIORITIES)}")
        acs = tc.get("acceptanceCriteria")
        if not isinstance(acs, list) or not acs:
            errors.append(f"{where}: acceptanceCriteria must list at least one AC or bug key")
        steps = tc.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{where}: at least one step is required")
            continue
        for j, st in enumerate(steps):
            if not isinstance(st, dict):
                errors.append(f"{where} step {j + 1}: must be an object")
                continue
            for field in ("description", "expectedResult"):
                if not str(st.get(field, "")).strip():
                    errors.append(f"{where} step {j + 1}: {field} is required")
    return errors


# --------------------------------------------------------------------------- API client
class Zephyr:
    def __init__(self, base_url: str, token: str, dry_run: bool):
        self.base = base_url.rstrip("/")
        self.token = token
        self.dry_run = dry_run
        self._fake_id = 0

    def _request(self, method: str, path: str, body: dict | None = None, params: dict | None = None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        if self.dry_run and method != "GET":
            self._fake_id += 1
            print(f"  [dry-run] {method} {path} {json.dumps(body)[:160] if body else ''}")
            return {"id": -self._fake_id, "key": f"DRYRUN-T{self._fake_id}"}
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", f"Bearer {self.token}")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    raw = resp.read()
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    time.sleep(2 ** attempt * 2)
                    continue
                detail = e.read().decode(errors="replace")[:500]
                raise SystemExit(f"Zephyr API {method} {path} failed: HTTP {e.code} {detail}") from None
            except urllib.error.URLError as e:
                raise SystemExit(f"Cannot reach Zephyr API at {self.base}: {e.reason}") from None
        raise SystemExit("Zephyr API rate limit: retries exhausted")

    def folders(self, project_key: str) -> list[dict]:
        out, start = [], 0
        while True:
            page = self._request("GET", "/folders", params={
                "projectKey": project_key, "folderType": "TEST_CASE", "maxResults": 100, "startAt": start})
            values = page.get("values", [])
            out.extend(values)
            if page.get("isLast", True) or not values:
                return out
            start += len(values)

    def ensure_folder_path(self, project_key: str, path: str) -> int | None:
        parts = [p.strip() for p in path.split("/") if p.strip()]
        if not parts:
            return None
        existing = [] if self.dry_run and not self.token else self.folders(project_key)
        parent = None
        for name in parts:
            match = next((f for f in existing if f.get("name") == name and f.get("parentId") == parent), None)
            if match:
                parent = match["id"]
                continue
            created = self._request("POST", "/folders", {
                "parentId": parent, "name": name, "projectKey": project_key, "folderType": "TEST_CASE"})
            existing.append({"id": created["id"], "name": name, "parentId": parent})
            parent = created["id"]
        return parent

    def create_case(self, payload: dict) -> dict:
        return self._request("POST", "/testcases", payload)

    def update_case(self, key: str, payload: dict) -> None:
        if self.dry_run:
            print(f"  [dry-run] PUT /testcases/{key}")
            return
        current = self._request("GET", f"/testcases/{urllib.parse.quote(key)}")
        current.update({k: v for k, v in payload.items() if k not in ("projectKey", "priorityName", "statusName")})
        self._request("PUT", f"/testcases/{urllib.parse.quote(key)}", current)

    def set_steps(self, key: str, steps: list[dict]) -> None:
        items = [{"inline": {
            "description": s.get("description", ""),
            "testData": s.get("testData", ""),
            "expectedResult": s.get("expectedResult", ""),
        }} for s in steps]
        self._request("POST", f"/testcases/{urllib.parse.quote(key)}/teststeps",
                      {"mode": "OVERWRITE", "items": items})

    def link_issue(self, key: str, issue_id: int) -> None:
        self._request("POST", f"/testcases/{urllib.parse.quote(key)}/links/issues", {"issueId": issue_id})


# --------------------------------------------------------------------------- helpers
def to_html(text: str) -> str:
    return (text or "").replace("\n", "<br>")


def build_payload(tc: dict, project_key: str, folder_id, status: str, story_key: str) -> dict:
    labels = sorted({*tc.get("labels", []), story_key, *(["automation-candidate"] if tc.get("automationCandidate") else [])})
    labels = [re.sub(r"\s+", "_", l) for l in labels]  # Zephyr labels cannot contain spaces
    objective = tc.get("objective", "")
    trace = ", ".join(tc.get("acceptanceCriteria", []))
    if trace:
        objective = f"{objective}\n\nCovers: {trace}".strip()
    payload = {
        "projectKey": project_key,
        "name": tc["name"],
        "objective": to_html(objective),
        "precondition": to_html(tc.get("precondition", "")),
        "priorityName": tc["priority"],
        "statusName": status,
        "labels": labels,
    }
    if folder_id is not None:
        payload["folderId"] = folder_id
    return payload


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", required=True, help="test-cases.json produced by generate-test-cases")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--project-key", help="Zephyr/Jira project key")
    ap.add_argument("--folder-path", default="", help='e.g. "Regression/Stories/PROJ-123"')
    ap.add_argument("--issue-id", type=int, help="Numeric Jira issue id of the story to link")
    ap.add_argument("--status", default="Draft")
    ap.add_argument("--region", choices=sorted(BASE_URLS), default="us")
    ap.add_argument("--base-url", help="Override API base URL")
    ap.add_argument("--token-env", default="ZEPHYR_API_TOKEN")
    ap.add_argument("--map-file", help="Where to store local-id -> Zephyr key map (default: zephyr-map.json next to --file)")
    ap.add_argument("--only", help="Comma-separated TC ids to upload (default: all)")
    ap.add_argument("--update", action="store_true", help="Update cases already in the map instead of skipping them")
    ap.add_argument("--dry-run", action="store_true", help="Print what would be sent; no writes")
    args = ap.parse_args()

    path = Path(args.file)
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Cannot read {path}: {e}", file=sys.stderr)
        return 2

    errors = validate(doc)
    if errors:
        print("Validation failed:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"OK: {len(doc['testCases'])} test cases for {doc['storyKey']} are valid.")
    if args.validate_only:
        return 0

    if not args.project_key:
        print("--project-key is required for upload", file=sys.stderr)
        return 2
    token = os.environ.get(args.token_env, "")
    if not token and not args.dry_run:
        print(f"Environment variable {args.token_env} is not set. Create a Zephyr Scale API token "
              f"(Jira > your profile > Zephyr API keys) and set it in your shell; do not paste it in chat.",
              file=sys.stderr)
        return 2

    map_path = Path(args.map_file) if args.map_file else path.with_name("zephyr-map.json")
    mapping: dict = json.loads(map_path.read_text(encoding="utf-8")) if map_path.exists() else {}
    cases_map: dict = mapping.setdefault("testCases", {})

    only = {s.strip() for s in args.only.split(",")} if args.only else None
    client = Zephyr(args.base_url or BASE_URLS[args.region], token, args.dry_run)
    folder_id = client.ensure_folder_path(args.project_key, args.folder_path)

    created = updated = skipped = 0
    for tc in doc["testCases"]:
        tid = tc["id"]
        if only and tid not in only:
            continue
        payload = build_payload(tc, args.project_key, folder_id, args.status, doc["storyKey"])
        existing = cases_map.get(tid)
        if existing and not args.update:
            print(f"- {tid}: already uploaded as {existing['key']} (skip; use --update to overwrite)")
            skipped += 1
            continue
        if existing:
            key = existing["key"]
            client.update_case(key, payload)
            updated += 1
            action = "updated"
        else:
            res = client.create_case(payload)
            key = res["key"]
            created += 1
            action = "created"
            if args.issue_id:
                client.link_issue(key, args.issue_id)
        client.set_steps(key, tc["steps"])
        print(f"- {tid}: {action} {key}  {tc['name']}")
        if not args.dry_run:
            cases_map[tid] = {"key": key, "name": tc["name"]}

    if not args.dry_run:
        mapping.update({"storyKey": doc["storyKey"], "projectKey": args.project_key,
                        "folderPath": args.folder_path, "folderId": folder_id})
        map_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
        print(f"Map written to {map_path}")
    print(f"Done: {created} created, {updated} updated, {skipped} skipped{' (dry run)' if args.dry_run else ''}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
