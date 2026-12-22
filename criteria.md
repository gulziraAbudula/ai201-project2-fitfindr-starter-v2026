# Acceptance criteria — FitFindr

Five criteria that say what "working" means for this agent, written in unit 3
**before** any results existed.

An acceptance criterion names a target: a number, a count, a rate, or something
a person could plainly observe. *"The agent handles errors"* is an opinion.
*"When search returns nothing, the agent stops before calling the second tool,
in 5 of 5 tries"* is a criterion.

Under each one, write a sentence or two on **why that target** and not a
stricter one. A reason that says something about your tools, your loop, or the
data earns credit; *"80% seemed reasonable"* does not.

> Missing your own targets next unit costs you nothing. Setting a target so
> easy you can't miss it does.

**Two are written for you. You write three.**

---

## 1. A matching query completes all three tools

Given a query that matches at least one listing, the agent completes all three
tool calls and returns a fit card — in at least 4 of 5 tries.

**Why this target:**
This target is 4 of 5 instead of 5 of 5 because the search uses keyword matching,
and not every way of wording a query may match the listing text. It gives the
agent a chance to miss one awkward query while still being reliable overall.

---

## 2. An impossible query stops before the second tool

Given a query that matches no listings, the agent stops before calling
`suggest_outfit` and returns a message naming what to change — 5 of 5 tries.

**Why this target:**
This path should work 5 of 5 times because an empty search result is a clear
branch in the planning loop. It should stop right away instead of passing an
empty item to the other tools. This behavior does not depend on the model,
so there is less room for an uncertain result.

---

## 3. Something about state

For a successful run, the item stored in `session["selected_item"]` must have the
same `id` as the first item in `session["search_results"]`, and that same item
must be the `new_item` passed to `suggest_outfit` — in 5 of 5 tries.

**Why this target:**

This check needs to pass every time because a search result should not change
when it moves to another tool. The planning loop is the same for every run, so
there should be no mismatch between the selected item and the item used for the
outfit.

---

## 4. Something about the fit card

For 5 different tries using the same item and outfit, each fit card must be
two-to-four sentences and must include the item title, price, and platform —
in at least 4 of 5 tries.

**Why this target:**

The model may use different words each time, so the cards do not need to be
identical. They should still be useful and readable. Allowing one miss leaves
room for a model response that is a little off, while 4 of 5 tries should catch
missing details or captions that are clearly too long.

---

## 5. Your choice

When `max_price` is set to 30, every listing returned by `search_listings` must
have a `price` that is 30 dollars or less — in 5 of 5 tries.

**Why this target:**

The price ceiling should be checked before the item is suggested or turned into
a fit card. This is a clear, countable result, and the search should respect
the user's limit consistently.

---

<!-- ─────────────────────────────────────────────────────────────────────────
     UNIT 4 — read this before you change anything above.

     If a criterion turns out to be BROKEN rather than merely unmet, you can
     revise it, and that earns credit. But never delete or edit the original
     line. Add the revision underneath it, like this:

         ## 4. Something about the fit card

         The fit card is different every time.

         **Why this target:** ...

         > **Revised in unit 4:** For 5 different items, the 5 fit cards share
         > no opening sentence.
         >
         > **Why revised:** "different" wasn't checkable — two cards that
         > differed by one word still counted. The new version is something I
         > can actually score.

     That's a revision because the criterion couldn't be MEASURED.

     Lowering a target because you missed it is not a revision, and it costs
     you the point:

         ✗ "I said the empty search stops it 5 of 5 times, but I got 3 of 5,
            so 3 of 5 is more realistic."

     A number you missed stays where it is, gets diagnosed, and gets a fix
     attempted. That's where the points are.
     ───────────────────────────────────────────────────────────────────────── -->
