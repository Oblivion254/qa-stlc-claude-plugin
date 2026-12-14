# Changelog

Bump `version` in both `plugins/qa-stlc/.claude-plugin/plugin.json` and
`.claude-plugin/marketplace.json` for every release, and tag it (`git tag v1.1.0`), so testers
get the update with `/plugin marketplace update qa-stlc-marketplace`.

## 1.0.0 — 2026-12-14
- Initial release: fetch-jira-story, generate-test-cases, upload-to-zephyr, generate-automation,
  raise-pr, review-pr and the stlc-workflow orchestrator.
- Atlassian and GitHub connectors; Zephyr Scale Cloud upload script.
