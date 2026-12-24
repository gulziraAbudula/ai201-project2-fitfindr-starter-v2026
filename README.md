# FitFindr

> ### 👋 Start here
>
> **New to this repo? Read [RUNNING.md](RUNNING.md) first** — setup, every
> command, and what to do when something breaks.
>
> Once `python test.py` passes:
>
> ```bash
> python app.py listings --full -n 6      # read the data (Milestone 1)
> python app.py fields                    # what you can filter on
> python app.py ask 'vintage graphic tee under $30'
> ```
>
> All three tools are stubs, so that last command will do nothing useful yet.
> That's the starting position.
>
> **The rest of this file is your submission.** Fill it in as you go.

---

<!-- ─────────────────────────────────────────────────────────────────────────
     HOW TO USE THIS FILE

     This is your submission. Fill each section in as you finish the milestone
     it belongs to — don't leave it all to the end.

     Unit 3 asks for the first five sections. Unit 4 adds the five below them.
     Leave the unit 4 sections alone until then; they're here so you know
     what's coming.

     Everything is pasted as TEXT. No screenshots, no images, no video links.
     A typed block of output gets full credit; a picture of the same output
     gets none.
     ───────────────────────────────────────────────────────────────────────── -->

<!-- ═══════════════════════ UNIT 3 — THE BUILD ═══════════════════════ -->

## What This Does

<!-- Three or four sentences: what a user asks for, and what they get back. -->

FitFindr lets a user describe a thrifted clothing item in plain language,
including details such as size or a maximum price.
The app searches thrift listings and returns the best matching item.
It then suggests one or two outfits using the new item and pieces from the
user's wardrobe, and creates a short social-media fit card for the look.
If the search finds nothing, it stops and asks the user to adjust the
description, size, or budget.

---

## Tool Inventory

<!-- Four lines per tool. This is worth 2 points and it's the single most
     common place students lose them.

     "Returns a list" earns NOTHING. The description has to say what is IN
     the list.

     The empty case isn't optional either — it's the thing your loop branches
     on, and if you don't decide it here you'll discover it as a crash in
     Milestone 5. -->

### `search_listings`

- **What it does:** Looks through the thrift listings for items that match the user's keywords. It can also check the size and highest price.
- **Inputs:** `description` (str), `size` (str | None), `max_price` (float | None)
- **Returns:** A list of matching listing dictionaries, ordered from the best match to the lower matches. Each dictionary includes `id`, `title`, `description`, `category`, `style_tags`, `size`, `condition`, `price`, `colors`, `brand`, and `platform`.
- **When it has nothing:** It returns an empty list (`[]`), not `None` or an error.

### `suggest_outfit`

- **What it does:** Uses the chosen thrift item and the user's wardrobe to suggest one or two outfits.
- **Inputs:** `new_item` (dict), `wardrobe` (dict)
- **Returns:** A non-empty string containing outfit suggestions that use the new item and, when possible, pieces from the wardrobe.
- **When it has nothing:** If the wardrobe is empty, it returns general styling advice for the new item instead of an empty string.

### `create_fit_card`

- **What it does:** Turns an outfit suggestion and a thrift listing into a short caption for a social media post.
- **Inputs:** `outfit` (str), `new_item` (dict)
- **Returns:** A two-to-four sentence caption that mentions the item, its price, the platform, and the specific vibe.
- **When it has nothing:** If `outfit` is empty or only contains spaces, it returns a descriptive message instead of trying to create a caption.

---

## Planning Loop

<!-- Your branch rule, stated as a rule — the condition AND both paths — plus
     the file and function that holds it.

     Like this:
       "If search_listings returns an empty list, put a message in the session
        and stop. Otherwise take the first result and go to suggest_outfit."
        — agent.py::run_agent

     The grader checks your code against what you claim here, so the file and
     function have to be real. -->

**Branch rule:**

