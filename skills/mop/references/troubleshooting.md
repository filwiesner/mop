# Troubleshooting a rule

Start with `mop version` and `mop show NAME` in the project. Check that the rule you edited is the one the project
loads. If that fails, run `mop test FOLDER` on the folder with the rule and its matchers.

## The rule won't load

| Message | Check |
|---|---|
| `this can never be true` | Find the first use of the name. Does that kind have the [part](writing-rules.md#what-has-which-parts) you ask for? A function has parameters; a call has arguments. |
| `first used inside` | Keep a name introduced inside `not` or `at-least` in that block. To test something about a known function, find the function outside the block first. |
| `there is no matcher called` | Check `mop list`, spelling, and config order. Shared matchers must come before the rules that use them. A private matcher works only in its own file. |
| `unknown verb` | Check `mop verbs` for the installed version. `resolves-to` came after 0.2.3, and so did `nullable` after `typed` and `returns`. `inferred` is gone since then: [what to write instead](writing-rules.md#easy-mistakes). For a matcher, check its spelling and parentheses. |
| `there are no .mop files` | Check each configured folder. With 0.2.3, add the first rule before adding its folder to `.mop/config`. |

If the message points at `warning at Exit`, check whether `Exit` only occurs inside `any`. See the
[Swift example](../examples/early-exit.mop) for how to give both alternatives the same output.

## The rule loads but misses code

1. Run `mop check . --all` in a scratch project. A changed-lines check can hide a finding. Check the project's
   language versions, optional rules, ignores and any `not fully checked` messages.
2. Pick one missed function. Start with a broad query and add one condition at a time:

   ```sh
   mop find . 'Fun is function' 'Fun named "checkout"' --show Fun
   mop find . 'Fun is function' 'Fun named "checkout"' 'Fun contains call Check' --show Check
   ```

3. Inspect `mop facts FILE` where the result first differs. Check `named` against `written`, and whether the thing
   you want is a `reference` or a `call`. A `receiver` or `default` needs [special handling](writing-rules.md#easy-mistakes).
   A type written as an alias is only `named` after the alias. `typed` and `resolves-to` also know what it stands for.
4. If the rule follows calls, test with the caller and helper in separate files. In 0.2.3 and older, a cross-file
   matcher can miss findings or produce `far 0` even when its examples pass. Update `mop`, or keep the two-file
   reproduction and report the limitation. Replacing `calls` with `named` can match an unrelated function.

## The rule finds good code too

- **A different call triggers it.** Put all the conditions describing the absent call inside one `not` block.
  Compare the two functions in the [Kotlin example](../examples/missing-check.mop).
- **A name comes from an unrelated function.** Check that every alternative in `any` finds that name. For
  `runs-before`, require the same function to contain both things.
- **Only namesakes trigger it.** Try a different receiver and a parameter with the same name. `uses` can match
  both. See [easy mistakes](writing-rules.md#easy-mistakes).
- **A type alias triggers it.** `typed` and `returns` look at what the alias stands for. To ask for the
  name in the code, use `Thing has type Type` and `Type named "Name"`. For a `?` in the code, use `Thing is nullable`.

Add the smallest example of the false positive as `good` and keep a similar `bad` example. Run `mop test` and the
original check again. If the two cases look identical in `mop facts`, describe what the rule can't distinguish.
