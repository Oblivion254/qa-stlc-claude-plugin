---
name: upload-to-zephyr
description: Upload the generated test cases for a Jira story to Zephyr Scale Cloud — creates the folder, test cases and steps, links them to the Jira story, and records the Zephyr keys for traceability. Use when a tester says "push test cases to Zephyr", "upload to Zephyr", "sync tests to Zephyr" or after generate-test-cases.
---

# Upload test cases to Zephyr Scale

Input: `.stlc/<KEY>/test-cases.json` and `.stlc/<KEY>/story.json`.
Output: test cases in Zephyr Scale + `.stlc/<KEY>/zephyr-map.json` (`TC-01 → PROJ-T123`).

The upload is done by the bundled script (Python 3.8+, standard library only):
`${CLAUDE_PLUGIN_ROOT}/skills/upload-to-zephyr/scripts/zephyr_upload.py`

## 1. Check prerequisites

1. `test-cases.json` exists; if not, run the `generate-test-cases` skill first.
2. Read `zephyr` settings from `.stlc/config.yaml` (project_key, region, root_folder, default_status,
   token_env). Ask only for what's missing.
3. The token env var (default `ZEPHYR_API_TOKEN`) must be set. Check with a command that does not print
   it, e.g. `python -c "import os;print(bool(os.environ.get('ZEPHYR_API_TOKEN')))"`.
   If it's missing, tell the user how to create a Zephyr Scale API token (Jira → profile → *Zephyr API
   keys*) and set it in their shell or OS environment. **Never ask them to paste the token into chat.**
4. Get the Jira numeric issue id from `story.json` (`id`) for linking.

## 2. Dry run, then confirm

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/upload-to-zephyr/scripts/zephyr_upload.py" \
  --file .stlc/<KEY>/test-cases.json \
  --project-key <PROJECT> --region <us|eu> \
  --folder-path "<root_folder>/<KEY>" \
  --issue-id <JIRA_ISSUE_ID> --status <default_status> \
  --token-env <token_env> --dry-run
```

Show the user: how many cases will be created vs skipped, the target folder, and the story link.
Uploading writes to a shared test-management system, so **ask for a clear yes** before the real run.

## 3. Upload

Run the same command without `--dry-run`.
- Already-uploaded cases (present in `zephyr-map.json`) are skipped. To push edits, rerun with
  `--update` (optionally `--only TC-03,TC-07`) after confirming with the user.
- On HTTP 400 about priority/status names, the Zephyr project uses custom names: ask the user for the
  right ones and map them (e.g. `--status "Approved"`); for priorities, edit the JSON values.
- On 401/403: token wrong, expired, or lacks project access.

## 4. Report

Table of `TC id → Zephyr key → name`, the folder, and confirmation that the cases are linked to the story.
Then offer `/qa-stlc:generate-automation <KEY>` for the `automationCandidate` cases.

## Notes
- Only Zephyr Scale **Cloud** is supported by the script. For Zephyr Squad or Zephyr Scale Server/DC,
  export `test-cases.md`/CSV and tell the user it needs a different importer.
- The script never prints the token and makes no changes in `--dry-run` / `--validate-only` mode.