If `search_listings` returns an empty list, put a helpful message in
`session["error"]` telling the user to change their size, price, or description,
then stop the loop. Otherwise, take the first result and continue to
`suggest_outfit` and then `create_fit_card`.

**Where it lives:** `agent.py::run_agent`

**How the query is parsed:** Using regular expressions (regex). The code will look
for a maximum price after words like "under" or "$", find a size with a common
size pattern, and use the remaining text as the description.

**What moves through the session:** The loop starts with `query`, `wardrobe`, and
an empty `parsed` dictionary. It then adds the parsed `description`, `size`, and
`max_price`, followed by `search_results`. If a match is found, it stores the
first item as `selected_item`, saves the outfit in `outfit_suggestion`, and
finishes with the caption in `fit_card`. If there are no matches, it stores a
helpful message in `error` and does not fill the later fields.

---

## Sample Run

<!-- Two things go here.

     1. One FULL query and its output, pasted as text.
     2. Your three per-tool terminal tests — the command and what it printed. -->

**One full query**

```
$ python3 app.py ask 'vintage graphic tee under $30'

  Found:    Y2K Baby Tee — Butterfly Print — $18.0 on depop

  Outfit:   Here are two wearable outfit suggestions using the Y2K butterfly baby tee and your existing wardrobe:

**1. Y2K Streetwear Vibe**
*   **Bottoms:** Baggy straight-leg jeans (dark wash)
*   **Outerwear:** Black cropped zip hoodie
*   **Shoes:** Chunky white sneakers
*   **Accessories:** Black crossbody bag
*   **Vibe:** Effortless 2000s off-duty model. The cropped baby tee balances the oversized fit of the high-waisted baggy jeans, finished with sporty layers.

**2. Casual Vintage Vibe**
*   **Bottoms:** Wide-leg khaki trousers
*   **Outerwear:** Vintage black denim jacket
*   **Shoes:** Chunky white sneakers
*   **Accessories:** Brown leather belt, Black crossbody bag
*   **Vibe:** Retro-casual with a mix of earthy tones and soft pastels. Tuck the baby tee into the trousers with the brown belt, throwing on the slightly cropped denim jacket to tie it together.

  Fit card: Channel total off-duty model energy with this Y2K Baby Tee — Butterfly Print, featuring the cutest pink and purple graphics. I love styling it with baggy dark-wash jeans and a cropped hoodie for an effortless streetwear vibe. Snag this vintage gem for just $18.00 over on my Depop shop!

2 model calls this session, 843 prompt + 286 output tokens
```

**The three tools, tested one at a time**

```
$ python3 -c "from tools import search_listings; print([(x['id'], x['title'], x['price']) for x in search_listings('graphic tee', max_price=30)])"
[('lst_006', 'Graphic Tee — 2003 Tour Bootleg Style', 24.0), ('lst_002', 'Y2K Baby Tee — Butterfly Print', 18.0), ('lst_033', 'Vintage Band Tee — Faded Grey', 19.0), ('lst_017', 'Mesh Long-Sleeve Top — Black', 15.0), ('lst_015', 'Vintage Graphic Hoodie — Faded Black', 26.0), ('lst_011', 'Low-Rise Cargo Pants — Khaki', 27.0), ('lst_012', 'Oversized Crewneck Sweatshirt — Vintage Navy', 20.0)]
```

```
$ python3 -c "from tools import suggest_outfit; from utils.data_loader import load_listings, get_example_wardrobe; print(suggest_outfit(load_listings()[0], get_example_wardrobe()))"
Here are two easy, wearable outfits featuring your new vintage Levi's 501s and pieces from your wardrobe:

1. Casual Streetwear: Pair the 501s with the white ribbed tank top, oversized grey crewneck sweatshirt, chunky white sneakers, and black crossbody bag.
2. Edgy Vintage: Wear the 501s with the white ribbed tank top and vintage black denim jacket. Add the brown leather belt, black combat boots, and black crossbody bag.
```

