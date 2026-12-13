# Hermes Goal Auto Draft

[![CI](https://github.com/isyuricunha/hermes-goal-auto-draft/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/isyuricunha/hermes-goal-auto-draft/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/isyuricunha/hermes-goal-auto-draft)](https://github.com/isyuricunha/hermes-goal-auto-draft/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Native Hermes goal drafting with scoped, outcome-oriented verification.

A standalone extension for [Hermes Agent](https://hermes-agent.nousresearch.com/).
No core patches, new model calls, or verdict overrides.

## Purpose and use cases

Turn a plain-language objective into a clearer native goal-drafting request, preserving explicit contracts and control commands. Encourage observable outcomes rather than completion claims, without adding model calls beyond native drafting.

Typical use cases:

- Draft a goal for a bug fix with meaningful verification criteria.
- Define a migration outcome with scope, constraints and rollback expectations.
- Clarify deliverables before a multi-turn autonomous engineering task begins.

## Installation

Requires Hermes Agent 1.0.0 or a compatible later 1.x release exposing the declared native hooks. No additional Python dependencies. The offline drafting suite has passed on Hermes 1.0.3.

```bash
hermes plugins install isyuricunha/hermes-goal-auto-draft --enable
hermes plugins doctor --ci goal-auto-draft
```

Follow the native activation report. Start a new session if Hermes reports deferred activation; restart an existing gateway only when idle if required.
For existing manually installed plugins, back up the directory and follow the
native installation workflow; do not force-replace an unrelated installation.

## Update and removal

```bash
hermes plugins update goal-auto-draft
hermes plugins disable goal-auto-draft
```

Follow the native activation report after updating or disabling. Restart an existing gateway only when idle if required. Disabling
does not change active goal contracts. See the
[official plugin documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins)
for install, update, and removal controls.

## Why this exists

A completion contract should prove the requested outcome, not a proxy that
accidentally contradicts it. For example, removing a runtime dependency does
not necessarily require deleting its name from a historical migration or a
negative regression test. Conversely, an explicit requirement for literal
absence must remain authoritative.

For QA, audits and investigations, verification should demonstrate coverage and
findings using the actual project and tools. A missing named test framework is
not itself a blocker: use an authorized equivalent, including native browser
checks or focused scripts. The drafting policy avoids inventing commands,
frameworks, artifacts or restrictions, and reserves stops for genuine blockers
or required authorization. The native judge still evaluates the contract; inspect
and correct an unsuitable draft through the documented goal commands.

Drafts should account for every explicit deliverable and prerequisite, including
skill loading, and preserve user-specified checks. Unspecified constraints and
boundaries should remain empty rather than becoming new restrictions. The agent
should discover project details and try authorized alternatives before asking
for clarification. This is drafting guidance, not deterministic validation of
model output; review the generated contract when precision matters.

## How it works

The native gateway `pre_gateway_dispatch` hook turns a plain objective into
the native `/goal draft` command. For shorter objectives, the plugin appends
clearly labeled drafting guidance for scoped, outcome-oriented verification.
Hermes still creates the contract, executes the task and judges completion.

| Input | Behavior |
| --- | --- |
| `/goal draft Remove an obsolete integration` | Draft a native contract with guidance |
| `/goal draft Replace a dependency` | Guide native drafting |
| `/goal status`, `/goal resume`, `/goal gate list`, `/goal add`, `/goal remove`, `/goal subgoals` | Unchanged |
| Inline completion contract | Unchanged |
| `/goal -- pause the cron` | Unchanged (verbatim escape) |
| Long objective | Native drafting without appended guidance |

## Example

Send the following in a supported messaging gateway:

```text
/goal draft Remove active dependencies on an obsolete SDK while preserving existing functionality, regression tests and applied migrations.
```

Review the generated contract using `/goal show`. A useful verification
criterion checks the active dependency graph, imports and runtime behavior
and runs the documented regression suite. Retain explicit preservation
requirements. If a contract is inappropriate, correct it through native
goal commands rather than circumventing it.

## Scope and limitations

- Gateway only; direct CLI and TUI calls do not pass through this hook.
- Guidance appears in the goal headline because the rewrite hook does not
  expose a separate drafting-metadata field.
- If the guided objective exceeds 2,000 characters, native drafting is used
  without extra guidance.
- The plugin does not guarantee the draft model produces a correct contract.
- Explicit contracts and control commands are not rewritten; repeated
  rewrites are idempotent.
- No new tools, persistent storage, network requests or inference are added
  by the plugin itself.

## Troubleshooting

If drafting does not occur, confirm the plugin is enabled in the active
profile, restart the gateway when idle, and check `hermes plugins doctor`.
A missing auxiliary model can still cause the native draft command to fail.
The plugin cannot override that behavior.


## Development

```bash
python3 -B -m unittest discover -p 'test*.py' -v
hermes plugins doctor --ci .
```

The automated tests use temporary fixtures and do not require a model API
key or an active gateway. GitHub Actions tests Python 3.10 through 3.14.
Releases use Conventional Commits and Semantic Release (`@semantic-release/core`), with the
plugin manifest and project version kept in sync.

## Security and license

See [SECURITY.md](SECURITY.md). Licensed under the [MIT License](LICENSE).

Hermes 1.0 reserves `add`, `remove`, and `subgoals` as control verbs. Use `/goal draft <objective>` when an objective starts with one of these words, or `/goal -- <objective>` for a verbatim goal.

## Release automation

After the test jobs pass on `main`, the workflow runs `@semantic-release/core` with locked dependencies under `release/`. Conventional Commits determine the next stable version. A release updates the version stamps and changelog, then verifies the Git tag and GitHub release. CI and documentation changes alone do not require a version bump.

Run `node --test release/manifest.test.mjs` from the checkout root with Node.js 26 to check version handling without publishing. After a release, fast-forward a clean development checkout with `git pull --ff-only`. Update the installed plugin separately with `hermes plugins update goal-auto-draft`.

If publication stops after a version commit, compare the tested commit, changelog, tag, Git notes and GitHub release before retrying. Restore only missing artifacts from the verified release commit. Never move a published tag.
