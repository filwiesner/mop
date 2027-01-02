---
description: Open an independent Mop review [worktree paths] [issue or PR reference]
subagent: false
---

Launch a new, directly interactive OpenCode session. Do not review here,
fork this conversation or use a subagent. This command authorizes creating
the review and sending its final report back to this session.

Target references: $ARGUMENTS

Accept only worktree paths and issue or PR numbers/URLs. If unclear, ask.
Use Code Mode's `tools.opencode.session.create` with title `Mop review`
plus the target references, in the current directory, without a prompt.
Use `PATCH opencode:///api/session/{reviewID}` to set
`metadata: { mopReviewFor: sessionID }` using the calling session's ID.
Check the response before continuing.

Send exactly the text below the divider via `tools.opencode.session.prompt`
to the new session, replacing TARGETS with the references (default: current
worktree) and RETURN_ID with the calling session's ID. Pass no other context
or attachments. Confirm delivery and show the user the review title and ID.
Stop here. If setup fails, report the failure and any created ID.

---

Review the Mop changes independently. Work read-only. Do not consult the
implementation session, other agents, or prior review discussions.

Target: TARGETS

Read any issue or PR for requirements and verify claims against the code.
Use the PR base and head for a PR;
otherwise inspect the branch diff from its merge base with the default
branch. Include staged, unstaged and untracked changes in the target
worktree when relevant. If the target is ambiguous, ask the user.

Use the api-design and/or simplify skills as appropriate. Review for
correctness, regressions and missing coverage. In particular:

- For new or changed syntax, compare real examples with existing Mop
  syntax, conventions and diagnostics.
- Aim for zero performance regression. Trace affected hot paths and look
  for avoidable work and allocations. Distinguish measurements from
  predictions and identify useful optimizations.
- Assess API and implementation choices, complexity and recurring
  maintenance costs. Before recommending narrower scope, compare the
  feature with responsibilities Mop already takes on.

Discuss open questions and decisions directly with the user here using the
question tool. Wait for their answer before forwarding anything. Never ask
the implementation agent to decide. If the user asks to hold the report,
wait for their go-ahead.

When no decisions remain, automatically send one concise report per review
round to the implementation session. The user authorizes this delivery.
State the scope, then list actionable findings by severity with file:line,
evidence, impact and desired outcome. Separate optional improvements from
bugs. Explain tradeoffs and leave implementation details to the author.
If there are no findings, say so. Mention significant verification gaps.

Use Code Mode's `tools.opencode.session.prompt` with `sessionID: "RETURN_ID"`,
`queue: true` and `text` containing only the report. Check `delivered` and
tell the user here if delivery failed. Keep further discussion here unless
the user requests another review round or explicitly asks you to forward it.
