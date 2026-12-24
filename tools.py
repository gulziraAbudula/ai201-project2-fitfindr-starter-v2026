"""
The three FitFindr tools.

Each one is a standalone function you can call and test on its own, before any
of them are wired into the loop. Build and test them one at a time — three
untested tools joined by a loop is one problem that looks like six, because you
can't tell which layer is lying to you.

    search_listings(description, size, max_price)  → list[dict]
    suggest_outfit(new_item, wardrobe)             → str
    create_fit_card(outfit, new_item)              → str

All three are stubs right now. They run and they do nothing — that's the
starting position and it's deliberate.

⚠️ Before you write any of them, fill in the **Tool Inventory** section of your
README (Milestone 2). Four lines per tool: what it does, each input with its
type, exactly what it returns, and what it returns when it has nothing to give.
That last line is what your loop branches on. "Returns a list" earns nothing —
the description has to say what is *in* the list.
"""

import config  # noqa: F401 — you'll use this in search_listings
from generate import generate
from utils.data_loader import load_listings
import re


# ── Tool 1: search_listings ───────────────────────────────────────────────────

def search_listings(
    description: str,
    size: str | None = None,
    max_price: float | None = None,
) -> list[dict]:
    """
    Search the listings data for items matching a description, and optionally a
    size and a price ceiling.

    This is the tool that doesn't call the model, which makes it the easiest one
    to test and the one to move onto MCP in unit 4.

    Args:
        description: keywords describing what the user wants
                     (e.g. "vintage graphic tee").
        size:        a size string to filter by, or None to skip size filtering.
                     Match case-insensitively — "M" should match "S/M".

                     ⚠️ Read the sizes in the data before you reach for a plain
                     substring test. `"s" in "us 9"` is True, and so is
                     `"l" in "xl"`. A filter that returns shoes when someone
                     asked for a small top reads like a broken search, and it
                     will quietly cost you in unit 4 when you test criterion 1.
                     What counts as a size match is part of your spec — decide
                     it and write it into your Tool Inventory.
        max_price:   maximum price, inclusive, or None to skip price filtering.

    Returns:
        A list of matching listing dicts, best match first.
        **Returns an empty list when nothing matches — an empty list, not None,
        and not an exception.** Your loop branches on this.

    Each listing dict has these fields:
        id, title, description, category, style_tags (list), size,
        condition, price (float), colors (list), brand (str or None), platform

    Note that `brand` is None for most listings. That is deliberate and
    realistic — thrift listings often have no brand. If something you write
    assumes a brand is always there, you will find out in unit 4.

    TODO:
        1. Load every listing with load_listings().
        2. Filter by max_price and by size, when each is provided.
        3. Score what's left by keyword overlap with `description`.
        4. Drop anything scoring zero.
        5. Sort by score, highest first, and return the listing dicts —
           at most config.SEARCH_RESULT_LIMIT of them.

    Test it from a terminal before you move on:
        python -c "from tools import search_listings; print(search_listings('graphic tee', max_price=30))"
    """
    def _size_matches(listing_size: str, requested_size: str) -> bool:
        listing_size = listing_size.strip().upper()
        requested_size = requested_size.strip().upper()
        if not requested_size:
            return True

        size_aliases = {
            "SMALL": "S",
            "MEDIUM": "M",
            "LARGE": "L",
            "XLARGE": "XL",
            "EXTRA LARGE": "XL",
        }
        requested_size = size_aliases.get(requested_size, requested_size)

        if requested_size.startswith("US "):
            return bool(re.search(
                rf"(?<![A-Z0-9]){re.escape(requested_size)}(?![0-9])",
                listing_size,
            ))

        if re.fullmatch(r"W\d+", requested_size):
            return bool(re.search(
                rf"(?<![A-Z0-9]){re.escape(requested_size)}(?:\b|$)",
                listing_size,
            ))

        size_tokens = set(re.findall(r"[A-Z]+|\d+", listing_size))
        if re.fullmatch(r"[SMLX]+", requested_size):
            return requested_size in size_tokens

        return requested_size == listing_size

    stop_words = {
        "a", "an", "and", "at", "for", "from", "in", "looking", "of",
        "on", "or", "the", "to", "with", "under", "item", "want",
    }

    def _keywords(text: str) -> list[str]:
        words = re.findall(r"[a-z0-9]+", text.lower())
        return [word for word in words if word not in stop_words]

    description_words = _keywords(description)
    description_phrase = " ".join(description_words)
    scored_results = []

    for listing in load_listings():
        if max_price is not None and listing["price"] > max_price:
            continue
        if size is not None and not _size_matches(str(listing["size"]), size):
            continue

        title = str(listing["title"]).lower()
        listing_description = str(listing["description"]).lower()
        category = str(listing["category"]).lower()
        tags = " ".join(str(tag) for tag in listing["style_tags"]).lower()
        searchable_text = " ".join((
            title,
            listing_description,
            category,
            tags,
            str(listing["brand"] or "").lower(),
            " ".join(str(color) for color in listing["colors"]).lower(),
        ))

        score = 0
        for word in description_words:
            if word in title:
                score += 3
            if word in tags or word in category:
                score += 2
            if word in listing_description:
                score += 1
            if word in str(listing["brand"] or "").lower():
                score += 1
            if word in " ".join(str(color) for color in listing["colors"]).lower():
                score += 1

        if description_phrase and description_phrase in searchable_text:
            score += 5

        if score > 0:
            scored_results.append((score, listing))

    scored_results.sort(key=lambda pair: pair[0], reverse=True)
    return [listing for _, listing in scored_results[:config.SEARCH_RESULT_LIMIT]]


