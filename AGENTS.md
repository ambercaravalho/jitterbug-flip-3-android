# Agent operating rules

This repository researches the stock Android firmware of the Jitterbug Flip 3 (TCL T440G): how the phone boots, how its firmware can be read, run or modified, and whether any of it can be adapted to the TCL Flip 4 5G (T440W) from [tcl-flip-4-android](https://github.com/ambercaravalho/tcl-flip-4-android). Evidence and recoverability take priority over completing a device experiment.

## Required reading

Before proposing device actions, read:

1. [the docs index and current status](docs/README.md)
2. the latest relevant finding in `docs/findings/`
3. the applicable page in `docs/reference/`, starting with [device identity](docs/reference/device-identity.md)
4. the applicable procedure in `docs/runbooks/`, if one exists

The T440W project's tooling, loader and procedures are for a Qualcomm phone. Do not apply them to the T440G, which is very likely MediaTek.

## Session discipline

- Use one `docs/findings/YYYY-MM-DD-NN-slug.md` file per research/device session, based on `docs/findings/SESSION_TEMPLATE.md`.
- Record starting state before changing anything: mode, slot, fingerprints, exact flashed images, backup state, ADB/root state, and current symptom.
- Change one experimental variable at a time.
- Separate direct observation, inference, and unverified hypothesis.
- Record negative results and process mistakes; do not silently remove them.
- Completed findings are historical. Correct them with a dated addendum or a linked later session, not a rewrite that erases the original conclusion.
- End with exact device state, modified sectors/partitions, rollback path, and the smallest safe next step.

## Non-negotiable device gates

- Confirm the user's current device mode and outcome between risky or state-changing steps, including reboots into other modes.
- Do not assume the SoC, boot chain or partition layout from the model number or from the T440W. Establish each from evidence on this phone before relying on it.
- No writes of any kind (storage, preloader, BROM, fastboot, recovery or ADB) until the SoC, the partition layout and a verified full backup of the same phone are established and recorded.
- Every preloader or BROM interaction is read-only and is confirmed with the user before it runs. Review any new low-level tool, and record its version and source hash, before first use.
- Never select "Wipe data/factory reset" in recovery.
- Never trust tool success text. Read back and compare every write before reboot.
- Never infer root/debug state from image contents. After each boot verify the live state the planned diagnostic depends on. Stock ADB currently refuses every service.
- Stop and document contradictory evidence instead of forcing the next step.

## Repository hygiene

- Preserve unrelated working-tree changes and ignored/private artifacts.
- Keep durable facts in `docs/reference/`, procedures in `docs/runbooks/`, and outcomes in `docs/findings/`.
- Keep backups, dumps and captures under the ignored `artifacts/` and `evidence/` directories. Never commit images, serials, IMEI numbers or logs that contain them.
- Check prior disproven assumptions before repeating an experiment.

## Writing

- Never hard-wrap prose at 80 columns or any other width. Write each paragraph and each list item on a single line, in Markdown files, release notes, issue and pull request bodies, and comments. GitHub renders single newlines in release notes, issues and comments as visible line breaks.
- Put newlines only between paragraphs, list items, headings, table rows and lines of code.

## GitHub issues and pull requests

All work is tracked in GitHub issues on `ambercaravalho/jitterbug-flip-3-android`. Pass `-R ambercaravalho/jitterbug-flip-3-android` to every `gh` command.

- Find or open the issue before starting work. File newly discovered deficits as new issues instead of widening the current scope.
- Never push to `main`. Work on a branch named `<type>/<issue>-<slug>` and open a pull request that says `Fixes #N` or `Refs #N`. `main` requires a pull request with passing CI and accepts squash merges only.
- Update the issue as work progresses: decisions, the findings file for each device session, negative results, and scope changes.
- Close an issue only through a merged pull request or with a comment that gives the verification evidence. Close as not planned only with a stated reason. Leave unfinished issues open with their current status.
- Label issues that need device writes or experiments `device-risk`; the device gates above apply to them.
- Record user-visible changes under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md) in the same pull request.
- Never move or delete tags.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contributor workflow.