```
$ python3 -c "from tools import create_fit_card; from utils.data_loader import load_listings; print(create_fit_card('jeans and white sneakers', load_listings()[0]))"
These Vintage Levi's 501 Jeans in medium wash bring that effortless, lived-in feel to your everyday streetwear rotation. They feature gorgeous natural fading at the knees without any rips or stains, keeping the silhouette timeless. Pair them with a crisp tee and fresh white sneakers for the ultimate casual vibe. Grab this classic denim staple for just $38.00 right now on my Depop!
```

---

## How I Used AI

<!-- Two specific moments. What you asked, what came back, what you changed.

     "I used Claude to help me code" is not enough.

     "I gave Claude my search_listings spec. It returned None on no match
     instead of an empty list, so I changed it" is the level we want. -->

**Moment 1**

- *What I asked for:* Help making the tool descriptions and acceptance criteria in my README simple and clear.
- *What came back:* AI suggested wording based on what the tools are supposed to do, including what happens when there are no results.
- *What I changed:* I reviewed the wording and used the parts that matched my project.

**Moment 2**

- *What I asked for:* Help implementing the agent loop and checking that it handles matching and no-match searches.
- *What came back:* AI added query parsing and the steps that pass the selected item through the tools, then tested both paths.
- *What I changed:* I reviewed the code and test results, and kept the changes that matched the assignment.

<!-- ═══════════════════════ UNIT 4 — THE TEST ═══════════════════════

     Don't fill these in during unit 3.
     ═══════════════════════════════════════════════════════════════════ -->

---

## Run Log — Before

<!-- Five criteria, five tries each, in this exact format.

     Five, because your criteria are written out of five. Mark each try PASS
     or FAIL, count the passes, and read that count against your target — a
     row targeting 4 of 5 with three PASS cells is MISSED (3/5).

     `python run_eval.py --label before` runs everything and writes the table
     into results/. Paste it here and fill in the verdicts. -->

| Criterion | Target | Try 1 | Try 2 | Try 3 | Try 4 | Try 5 | Verdict |
|---|---|---|---|---|---|---|---|
| 1. Matching query completes all three tools | At least 4/5 | PASS | PASS | FAIL | PASS | PASS | MET (4/5) |
| 2. Impossible query stops before second tool | 5/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |
| 3. Selected item stays consistent | 5/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |
| 4. Fit card includes listing details | At least 4/5 | FAIL | PASS | PASS | PASS | PASS | MET (4/5) |
| 5. Search respects maximum price | 5/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |

**Criterion 4 note:** `run_eval.py` repeated the same query and selected the
same item, but the model generated different outfit text on each try. The
captions were checked for sentence count and listing details; the run did not
hold the outfit text constant.

**Real output from one try**, pasted as text, naming the file and function
that produced it:

```
Source: results/run_2026-12-23_1858_before.md, produced by
run_eval.py::run_once calling agent.py::run_agent

Scenario: matching query completes, Try 3
- stopped early: yes — create_fit_card failed: Couldn't reach the model: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}} Check the model connection and `GEMINI_API_KEY` in `.env`, then retry.
- selected_item: Y2K Baby Tee — Butterfly Print ($18.0, depop)
- search_results: 10

Trace:
[1] search_listings (via MCP)
      in:  dict with keys: description, size, max_price
      out: 10 items: Y2K Baby Tee — Butterfly Print, Graphic Tee — 2003 Tour Bootleg Style, Vintage Band Tee — Faded Grey … +7 more
      →    branch: results found
[2] suggest_outfit
      in:  dict with keys: new_item, wardrobe
      out: Here are two wearable outfit suggestions for your Y2K butterfly baby tee using your wardrobe:  ### 1. Retro St…
[3] create_fit_card
      in:  dict with keys: outfit, new_item
      out: ERROR: Couldn't reach the model: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently …
      →    stopping
```

---

## Verdicts and Diagnoses