# ── Tool 2: suggest_outfit ────────────────────────────────────────────────────

def suggest_outfit(new_item: dict, wardrobe: dict) -> str:
    """
    Given a thrifted item and the user's wardrobe, suggest one or two outfits.

    This one calls the model, through `generate()`. You don't need to think
    about rate limits — the adapter handles pacing for you.

    Args:
        new_item: a listing dict — the item the user is considering.
        wardrobe: a wardrobe dict with an 'items' key holding a list of items.
                  **It may be empty.** Handle that.

    Returns:
        A non-empty string with outfit suggestions.
        With an empty wardrobe, return general styling advice rather than
        raising or returning "". Unit 4 has you trigger the empty wardrobe on
        purpose, so decide now what it should do.

    TODO:
        1. Check whether wardrobe['items'] is empty.
        2. If it is, ask the model for general styling ideas for this item.
        3. If it isn't, format the wardrobe items into the prompt and ask for
           specific combinations naming pieces the user already owns.
        4. Return the model's response.

    Test it from a terminal before you move on:
        python -c "from tools import suggest_outfit; from utils.data_loader import get_example_wardrobe, load_listings; print(suggest_outfit(load_listings()[0], get_example_wardrobe()))"
    """
    item_name = new_item.get("title", "this item")
    item_description = new_item.get("description", "")
    item_category = new_item.get("category", "")
    item_colors = ", ".join(new_item.get("colors", [])) or "no listed colors"
    item_tags = ", ".join(new_item.get("style_tags", [])) or "no listed style tags"

    new_item_details = (
        f"Title: {item_name}\n"
        f"Category: {item_category}\n"
        f"Colors: {item_colors}\n"
        f"Style tags: {item_tags}\n"
        f"Description: {item_description}"
    )

    wardrobe_items = wardrobe.get("items", []) if isinstance(wardrobe, dict) else []

    if not wardrobe_items:
        prompt = (
            "Suggest one or two outfits for this thrifted item.\n\n"
            f"{new_item_details}\n\n"
            "The user's wardrobe is empty, so give useful general styling ideas "
            "that do not name any wardrobe pieces they own."
        )
    else:
        formatted_items = []
        for item in wardrobe_items:
            if not isinstance(item, dict):
                continue
            colors = ", ".join(item.get("colors", [])) or "not listed"
            tags = ", ".join(item.get("style_tags", [])) or "not listed"
            notes = item.get("notes") or "none"
            formatted_items.append(
                f"- {item.get('name', 'Unnamed item')} "
                f"(category: {item.get('category', 'not listed')}; "
                f"colors: {colors}; style tags: {tags}; notes: {notes})"
            )

        prompt = (
            "Suggest one or two outfits for this thrifted item using the user's "
            "wardrobe when possible.\n\n"
            f"{new_item_details}\n\n"
            "User's wardrobe:\n"
            + ("\n".join(formatted_items) if formatted_items else "No usable wardrobe items.")
            + "\n\nName the wardrobe pieces in the suggestions. Do not invent "
            "specific pieces that are not in the wardrobe."
        )

    system = (
        "You are a helpful personal stylist. Give concise, wearable outfit "
        "suggestions with a clear vibe."
    )
    result = generate(prompt, system=system).strip()

    if result:
        return result
    if not wardrobe_items:
        return f"Pair {item_name} with simple basics, comfortable shoes, and accessories that match its colors."
    return f"Pair {item_name} with a few pieces from the wardrobe that share its colors or style."


