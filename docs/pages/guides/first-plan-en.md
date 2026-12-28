# Your first PlanGate plan

[Documentation home](../../index.md) · [日本語の手順](./first-plan.md) · [日本語の設計解説](../explanation/product/architecture.md)

A customer received the same notification twice. Can you turn that report into a plan that prevents duplicates while preserving legitimate messages?

Start signed in to Claude Code or Codex with the PlanGate marketplace registered. Have Git and a POSIX shell ready. The separate sample below needs Node.js 22 or later. Aim to check three files within ten minutes of starting the exercise. Complete initial setup and sign-in before timing.

## Create a disposable project

Start the timer here. Keep it running through any extra setup in the practice directory. Record that setup time separately and report both total and adjusted times. Use the total for the ten-minute target. Use a fresh directory for each tool.

```sh
work=$(mktemp -d) || exit 1
cd "$work" || exit 1
git init -q
pwd
mkdir -p docs/working/TASK-0001
cat > docs/working/TASK-0001/pbi-input.md <<'PBI'
# Prevent duplicate notifications

Deduplicate by event ID within one deliver call (one batch).
Use an in-memory array. Exclude external APIs, persistence and concurrency.

- AC-1: Within one call, A,A yields A and A,B,A yields A,B in that order.
- AC-2: A,B yields A,B even when both messages have identical text.
- AC-3: Two calls in the same process with A in each yield A then A (A,A total).
PBI
```

## Choose one interactive session

**Claude Code.** Run `claude plugin list` here. A local installation in another project does not carry over. If needed, run `claude plugin install plangate@plangate --scope local` here and check the list again. Start `claude`. If the command is missing, check `/plugin` and restart.

**Codex.** Run `codex plugin list` here. If only the marketplace is registered, run `codex plugin add plangate@plangate` and confirm the plugin is enabled. Start a fresh `codex` session.

Paste the following into the interactive input box. In Claude Code, prefix it with `/plangate:ai-dev-plan` and a space.

```text
Use PlanGate's ai-dev-plan to read docs/working/TASK-0001/pbi-input.md.
Write only plan.md, todo.md and test-cases.md in that same directory.
Write in English. Stop after planning. Do not approve or implement anything.
```

Check write requests against those three paths. Answer clarification questions from the PBI. If interrupted, check the working directory and permissions, inspect existing files and request only missing work.

## Check the plan

Exit the session and run this in the same project root.

```sh
for file in plan.md todo.md test-cases.md; do
  test -s "docs/working/TASK-0001/$file" && echo "OK $file" || echo "Missing or empty: $file"
done
git status --short -uall
```

Record elapsed time when all three show OK. Inspect the files before handing them off.

- Does the plan reset the set of sent IDs on each call?
- Does the task list reproduce the bug before verifying the fix?
- Do the tests cover all three criteria, including the delayed retry and separate calls?

Stop before approval. Investigate unexpected implementation or approval files. Hand off the PBI, the three files and any gaps. If you added a Claude local install solely for this exercise, remove it here with `claude plugin uninstall plangate@plangate --scope local --keep-data` and check the list again.

## Run the separate worked example

In a separate terminal, fetch the pinned example into a new directory. Only git clone needs network access. The sample sends messages to an array.

```sh
sample=$(mktemp -d) || exit 1
git clone --quiet --no-checkout https://github.com/s977043/PlanGate.git "$sample" || exit 1
cd "$sample" || exit 1
git checkout e987fec8a194ed84c88395fcfc5ce229ebd828ba -- examples/notification-retry || exit 1
node examples/notification-retry/smoke.mjs
```

Expect exit code 0 and these five lines.

```text
before: reproduced A,A
after: AC-1 A
after: AC-2 A,B
after: delayed retry A,B
after: AC-3 separate batches A,A
```

The first line reproduces the bug. The delayed retry checks AC-1 when another ID intervenes. The final two A notifications are intentional. Record the SHA in the checkout command (the path checkout leaves HEAD unchanged), Node version, command, output and exit code separately from the planning exercise.

## Architecture and approval boundaries

Phase 0 may omit planning and gates. This exercise stops at planning. The plugin alone ships no enforcement hooks. For guarded execution, verify hook wiring and actual blocking in the target project first.

- **Human C-3** authorizes implementation in guarded ai-dev after plan review (C-1 and C-2 where applicable). Verify that the approval record matches the current plan.
- **C-3'** applies only to eligible ai-loop runs. AUTO_APPROVED records provenance, HUMAN_ESCALATED requires Human C-3, and BLOCKED stops execution. This exercise grants none of these permissions.
- **Human C-4** covers final PR approval and merge. Passing tests or reaching MERGE_READY still leaves that decision with a human.

Engineering maintainers update both language versions together when the exercise, gates or sample changes. Recheck rendered links and rerun the sample before updating the pinned [Japanese architecture](https://github.com/s977043/PlanGate/blob/e987fec8a194ed84c88395fcfc5ce229ebd828ba/docs/pages/explanation/product/architecture.md) and [Japanese quickstart](https://github.com/s977043/PlanGate/blob/e987fec8a194ed84c88395fcfc5ce229ebd828ba/docs/pages/guides/first-plan.md).