<!-- MET or MISSED per criterion against LAST UNIT's target, plus a sentence on
     how you decided.

     Then, for every miss: which of the four places it happened — a tool, the
     loop's branch, the session, or the model's output — AND the mechanism.

     Not a diagnosis:  "The fit card was bad."
     A diagnosis:      "The fit card criterion missed on 2 of 5 items. Both had
                        an empty brand field. My prompt puts the brand in the
                        first sentence, so the card opened with a blank and read
                        like a fragment. The tool worked; the prompt assumed a
                        field that isn't always there."

     Look for a pattern. Three misses on the same tool is one problem, not
     three. -->

| # | Criterion | Target | Verdict | How I decided |
|---|---|---|---|---|
| 1 | Matching query completes all three tools | At least 4/5 | MET (4/5) | Tries 1, 2, 4, and 5 returned fit cards; Try 3 stopped at `create_fit_card` after a model 503. |
| 2 | Impossible query stops before second tool | 5/5 | MET (5/5) | All five returned the helpful no-match message; each trace shows only `search_listings` ran. |
| 3 | Selected item stays consistent | 5/5 | MET (5/5) | All five sessions selected the first matching item. `run_agent()` assigns `results[0]` and passes `session["selected_item"]` to `suggest_outfit`. |
| 4 | Fit card includes listing details | At least 4/5 | MET (4/5 output checks) | Four captions included the title in order, price, platform, and 2–4 sentences. Try 1 reordered the title words. The outfit text varied, so the fixed-outfit part was not tested. |
| 5 | Search respects maximum price | 5/5 | MET (5/5) | All five runs returned seven results. Checking the query's results showed every price was at most $27, within the $30 limit. |

**Diagnoses**

**Criterion 1 — Try 3**

- **Step:** `create_fit_card`
- **Place:** Tool call / model service
- **Mechanism:** The model service returned `503 UNAVAILABLE` because it was
  experiencing high demand. `search_listings` and `suggest_outfit` had already
  completed, but no fit card could be returned. The handler saved an actionable
  error in the session; retrying after the service recovers is appropriate.

**Criterion 4 — Try 1**

- **Step:** `create_fit_card`
- **Place:** Model output
- **Mechanism:** The caption called the item “Y2K Butterfly Print Baby Tee”
  instead of using the listing title “Y2K Baby Tee — Butterfly Print.” It did
  include the price and platform and had two sentences, but the title wording
  was reordered, so I counted it as a miss. The other four captions met the
  checked output requirements.

The empty-wardrobe diagnostic also hit a `503 UNAVAILABLE` at
`suggest_outfit` on Try 4; it is not one of the five scored criteria, but it
points to the same temporary model-service issue as Criterion 1.


---

## Loop Trace

<!-- One full run, printed step by step, with the MCP call visible in it.

     `python app.py ask '...' --trace` once you've added the trace.step()
     calls in Milestone 2.

     Worth pasting BOTH the happy path and the empty-search path. The empty
     one should be visibly shorter, because it stops. If your two traces are
     the same length, your branch isn't working — and this is the fastest way
     anyone will ever find that out. -->

**Happy path**

```
[1] search_listings (via MCP)
      in:  dict with keys: description, size, max_price
      out: 10 items: Y2K Baby Tee — Butterfly Print, Graphic Tee — 2003 Tour Bootleg Style, Vintage Band Tee — Faded Grey … +7 more
      →    branch: results found
[2] suggest_outfit
      in:  dict with keys: new_item, wardrobe
      out: Here are two wearable outfit suggestions using the Y2K butterfly baby tee and your existing wardrobe:  **1. Y2…
[3] create_fit_card
      in:  dict with keys: outfit, new_item
      out: Channel total off-duty model energy with this Y2K Baby Tee — Butterfly Print, featuring the cutest pink and pu…
```

**Empty search**

```
[1] search_listings (via MCP)
      in:  dict with keys: description, size, max_price
      out: [] (empty)
      →    branch: empty; stopping
```

**On the MCP move:** `run_agent()` now calls `search_listings` through
`mcp_client.call_tool`. The traced successful query still returned listing
records, and the empty-search query still stopped before calling either model
tool.