# ── Tool 3: create_fit_card ───────────────────────────────────────────────────

def create_fit_card(outfit: str, new_item: dict) -> str:
    """
    Write a short caption someone would actually post about the find.

    This calls the model too.

    Args:
        outfit:   the outfit suggestion string from suggest_outfit().
        new_item: the listing dict for the item.

    Returns:
        A two-to-four sentence caption.
        If `outfit` is empty or whitespace, return a descriptive message rather
        than raising.

    The caption should read like a real post rather than a product description,
    mention the item and its price and platform once each, and be specific about
    the vibe.

    It should also come out **differently for different inputs**. If you run
    this three times on the same item and get three word-for-word identical
    strings, it's one of two things, and both are near the top of `config.py`:

        • CACHE_ENABLED — the adapter handed back an answer it already had
        • TEMPERATURE   — at 0.0 the model gives the same words every time

    TODO:
        1. Guard against an empty or whitespace-only `outfit`.
        2. Build a prompt with the item details and the outfit.
        3. Call generate() and return the response.

    Test it from a terminal before you move on:
        python -c "from tools import create_fit_card; from utils.data_loader import load_listings; print(create_fit_card('jeans and white sneakers', load_listings()[0]))"
    """
    if not isinstance(outfit, str) or not outfit.strip():
        title = new_item.get("title", "this thrift find")
        price = new_item.get("price")
        platform = new_item.get("platform", "")
        price_text = f"${price:.2f}" if isinstance(price, (int, float)) else "an unspecified price"
        platform_text = f" on {platform}" if platform else ""
        return f"{title} is available for {price_text}{platform_text}, but no outfit suggestion was provided."

    title = new_item.get("title", "this thrift find")
    description = new_item.get("description", "")
    category = new_item.get("category", "")
    colors = ", ".join(new_item.get("colors", [])) or "not listed"
    style_tags = ", ".join(new_item.get("style_tags", [])) or "not listed"
    price = new_item.get("price")
    platform = new_item.get("platform", "")
    price_text = f"${price:.2f}" if isinstance(price, (int, float)) else "an unspecified price"

    prompt = (
        "Write a short social media caption for this thrift find.\n\n"
        f"Item title (use this exact text verbatim): {title}\n"
        f"Description: {description}\n"
        f"Category: {category}\n"
        f"Colors: {colors}\n"
        f"Style tags: {style_tags}\n"
        f"Price: {price_text}\n"
        f"Platform: {platform or 'not listed'}\n"
        f"Outfit suggestion: {outfit.strip()}\n\n"
        "Write exactly two to four sentences. Make it sound like a real post, "
        "not a product description. Copy the item title exactly as written, "
        "preserving its word order and punctuation; do not paraphrase it. "
        "Mention the price and platform once each. Be specific about the outfit's vibe."
    )
    system = (
        "You write natural, concise thrift-fashion captions. Follow the two-to-"
        "four sentence limit, preserve the item title verbatim, and include "
        "every required detail."
    )

    result = generate(prompt, system=system).strip()
    if result:
        return result
    return (
        f"{title} is a find for {price_text} on {platform or 'thrift platform'}, "
        f"styled with {outfit.strip()}."
    )
