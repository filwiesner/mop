# Readability and code review

A long function can be easy to review if each part makes sense on its own. Build on `kotlin.readable`: give
implementation agents feedback they can act on where the code is read. Avoid arbitrary complexity limits and
suggestions to extract a function just to lower a score.

## Possible rules

- **Interleaved calculations.** When pricing and shipping calculations interrupt each other, suggest finishing
  one before starting the other so a reviewer can check them separately.
- **Early declarations.** When unrelated work separates a local value from its first use, suggest declaring it
  closer to that use. Allow intentional snapshots of state.
- **Scattered updates.** When a variable changes several times across unrelated sections, point out which
  updates the reviewer has to piece together to understand the result.
- **Distant decisions.** When a flag carries a decision far from the action it controls, show both places
  and ask whether they can stay together.
- **Avoidable nesting.** When an early exit would let the reader dismiss a condition before a substantial
  block of work, suggest it at the condition.

Only suggest moving code when dependencies, side effects and evaluation order allow it. Distance or nesting
alone is a poor reason to interrupt a review.

## What rules would need to ask

These are sketches. `uses`, `before`, `runs-before` and `leaving` exist today. The new words below are
possibilities to try against examples before adding them to the DSL.

### Where is a value first read?

`uses` matches both `print(x)` and `x = 2`. For a local integer, the first reads `x`, the second writes it,
and `x += 2` does both. Separate `reads` and `writes` would let a rule find the first read in a block:

```
Block has statement First
First reads Variable
not {
  Block has statement Earlier
  Earlier before First
  Earlier reads Variable
}
```

Here `Variable` is a local declared earlier in `Block`. A `statement` would be one immediate step in the
block, so a call nested inside another call wouldn't count as a separate step. To see what's between the
declaration and `First`, a rule could reuse `before` twice:

```
Block has statement Middle
Variable before Middle
Middle before First
```

This gives a rule something concrete to point at. It could also use `at-least` to count intervening
statements without adding a separate way to measure distance.

### Which calculations belong together?

Consider `items → subtotal → tax`. If `tax` only uses `subtotal` directly, `Tax uses Items` misses the
connection. A possible `Tax depends-on Items` would follow intermediate local values too. That would
help a rule tell whether a step in the middle contributes to the result or starts a separate calculation.

### Which value reaches a read?

`runs-before` helps rule out mutually exclusive branches. If two branches both assign `discount`, though,
either assignment might supply the value read after the branches join.

```
Change writes Discount
Use reads Discount
Change reaches Use through Discount
```

Here `reaches` would mean there's a path from that write to that read without another write to `Discount`.
This could help explain scattered updates and distant flags. Naming `Discount` matters when a statement
changes several variables. The engine should distinguish an unknown dependency from one it can rule out.

For nesting, first try the existing `leaving` condition on branches and check what follows the `if`.
Only suggest an early exit when it preserves what runs afterward.