---

## The Improvement

<!-- What you changed, why your diagnosis pointed at it, and the after-run in
     the same table format. One change, measured properly.

     `python run_eval.py --label after` -->

**What I changed:** In `tools.py::create_fit_card`, I updated the prompt to
require the listing title verbatim, preserving its word order and punctuation.
The system instruction now reinforces that requirement.

**Which failure it was meant to fix:** Criterion 4, Try 1. The caption changed
the title from “Y2K Baby Tee — Butterfly Print” to “Y2K Butterfly Print Baby
Tee.” The prompt change is intended to prevent that title reordering; the
after-run will show whether it helped.

### Run Log — After

| Criterion | Target | Try 1 | Try 2 | Try 3 | Try 4 | Try 5 | Verdict |
|---|---|---|---|---|---|---|---|
| 1. Matching query completes all three tools | At least 4/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |
| 2. Impossible query stops before second tool | 5/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |
| 3. Selected item stays consistent | 5/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |
| 4. Fit card includes listing details | At least 4/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5 caption checks; outfit varied) |
| 5. Search respects maximum price | 5/5 | PASS | PASS | PASS | PASS | PASS | MET (5/5) |

**Did it help, and how do I know:**

Yes, for the title-order failure. The before run had one caption that reordered
the listing title; all five after-run captions used “Y2K Baby Tee — Butterfly
Print” exactly and included the price and platform. All five matching runs also
completed, and all five impossible-query runs stopped after search. The
fit-card runs generated different outfit text, so this run still does not test
five captions against one identical outfit. The after results are in
`results/run_2026-12-23_1930_after.md`.
<!-- If it made things worse, say that. Honestly reported, that earns full
     credit and is more interesting than one that worked. -->



---

## What's Still Broken

<!-- For each criterion still missed: what you'd do, and why you stopped where
     you did. "I ran out of time" is fine if it's true. Pretending nothing is
     left is not. -->

No numbered criterion was missed in the after run. One part remains unverified:
Criterion 4 asks for the same item and outfit across five tries, but
`run_eval.py` calls `suggest_outfit` each time and the generated outfits vary.
To test that condition exactly, I would update the evaluation setup to hold the
outfit constant while generating five fit cards. I stopped here because the
current runner has no option for a fixed outfit. The before run's 503 model
service errors did not recur in the after run; they were temporary service
failures, not a reproducible code issue.


<!-- ═════════════════════════════════════════════════════════════════════

     SUBMISSION CHECKLIST — unit 3

       [ ] criteria.md has five numbered criteria, each with a target
       [ ] Each criterion has a reason underneath it
       [ ] All five unit 3 sections above have real content
       [ ] Tool Inventory: all three tools, inputs WITH TYPES, a specific
           return value, and the empty case
       [ ] Planning Loop names the branch rule and agent.py::run_agent
       [ ] Sample Run: one full query plus the three per-tool tests, as text
       [ ] At least four new commits
       [ ] Repository URL submitted — WRITE IT DOWN, you submit the same one
           next unit

     SUBMISSION CHECKLIST — unit 4

       [ ] mcp_server.py exists with one tool registered
           (or a written record of exactly where the rewire broke)
       [ ] Run Log — Before, five criteria, five tries each
       [ ] Real output pasted underneath, naming file and function
       [ ] A verdict on every criterion
       [ ] A diagnosis for every miss, naming a place AND a mechanism
       [ ] Loop Trace, with the MCP call visible in it
       [ ] All three failure modes triggered and handled
       [ ] One improvement, with Run Log — After in the same format
       [ ] What's Still Broken
       [ ] At least four new commits
       [ ] The SAME repository URL as last unit

     Do not delete and recreate this repository. Your commit history is what
     shows your criteria existed before your results did.
     ═════════════════════════════════════════════════════════════════════ -->

---

📖 **How to run this project: [RUNNING.md](RUNNING.md)**
