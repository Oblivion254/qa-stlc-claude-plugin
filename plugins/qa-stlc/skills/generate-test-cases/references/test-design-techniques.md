# Test design techniques (quick reference)

Pick the techniques that fit the rule in the AC; note the one used in each case's `technique` field.

| Technique | Use when the AC has… | How |
|---|---|---|
| **Equivalence partitioning** | Input classes (valid/invalid email, role types) | One case per class; don't test the same class twice |
| **Boundary value analysis** | Numbers, lengths, dates, counts, limits | Test min-1, min, max, max+1 (and min+1/max-1 for critical rules) |
| **Decision table** | Several conditions combining into outcomes | One case per meaningful rule column; collapse "don't care" columns |
| **State transition** | Statuses, workflows, lifecycle | Cover every valid transition once + key invalid transitions |
| **Use case / scenario** | A user journey | Main flow + each alternate/exception flow |
| **Error guessing** | Experience-based risk | Empty input, whitespace, special chars, double submit, back button, session timeout, concurrent edits |
| **Pairwise** | Many independent parameters (browser × locale × role) | Cover all pairs instead of all combinations |
| **Regression (bug-based)** | Linked bugs | Reproduce the bug's steps; expected = fixed behaviour |

## Types (`type` field)
Functional, Negative, Boundary, Security, Accessibility, Performance, API, Integration, UI, Regression.

## Quality checklist for each case
- One behaviour per case; title says the behaviour and the condition.
- Preconditions state data and user state explicitly.
- Each step has one action; expected results are observable and specific (text, value, status code).
- Test data is concrete but synthetic.
- Traces to at least one AC or bug.

## Security quick checks (only if the story touches auth, input, files, or permissions)
- Access the feature as an unauthorized role / logged-out user.
- Tamper with IDs in URLs or payloads (IDOR).
- Script/HTML in text inputs is rendered escaped.
- File upload: wrong type, oversized, double extension.
