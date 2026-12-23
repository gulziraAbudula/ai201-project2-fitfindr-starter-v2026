"""
The FitFindr planning loop.

This is the file that makes FitFindr an agent rather than a script. It decides
which tool to run next based on what the last one returned.

If your loop calls all three tools no matter what comes back, you have a list
of function calls. A loop looks at the last result before it picks the next
step. **That branch is the graded part of this unit.**

Build and test your three tools in `tools.py` first. Then come here.

    python agent.py          runs both example paths below
"""

import re

import config
import trace
from tools import suggest_outfit, create_fit_card
from generate import ModelUnavailable, QuotaGuard


# ── session state ─────────────────────────────────────────────────────────────

def new_session(query: str, wardrobe: dict) -> dict:
    """
    A fresh session for one user interaction.

    The session is the single source of truth for a run. Every tool result goes
    in here, and the next tool reads it back out.

    You could pass values straight from one call to the next. It would work,
    and you would not be able to test it — you can't print a variable you have
    already overwritten. Going through the session is what makes the state
    visible, and unit 4 has you write a criterion about exactly that.

    Add fields if you need them.
    """
    return {
        "query": query,              # what the user typed
        "parsed": {},                # description / size / max_price you pulled out of it
        "search_results": [],        # everything search_listings returned
        "selected_item": None,       # the one you chose — goes into suggest_outfit
        "wardrobe": wardrobe,        # the user's wardrobe
        "outfit_suggestion": None,   # what suggest_outfit returned
        "fit_card": None,            # what create_fit_card returned
        "error": None,               # set when the run ended early
    }


def _tool_failure(
    session: dict,
    name: str,
    inputs: dict,
    detail: str,
    recovery: str,
) -> dict:
    trace.step(name, inputs=inputs, returned=f"ERROR: {detail}", note="stopping")
    session["error"] = f"{name} failed: {detail} {recovery}"
    return session


# ── planning loop ─────────────────────────────────────────────────────────────

