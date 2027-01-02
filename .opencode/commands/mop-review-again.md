---
description: Repeat this session's last independent Mop review [review session ID]
subagent: false
---

Resume an independent Mop review. Optional review session ID: $ARGUMENTS

Use Code Mode to find the newest review created for this implementation
session. With an explicit ID, fetch only `opencode:///api/session/{id}`.
Otherwise list `opencode:///api/session?parentID=null&archived=false`,
following `cursor.next` as needed, and select by `time.created`.
In both cases require a root session with `metadata.mopReviewFor` exactly
equal to the calling `sessionID`. Never rely on titles or read review messages.
If there is no match, stop and explain. If that review is busy or awaiting
a decision, direct the user there instead of starting another round.

Use `tools.opencode.session.prompt` to send exactly the following text to
that review session. This authorizes another report back to this session.
Forward no other context. Check `delivered` and report the review title,
ID and delivery status. Never create a session or use a subagent.

> Review the current state of the same target using your original review
> instructions. Refresh the diff and relevant files. Independently verify
> each previous finding against the code, then check for new issues and
> regressions. Stay read-only. Resolve any questions with the user here
> before automatically forwarding one concise report to the original
> implementation session. Separate resolved, outstanding and new findings.
> Include evidence for remaining problems and any significant verification gaps.