def run_agent(query: str, wardrobe: dict) -> dict:
    """
    Run the loop once and return the finished session.

    Args:
        query:    what the user asked for, in plain language
                  (e.g. "vintage graphic tee under $30, size M").
        wardrobe: a wardrobe dict — get_example_wardrobe() or
                  get_empty_wardrobe() from utils/data_loader.py.

    Returns:
        The session dict. **Check session["error"] first** — if it isn't None,
        the run ended early and the later fields will still be None.

    ─────────────────────────────────────────────────────────────────────────
    Build this, following the branch rule you wrote in Milestone 2.

      1. Start a session with new_session().

      2. Count the times round the loop, and call trace.check_iterations(count)
         on each one before you go again. It raises when the count passes
         MAX_ITERATIONS in config.py — see trace.py.

      3. Parse the query into a description, a size, and a max_price. Regex,
         string splitting, or asking the model are all fine — say which you
         chose in your README. Put the result in session["parsed"].

      4. Call search_listings() with what you parsed.
         Put the results in session["search_results"].

         ⚠️ THIS IS THE BRANCH. If nothing came back:
              - put a message in session["error"] saying what the user could
                change — "No results" is not that message
              - return the session
              - do NOT call suggest_outfit with nothing

      5. Choose an item — the first result is fine. Put it in
         session["selected_item"].

      6. Call suggest_outfit() with the selected item and the wardrobe.
         Put the result in session["outfit_suggestion"].

      7. Call create_fit_card() with the outfit and the item.
         Put the result in session["fit_card"].

      8. Return the session.

    Tool calls are traced when `trace.start_trace()` has been called. Expected
    MCP and model failures are saved in `session["error"]` with recovery
    guidance instead of escaping as a stack trace.
    """
    session = new_session(query, wardrobe)

    parsed_query = query
    max_price = None
    price_match = re.search(
        r"\b(?:under|below|less than|up to|max(?:imum)?(?:\s+price)?)"
        r"\s*\$?\s*(\d+(?:\.\d{1,2})?)\s*(?:dollars?)?"
        r"|\$\s*(\d+(?:\.\d{1,2})?)",
        parsed_query,
        re.IGNORECASE,
    )
    if price_match:
        price_value = next(group for group in price_match.groups() if group is not None)
        max_price = float(price_value)
        parsed_query = parsed_query[:price_match.start()] + parsed_query[price_match.end():]

    size = None
    size_match = re.search(
        r"\b(?:size\s+|in\s+size\s+)"
        r"(one\s+size|w\d{2}(?:\s*l\d{2})?|us\s*\d+(?:\.\d+)?|"
        r"xxs|xxl|xs|xl|s/m|m/l|l/xl|s|m|l|\d+(?:\.\d+)?)\b",
        parsed_query,
        re.IGNORECASE,
    )
    if size_match:
        size = re.sub(r"\s+", " ", size_match.group(1)).strip()
        if re.fullmatch(r"\d+(?:\.\d+)?", size):
            size = f"US {size}"
        parsed_query = parsed_query[:size_match.start()] + parsed_query[size_match.end():]

    description = re.sub(r"\s+", " ", parsed_query).strip(" ,.-")
    if not description:
        description = query.strip()
    session["parsed"] = {
        "description": description,
        "size": size,
        "max_price": max_price,
    }

    iteration = 1
    trace.check_iterations(iteration)
    from mcp_client import MCPError, call_tool

    search_inputs = {
        "description": description,
        "size": size,
        "max_price": max_price,
    }
    try:
        results = call_tool("search_listings", search_inputs)
    except MCPError as exc:
        return _tool_failure(
            session,
            "search_listings (via MCP)",
            search_inputs,
            str(exc),
            "Check that the MCP server starts and lists this tool with "
            "`python mcp_client.py`, then retry.",
        )
    if not isinstance(results, list):
        return _tool_failure(
            session,
            "search_listings (via MCP)",
            search_inputs,
            f"it returned {type(results).__name__} instead of a listing list",
            "Check that the MCP server is returning tool results, then retry.",
        )
    session["search_results"] = results
    trace.step(
        "search_listings (via MCP)",
        inputs=search_inputs,
        returned=results,
        note="branch: empty; stopping" if not results else "branch: results found",
    )

    if not results:
        session["error"] = (
            "I couldn't find a match. Try changing the item description, "
            "size, or maximum price."
        )
        return session

    session["selected_item"] = results[0]

    iteration += 1
    trace.check_iterations(iteration)
    outfit_inputs = {
        "new_item": session["selected_item"],
        "wardrobe": session["wardrobe"],
    }
    try:
        outfit = suggest_outfit(
            session["selected_item"], session["wardrobe"]
        )
    except (ModelUnavailable, QuotaGuard, RuntimeError) as exc:
        recovery = (
            "Check the model connection and `GEMINI_API_KEY` in `.env`, then retry."
            if isinstance(exc, ModelUnavailable)
            else "Wait a minute and retry; if this continues, review the request "
            "budget in `config.py`."
        )
        return _tool_failure(
            session, "suggest_outfit", outfit_inputs, str(exc), recovery
        )
    if not isinstance(outfit, str) or not outfit.strip():
        return _tool_failure(
            session,
            "suggest_outfit",
            outfit_inputs,
            "it returned no outfit suggestion",
            "Check the model response and try again.",
        )
    session["outfit_suggestion"] = outfit
    trace.step("suggest_outfit", inputs=outfit_inputs, returned=outfit)

    iteration += 1
    trace.check_iterations(iteration)
    card_inputs = {
        "outfit": session["outfit_suggestion"],
        "new_item": session["selected_item"],
    }
    try:
        fit_card = create_fit_card(
            session["outfit_suggestion"], session["selected_item"]
        )
    except (ModelUnavailable, QuotaGuard, RuntimeError) as exc:
        recovery = (
            "Check the model connection and `GEMINI_API_KEY` in `.env`, then retry."
            if isinstance(exc, ModelUnavailable)
            else "Wait a minute and retry; if this continues, review the request "
            "budget in `config.py`."
        )
        return _tool_failure(session, "create_fit_card", card_inputs, str(exc), recovery)
    if not isinstance(fit_card, str) or not fit_card.strip():
        return _tool_failure(
            session,
            "create_fit_card",
            card_inputs,
            "it returned no fit-card caption",
            "Check the model response and try again.",
        )
    session["fit_card"] = fit_card
    trace.step("create_fit_card", inputs=card_inputs, returned=fit_card)

    return session


# ── running it directly ───────────────────────────────────────────────────────

def _show(session: dict) -> None:
    if session["error"]:
        print(f"  stopped: {session['error']}")
        print(f"  fit_card is {session['fit_card']!r} — it should still be None here")
        return

    item = session["selected_item"] or {}
    print(f"  found:    {item.get('title')} — ${item.get('price')} on {item.get('platform')}")
    print(f"  outfit:   {session['outfit_suggestion']}")
    print(f"  fit card: {session['fit_card']}")


if __name__ == "__main__":
    from utils.data_loader import get_example_wardrobe

    print("=== A query the data can match ===")
    _show(run_agent(
        query="looking for a vintage graphic tee under $30",
        wardrobe=get_example_wardrobe(),
    ))

    print("\n=== A query it can't ===")
    _show(run_agent(
        query="designer ballgown size XXS under $5",
        wardrobe=get_example_wardrobe(),
    ))

    print(
        "\nThe second one should stop before the fit card. If both paths look "
        "the same,\nthe branch isn't doing anything yet."
    )
