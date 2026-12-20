# Campus Pool and Hostel Demand Radar

*   **Author:** Vraj Vaghela
*   **Status:** Approved
*   **Date:** 2026-12-15

--------------------------------------------------------------------------------

## Overview

Campus Pool is a private local prototype for Vraj Vaghela's entry to Swiggy's Food for Thought 2.0 challenge. The brief is: "What should Swiggy build next for India's college students?"

The prototype is one web app with two screens.

1. **Campus Pool** is the recording. Four roommates post a budget, a diet, and a craving in one chat. One person speaks as each roommate. An agent named Poolie picks one open restaurant, builds one pooled order inside this app, applies the best coupon it can price, splits the bill, and shows one Dineout table that it does not book.

2. **Hostel Demand Radar** is the business-case screen. It forecasts orders for nine invented hostels from one year of simulated history, compares LightGBM with two lag baselines, and runs two calculators: a shared delivery window, and a Campus Streaks target.

Submission is Tuesday 22 December 2026, 11:59 PM IST. Feature work stops at the end of Saturday 19 December 2026. Sunday 20 and Monday 21 December are for the recording. The repo stays private. There is no public deploy.

A code tree was started on 15 December and then paused. That tree is not the specification. After approval, change the tree until it matches this document. Where they disagree, this document wins.

## The Problem

Four roommates want one delivery. They do not share a budget, a diet, or a craving. Someone still has to pick the restaurant, apply a coupon, and divide the delivery fee.

Swiggy's Food tools search restaurants, menus, and coupons for one signed-in user. Swiggy's Dineout tools search places and table slots. Updating the food cart writes that user's real cart. This prototype must not place an order, book a table, or write a cart.

Swiggy also has no campus view of when orders bunch up. Exam nights, fests, and closed messes change demand by hostel and by time of day. The radar shows that pattern on simulated history so a shared delivery window is not a guess. The numbers are labelled as simulated. They are not a survey and they are not a claim that the tree model is a better model class than a lag.

## Goals

*   One local command starts the web app and the API in mock mode with no API key.
*   With an empty model key, playing the four scripted lines always reaches the same restaurant, the same four dishes, the same coupon, the same rupees, and the same Dineout card. No model call is made. A set key may replace a parsed field and is not the video path.
*   Each person is charged their own dishes. Delivery ₹40, packaging ₹20, and platform fee ₹6 start as a shared pool of ₹66. The coupon is subtracted from that pool and may be larger than ₹66. What remains is split into whole rupees that differ by at most one.
*   Every Swiggy call goes through `SwiggyAdapter.call`. The allowlist is the eight tools the graph calls. Any other name, including `place_food_order`, `book_table`, and `update_food_cart`, raises before a fixture load or a network import.
*   Mock payloads use the official field names and are labelled **Simulated Swiggy data**.
*   The radar reports one-step MAE, WAPE, and peak-slot recall for LightGBM, a same-slot-last-week baseline, and a 7-day same-slot mean, on the last 28 days. The table states that LightGBM sees event flags the baselines do not.
*   The web app builds. Screenshots at 1440×900 and 375×812 show the chat with the bill and the radar, with no app console error and no horizontal page overflow.
*   The README has setup, mock versus live, the environment variables, and a three-minute script.

## Non-Goals

*   Placing a food order, booking a table, writing a Swiggy cart, applying a coupon on Swiggy's servers, creating or deleting an address, or taking payment.
*   A real group cart inside Swiggy. The pooled order is a shadow cart in this app.
*   Accounts, a database, or rooms that survive an API restart.
*   A Prophet model, a second LightGBM with lags only, Hindi copy, a slide deck, or a public URL.
*   Copying the Swiggy or Dineout logo. Attribution is the text **Powered by Swiggy** and **Powered by Dineout**.
*   Real college hostel names. Hostels are A–I with invented nicknames.
*   Live Swiggy as the default or as a requirement for the video.
*   `get_food_cart` and `render_restaurants_dineout`. They are not on the allowlist.

## Glossary

*   **Poolie:** the agent voice. It does not choose prices.
*   **Shadow cart:** the pooled order stored in this app. Swiggy never receives it.
*   **COD:** cash on delivery. In mock mode a coupon must say so. In live mode the coupons tool already filters to COD, so the design does not also require the letters "cod".
*   **One-step forecast:** a prediction whose lags are actual earlier orders. MAE, WAPE, and peak-slot recall use only this kind of prediction.
*   **Recursive forecast:** predictions for 15–21 December 2026 that use earlier predictions as lags. Used only for the next-7-days strip. Scored only after the hold-out metrics are stored. Never written over an actual on or before 14 December 2026. Campus Streaks do not use it.
*   **WAPE:** sum of absolute one-step errors divided by the sum of actual hold-out orders.
*   **Peak-slot recall:** `|A ∩ P| / |A|` on the 1260 hold-out rows. A is the 126 rows with the largest actual orders. P is the 126 rows with the largest predictions of that method. Ties break by hostel code, then slot code, then date, all ascending.

## Open Questions

*   **Registration.** The challenge form closed on 7 December 2026. Whether the team is registered does not change this prototype, and this project does not contact Swiggy. Vraj checks registration himself. It is not a build gate.
*   **Video mode.** The scripted video path is mock only. A live segment needs his Swiggy token and can fail on camera. He can ask for that segment later. It is not part of this build.
*   **Streak base.** Approved by Vraj on 16 December 2026. Each hostel's target comes from that hostel's own historical late-night average (the `late_night` slot, 10 PM–2 AM), not from one weekly total and not from the recursive forecast. The 0.35 share and the 1.2 stretch still apply to that average.

## Critical User Journeys (CUJs)

### CUJ 1: Scripted hostel chat, no model key

*   **Given:** `SWIGGY_MODE` is empty or `mock`. `LLM_API_KEY` is empty. Both apps are running on the presenter's machine. The chat is a new room for Hostel C, Mango Yard.
*   **When:** The presenter presses **Play hostel chat**. The app posts, in order:
    1. Diya: "Late night? I'm in. Veg, under ₹150. Craving a paneer roll."
    2. Aarav: "Biryani for me. Non-veg, budget ₹200."
    3. Kabir: "Egg roll sounds good. Egg is fine, around ₹120."
    4. You: "Veg manchurian please, budget ₹160. That's everyone, let's go."
*   **Then:** Each roommate line appears with the Poolie template under it, one pair every 700 ms. The order card and the Dineout card stay hidden until the fourth pair has been shown. The order is Spice Route Kitchen (`rest_spice`): Paneer Roll ₹120 veg for Diya, Chicken Dum Biryani ₹180 non-veg for Aarav, Egg Roll ₹110 egg for Kabir, Veg Manchurian ₹140 veg for You. Item total ₹550. Coupon `POOL50` takes ₹50 off. Fees are ₹40, ₹20, and ₹6, labelled estimates. Grand total ₹566. Dues are Diya ₹124, Aarav ₹184, Kabir ₹114, You ₹144. Settlement text is: "You would pay Swiggy ₹566. Diya sends you ₹124. Aarav sends you ₹184. Kabir sends you ₹114. Your own due is ₹144. This app collects no payment." Dineout shows The Terrace Cafe, ₹350 a head, and a free 8:30 PM dinner slot. Badges say **Simulated Swiggy data**, **Powered by Swiggy** on the order, and **Powered by Dineout** on the table card. **Confirm in Swiggy app** is not a link. Activating it shows "No order was placed. The Swiggy cart was not changed." and does not call the API. Pressing Play again resets the room and shows the same money.

### CUJ 2: One person speaks as the whole crew

*   **Given:** The same mock room, no model key.
*   **When:** The presenter selects Diya, Aarav, Kabir, then You, and sends the four lines from CUJ 1.
*   **Then:** The same order, split, and Dineout card appear. After only Diya's message, Poolie says "Diya is in. Who else is in?" and both cards are absent.

### CUJ 3: Model key is set, and the model fails

*   **Given:** `LLM_API_KEY` is set. The parse request times out or returns text that is not JSON.
*   **When:** The presenter plays the hostel chat.
*   **Then:** The API does not rephrase. Each roommate bubble uses the template. The card matches CUJ 1. Each message's parse wait is at most 8 seconds, so four timeouts can take 32 seconds. The keyword result is computed before the model call and is kept whole when that message's call fails.

### CUJ 4: Demand radar and the two calculators

*   **Given:** The forecast has been trained once in this API process from the seed rule below.
*   **When:** The presenter opens Demand radar.
*   **Then:** The page says **Simulated data**. The metric table lists seasonal naive, 7-day rolling mean, and LightGBM, with one-step MAE, WAPE, and peak-slot recall. The page and `GET /api/radar` share this footnote: "LightGBM sees the exam, fest, mess-closed, and allowance flags. The baselines are last week and a 7-day mean. A lower error is expected on this simulated series. This is not a campus measurement." The heatmap is Friday 11 December 2026 and is labelled one-step. Hostel C late night is the selected series. Event bars are relative lifts: mean of flagged simulated orders divided by mean of the other rows, minus 1. The batching panel is a scenario: moving the slider changes trips after, trips saved, and rupees avoided per order. Trips before stay equal to the order count. The next-7-days strip and the streaks table are visible. No control calls Swiggy.

### CUJ 5: A forbidden tool cannot be reached

*   **Given:** The API process, in mock or live mode.
*   **When:** A test calls `SwiggyAdapter.call` with `place_food_order`, `book_table`, `update_food_cart`, `apply_food_coupon`, `get_food_cart`, or `not_a_tool`.
*   **Then:** Each call raises `ReadOnlyViolation`. The MCP client constructor is not called. In live mode a blank token raises before that constructor as well.

## Technical Plan (Architecture)

```text
Browser (Next.js, localhost)
  /           landing
  /pool       chat, bill, Dineout card
  /radar      metrics, heatmap, scenario tools
        |
        |  browser calls /backend/api/...
        |  Next rewrites /backend/:path* to the API origin + /:path*
        v
FastAPI on 127.0.0.1:8000
  Room store (memory)
  Fixed LangGraph steps, not an open tool loop
        |
        +--> code: parse, score, pick dishes, choose coupon, split bill
        |
        +--> SwiggyAdapter.call(tool, args)   # the only tool entry
                |
                +--> assert_readonly(tool)    # before any fixture or import
                +--> if live and token blank: raise, still no import
                +--> mock branch or live branch
        |
        +--> Radar: generate -> features -> LightGBM -> batching and streaks
```

The browser never calls Swiggy. The model request has no `tools` field and no `tool_choice`. A response that contains `tool_calls` is discarded. The graph never reads a tool name out of a chat message.

### Room and chat

Members and ids: `diya` Diya, `aarav` Aarav, `kabir` Kabir, `you` You. Bill order is that order. Poolie is not a member.

Hostel label: "Hostel C · Mango Yard". Latitude 21.1702, longitude 72.8311. Mock address id `addr_hostel_c`. Address line "Hostel C, Mango Yard, Campus Gate, Riverside". No real college is named.

The chat page loads, `POST /api/pool/rooms` with `{}`, stores `id`, and **Play hostel chat** calls `POST /api/pool/rooms/{id}/demo`. A second press calls demo again. If that call returns 404, the page creates a room and calls demo on the new id. Typed sends call `POST /api/pool/rooms/{id}/messages` and render the returned room at once.

Play reveals one `messages` entry, including its `poolieText`, every 700 ms. `order` and `dineout` are not rendered until the fourth entry is visible.

These are the only `/api/pool` routes. Any other `/api/pool` path returns 404. `GET /api/health` and the `/api/radar` routes later in this document are not 404.

| Call | Status | Result |
| --- | --- | --- |
| `POST /api/pool/rooms` body `{}` | 201 | room |
| `GET /api/pool/rooms/{id}` | 200 or 404 | room, or `{"detail":"Unknown room"}` |
| `POST /api/pool/rooms/{id}/messages` | 200, 400, or 404 | room, or a detail below |
| `POST /api/pool/rooms/{id}/demo` | 200 or 404 | room after reset and the four CUJ 1 lines |
| `POST /api/pool/rooms/{id}/reset` | 200 or 404 | same id, empty messages, preferences cleared, `order` null, `dineout` null |

400 details: `Unknown member`, `Text must be 1 to 500 characters`, `SWIGGY_ACCESS_TOKEN is required when SWIGGY_MODE is live`, `SWIGGY_MODE must be mock or live`. Length is the raw character count. A string of spaces of length 1–500 is valid. Unknown room is 404, including demo and reset. Demo does not create a room.

`SWIGGY_MODE` is trimmed. Empty or `mock` is mock. `live` is live. Any other value is the 400 above and does not call Swiggy. Live without a non-empty `SWIGGY_ACCESS_TOKEN` returns the token 400 on every `/api/pool/` route and does not fall through to mock. Health and radar stay available in that case. Radar does not call Swiggy.

Room JSON uses these field names:

```json
{
  "id": "room_1",
  "hostelLabel": "Hostel C · Mango Yard",
  "badge": "Simulated Swiggy data",
  "members": [{"id": "diya", "name": "Diya"}],
  "messages": [
    {
      "memberId": "diya",
      "text": "Late night? I'm in. Veg, under ₹150. Craving a paneer roll.",
      "poolieText": "Diya is in. Who else is in?"
    }
  ],
  "order": null,
  "dineout": null
}
```

`badge` is `Simulated Swiggy data` in mock and `Live Swiggy MCP` in live. Radar data is simulated in both modes, so radar labels stay `Simulated data` even when the badge says live.

When `order` is present the fields are `restaurantId`, `restaurantName`, `poweredBy` ("Powered by Swiggy"), `feesAreEstimates` true, `deliveryRupees` 40, `packagingRupees` 20, `platformFeeRupees` 6, `itemTotalRupees`, `discountRupees`, `couponCode`, `couponNote`, `grandTotalRupees`, `lines`, `dues`, `leftOff`, `settlementText`. Each line has `memberId`, `name`, `isVeg`, `dietLabel` (`Veg`, `Egg`, or `Non-veg`), `priceRupees`, `quantity` (always 1), `note` (null, or `Closest dish`). Each due has `memberId`, `itemRupees`, `sharedRupees`, `dueRupees`. `leftOff` entries are `{memberId, note: "Nothing under budget"}`. There is no quantity parser.

`dietLabel` is Veg when `isVeg` is true, otherwise Egg when the name contains "egg" ignoring case, otherwise Non-veg.

CUJ 1 `settlementText` is the sentence in CUJ 1. `couponCode` is `POOL50` and `couponNote` is null. When the discount is ₹0, `couponCode` is null and `couponNote` is `No COD coupon fits`.

`dineout` when a table is attached:

```json
{
  "restaurantId": "dout_terrace",
  "name": "The Terrace Cafe",
  "poweredBy": "Powered by Dineout",
  "selectedTime": "8:30 PM",
  "isFree": true,
  "dealTitle": "Free dinner",
  "otherTimes": ["8:00 PM", "9:00 PM"],
  "perHeadRupees": 350,
  "booked": false
}
```

The confirm control label is `Confirm in Swiggy app`. It has no `href` and no fetch. The revealed sentence is `No order was placed. The Swiggy cart was not changed.`

### Preference parsing

Diet, craving, intent, and coupon text all match case-insensitively.

The keyword parser always runs first. It is never discarded before the model call.

*   Budget is the last amount matched as `₹` plus 2–4 digits, or the words budget, under, around, about, below, or max, plus an amount. The stored budget is that integer.
*   Diet checks, in order, because "veg" occurs inside "non-veg": a word-boundary match of non-veg, chicken, mutton, fish, or prawn, then the word egg, then veg or vegetarian. Stored values are only `non-veg`, `egg`, or `veg`.
*   Cravings use this closed list, longest first: `veg manchurian`, `paneer roll`, `egg roll`, `chicken biryani`, `veg biryani`, `manchurian`, `biryani`, `paneer`, `roll`. A shorter phrase inside an already matched span is dropped.
*   Intent is `go` for "let's go", "lets go", "that's everyone", "order now", "pool it", or "go ahead". Else `edit` for instead, change, switch, "make mine", or edit. Else `dineout` for dineout, "dine out", "go out", or "table for". Else `preference` when a budget, diet, or craving was found. Else `chat`.

Keyword results for the four script lines:

| Speaker | Budget | Diet | Cravings | Intent |
| --- | ---: | --- | --- | --- |
| Diya | 150 | veg | paneer roll | preference |
| Aarav | 200 | non-veg | biryani | preference |
| Kabir | 120 | egg | egg roll | preference |
| You | 160 | veg | veg manchurian | go |

On a later message, a field the message sets replaces the stored field. A field the message does not set stays.

If `LLM_API_KEY` is empty or whitespace, the API opens no model socket. If it is set, one POST goes to `{LLM_BASE_URL}/chat/completions` with the trailing slash removed. Empty `LLM_BASE_URL` means `https://api.openai.com/v1`. Empty `LLM_MODEL` means `gpt-4o-mini`. Header `Authorization: Bearer {LLM_API_KEY}`. Timeout 8 seconds. The JSON body has exactly three keys:

```json
{
  "model": "gpt-4o-mini",
  "temperature": 0,
  "messages": [
    {"role": "system", "content": "Return JSON only with keys budget, diet, likes, dislikes, allergies, and intent."},
    {"role": "user", "content": "<the roommate message>"}
  ]
}
```

Read `choices[0].message.content` and `json.loads` the raw string. Do not strip markdown fences. A timeout, HTTP error, missing path, non-JSON body, or a `tool_calls` entry keeps the keyword result whole and skips the rephrase.

When the body is a JSON object, replace one keyword field only if the model field is valid. `budget` must be an integer from 10 to 9999. `diet` must be `veg`, `egg`, or `non-veg`. `intent` must be `go`, `edit`, `dineout`, `preference`, or `chat`. `likes` must be a non-empty array of strings; it then replaces cravings. `dislikes` and `allergies` are stored and are ignored by search, scoring, dishes, coupons, and the split. An invalid or null field keeps the keyword value. If the model says `chat` and the keyword intent is `go`, `edit`, `dineout`, or `preference`, the keyword intent wins.

Poolie templates, with no rupee amounts:

*   One speaker: `{Name} is in. Who else is in?`
*   Several, in bill order: `{A}, {B}, and {C} are in. Who else is in?`
*   Order built: `{restaurantName} is the pooled order. The card has the split.`
*   Edit of an existing order: `Updated the order at {restaurantName}.`
*   No open restaurant: `No open restaurant fits this group.`
*   Food order exists and Dineout did not: `No table was found. The food order still stands.`

The rephrase call runs only after a successful parse, and only when the key is set. Same URL, temperature 0, timeout 8 seconds. System text: `Rephrase the sentence. Do not add dishes, restaurants, or amounts.` User text is the template. If the call fails, is empty, is longer than 500 characters, or contains `₹` or a restaurant or dish name that is not in the template, show the template. CUJ 3's failure path does not make this call. With an empty key, the scripted demo's API call finishes in under 5 seconds because it does not wait on a model.

### When Poolie builds an order

Active members have a budget, a diet, or a craving.

*   Intent `edit` and an order already exists: rerun dish match, cart, coupon, split, and Dineout on the same restaurant. Do not search again.
*   Else if at least two members are active and the intent is `go`, or at least four members are active: run restaurant search.
*   Else: clear `order` and `dineout`, set the waiting template, and stop. The collect step writes that line. The graph does not continue to the present step.

Intent `dineout` does not open a separate path. The table card is attached whenever a food order exists, including when nobody asked to go out. A dineout-only message while the room is still waiting does not build an order.

If restaurant search returns no OPEN restaurant inside the price rule, clear both cards and use the "no open restaurant" template.

### Restaurant choice

For each distinct craving, call `search_restaurants` with `query` set to that craving and `latitude` and `longitude` set to the hostel. Do not send `limit`; that tool has no limit argument. A failure of one search is caught inside this loop. It does not set `poolieText` to `Swiggy call failed.` and it does not clear a card by itself. Union rows by `id` from the calls that succeeded. If every search fails or the price and status rules leave nobody, take the empty-set path and use `No open restaurant fits this group.` A failed `get_addresses` is treated like a missing address: discount ₹0, `couponNote` `No COD coupon fits`, food order kept. A failed Dineout call keeps the food order and uses the no-table template. `Swiggy call failed.` is only when the chosen restaurant's menu calls all fail, because dishes cannot be chosen. The browser never receives `error.message`.

Drop a row unless `availabilityStatus` is exactly `OPEN`. `costForTwo` is a string. The for-two price is the first integer in that string. This parse is an assumption; the official schema types the field as a string and does not give a sample. If the string has no integer and at least one budget was posted, drop the restaurant. Per person is the integer divided by 2. Drop the restaurant when that per-person figure is more than 2.2 times the mean of the posted budgets. If nobody posted a budget, do not drop on price.

Preliminary score, then the top four:

`0.4 * rating + 0.3 * price_fit + 0.2 * 0.5 + 0.1 * distance`

`rating` is `avgRating / 5`, or 0 when `avgRating` is missing. `price_fit` is `max(0, 1 - abs(per_person - mean_budget) / mean_budget)`, or 0.5 when the mean budget is missing or 0. `distance` is `max(0, 1 - distanceKm / 8)`, or 0.5 when `distanceKm` is missing. Sort by score descending, then `avgRating` descending, then `id` ascending. Take four. The same sort picks the final winner.

For each of those four, call `get_restaurant_menu` with `restaurantId` and the hostel `latitude` and `longitude`. Coverage is the fraction of active members who have at least one diet-legal, in-stock dish at or under their budget whose name contains their craving. Real coverage replaces 0.5 in the score.

The shipped mock search returns these ids and no others: `rest_spice` Spice Route Kitchen, OPEN, rating 4.5, `₹320 for two`, 0.9 km; `rest_biryani` Biryani Gali, OPEN, 4.4, `₹350 for two`, 1.6 km; `rest_green` Green Leaf Thali, OPEN, 4.6, `₹280 for two`, 0.7 km; `rest_rolls` Roll Window, OPEN, 4.1, `₹240 for two`, 1.2 km; `rest_closed` Midnight Dhaba, CLOSED, `₹300 for two`; `rest_far` Silver Platter, OPEN, 4.8, `₹1200 for two`, 7.4 km. Midnight Dhaba is dropped as CLOSED. Silver Platter is dropped on price. Spice Route's menu covers all four CUJ members, so it wins. The test asserts `restaurantId` `rest_spice`, not a handwritten float.

### Dishes

Diet-legal means: veg requires `isVeg` true; egg allows `isVeg` true or a name containing "egg"; non-veg allows any dish. In stock means the official `inStock` number is present and greater than 0. A missing `price` is skipped. An item that has `variations` or `variantsV2` is skipped, because the listed `price` is not the combination price. Price must be at or under the member's budget. A missing budget uses ₹250.

Overlap is the character length of the longest of that member's own cravings that is a case-insensitive substring of the dish name. It is not the longest phrase from the global dish list, so "veg biryani" does not outrank Aarav's craving "biryani". Zero means no match.

For the chosen restaurant and each active member, call `search_menu` with `query` equal to their first craving, or `thali` for veg, `biryani` for `non-veg`, and `roll` for egg when they have no craving; `restaurantIdOfAddedItem` set to the restaurant id; hostel `latitude` and `longitude`; `vegFilter` 1 for veg members and 0 for egg and non-veg. There is no non-veg-only filter.

Follow `nextOffset` while `hasMore` is true, and follow `get_restaurant_menu` pages while `hasMore` is true, up to 3 extra pages, then stop. Read dishes from `items` and from `subcategories[].items`. Official menu-search rows use `menu_item_id`. Category rows from `get_restaurant_menu` use `id`. The normalized id is whichever of those is present.

Among diet-legal, in-stock, at-or-under-budget items, pick the highest overlap. Ties: a non-veg member prefers `isVeg` false; an egg member prefers a name containing "egg"; then the lower price; then the id ascending. If the best overlap is 0, use the same diet, stock, and budget rules and set `note` to `Closest dish`. If nobody qualifies, leave that person off the order. CUJ 1 fixtures must not hit the zero-overlap branch. Aarav's craving is `biryani`, so both Chicken Dum Biryani and Veg Biryani tie on overlap; the non-veg tie-break selects Chicken Dum Biryani at ₹180.

### Shadow cart, coupon, and split

Item total is the sum of chosen prices. Quantity is 1.

Estimated fees, in mock and in live, because the shadow cart is never sent to Swiggy:

| Charge | Rupees |
| --- | ---: |
| Delivery | 40 |
| Packaging | 20 |
| Platform fee | 6 |

The screen says these fees are estimates. The graph does not call `get_food_cart`.

Call `get_addresses` with no arguments. If `needsUserClarification` is true, or `resolution.defaultAddressId` is absent, skip `fetch_food_coupons`, set the discount to ₹0, and set `couponNote` to `No COD coupon fits`. Otherwise call `fetch_food_coupons` with `restaurantId` and that `addressId`. In live mode the card also shows "Coupons are for your saved Swiggy address, not the hostel pin." Restaurant search used the hostel coordinates. The coupon tool uses the saved address, and the docs say coordinates for that call are taken from the address. Mock `defaultAddressId` is `addr_hostel_c` and `needsUserClarification` is false.

The coupon object has `id`, `applicable`, `title`, `subtitle`, `description`, `ribbon_text`, and `terms_and_conditions`. It has no numeric discount. `terms_and_conditions` is an object with optional `bullet_texts`, not a string. `applicable: true` means the coupon can apply to the signed-in user's current Swiggy cart. This flow never writes that cart, so `applicable` is not proof that the shadow item total qualifies. The design still rejects `applicable` false, and it rechecks a parsed minimum against the shadow item total.

Join `title`, `subtitle`, `description`, `ribbon_text`, and each `bullet_texts` entry with single spaces. Match case-insensitively.

*   Reject unless `applicable` is true.
*   Reject if the text contains "online payment only" or "not valid on cash".
*   Mock mode only: also require the whole word "cod" or the phrase "cash on delivery". The letters "cod" inside "code" do not count. Live mode does not require those letters, because `summary.filter_applied` is `"COD only"`.
*   Flat discount is the first "₹N off" or "flat ₹N". Percent is used only when no flat amount is present. Percent is the first "N%" or "N percent", N from 1 to 100. Percent savings use half-up rounding, not banker's rounding.
*   Minimum order is the amount after "above", "over", or "minimum order". Reject when the item total is below it.
*   A coupon with neither a flat amount nor a percent is ineligible.
*   Choose the eligible coupon with the largest savings. Equal savings: the lexicographically smaller `id`. If none, discount is ₹0 and `couponNote` is `No COD coupon fits`.

Discount cannot exceed the item total. Net shared rupees = 66 − discount. `base = trunc(net / n)` toward zero. `remainder = net - base * n`. Walk people who are on the order, in bill order, and add +1 or −1 once per remainder unit. Examples: 16 across four people is 4, 4, 4, 4. 18 across four is 5, 5, 4, 4. −2 across four is −1, −1, 0, 0. Each due is item total plus shared share. The sum of dues equals item total + 66 − discount.

At item total ₹550, `POOL50` wins with discount 50 and `SAVE80` is rejected. At ₹900, `SAVE80` wins with discount 80. `MEGA120` never wins. For CUJ 1 the grand total is ₹566 and each shared share is ₹4.

You are the host in the settlement sentence only. The app collects no payment.

Spice Route mock coupons:

*   `POOL50`, applicable true, title `FLAT ₹50 OFF`, subtitle `On orders above ₹499`, description includes "Cash on Delivery" and "Code POOL50", ribbon `COD`.
*   `SAVE80`, applicable true, title `FLAT ₹80 OFF`, subtitle `On orders above ₹799`, description includes "Cash on Delivery".
*   `MEGA120`, applicable false, title includes "online payment only".

### Dineout alternative

Attach one alternative when a food order exists, so the video does not depend on the words "go out". A Dineout failure does not remove the food order.

Call `search_restaurants_dineout` with `query` "North Indian", hostel `latitude` and `longitude`, and `limit` 5. `limit` is a real optional argument on this tool (default 10, maximum 30). Choose the first row whose name contains "terrace", ignoring case. If several match, choose the smallest `id`. If none match, leave `dineout` null and use the no-table template.

Call `get_restaurant_details` with argument `restaurantId` set to that row's `id`, plus the hostel coordinates. Per head is the first integer in `costForTwo` divided by 2. Read it from the search row, or from `data.restaurant.costForTwo` on the details payload. If no integer is present, omit `perHeadRupees` rather than inventing one. The Terrace Cafe fixture is `₹700 for two`, so per head is 350. The card says `₹350 a head`.

Call `get_available_slots` once, with `restaurantId`, `date` as today's date in Asia/Kolkata (`YYYY-MM-DD`), and the same coordinates. Do not call it for a second date. The mock returns the same three dinner slots for every date: `displayTime` 8:00 PM, 8:30 PM, and 9:00 PM, `slotGroupName` Dinner, `availableInventory` greater than 0. The 8:30 PM deal has `title` "Free dinner", `isFree` true, and `soldOut` false. Select that slot only when inventory is positive and the deal is not sold out. `otherTimes` lists the other `displayTime` values. If 8:30 PM is absent, leave `dineout` null and use the no-table template. The card says the table is not booked. The argument name is `restaurantId`, not `id`.

Mock dineout ids: `dout_terrace` The Terrace Cafe, and `dout_banana` Banana Leaf Room. The name rule selects `dout_terrace`.

### Swiggy guard

`SwiggyAdapter.call` is the only public tool function. Mock and live are branches inside it. Its first action is `assert_readonly`. Nothing else imports `MultiServerMCPClient`, opens `mcp.swiggy.com`, or serves a fixture as a tool result. Graph nodes call `call` only. The node that builds the cart may call `get_addresses` and `fetch_food_coupons`. The coupon node may call `fetch_food_coupons` only.

Allowlist, in this order, and nothing else:

1. `search_restaurants`
2. `search_menu`
3. `get_restaurant_menu`
4. `fetch_food_coupons`
5. `get_addresses`
6. `search_restaurants_dineout`
7. `get_restaurant_details`
8. `get_available_slots`

Any other name raises `ReadOnlyViolation` before a fixture function or a client import. That includes `place_food_order`, `book_table`, `update_food_cart`, `apply_food_coupon`, `flush_food_cart`, `confirm_order`, `create_cart`, `create_address`, `delete_address`, `get_food_cart`, and `render_restaurants_dineout`.

`call` returns a normalized payload, not the transport envelope. The live branch builds that payload as follows.

*   Food and Dineout URLs are `https://mcp.swiggy.com/food` and `https://mcp.swiggy.com/dineout`. Connect Food first, then Dineout, with `langchain_mcp_adapters.client.MultiServerMCPClient`, transport `streamable_http`, and header `Authorization: Bearer {token}`. One OAuth token is sent to both. `SWIGGY_ACCESS_TOKEN` is that OAuth 2.1 access token from Swiggy's phone-OTP flow. This app does not refresh it. A 401 becomes `{"detail":"Swiggy token was rejected"}` with no upstream body.
*   If mode is live and the token is missing or blank, raise before the client import.
*   Drop server tools whose names are not on the allowlist. Invoke only the requested allowlisted name. Do not keep a raw client for a later call.
*   If `structuredContent` is an object with `success` false, the adapter raises a fixed failure and does not invent a restaurant. It does not return `error.message` to the graph. The restaurant-search loop catches that failure and continues. `get_addresses` and Dineout failures are caught as the restaurant section describes. Only a total menu failure for the chosen restaurant sets `poolieText` to `Swiggy call failed.` and clears both cards. The HTTP status is 200 for that room action so the chat still renders. The body does not contain the upstream message.
*   Otherwise treat `structuredContent` as the payload when it contains the business keys (`restaurants`, `coupon_sections`, `resolution`, `slots`, `items`, or `categories`). Unwrap a nested `.data` only for `get_restaurant_details`, whose restaurant sits at `data.restaurant`.
*   If `structuredContent` is missing, parse the first `content` text block as JSON and use its `data` field when present. This is the documented Dineout fallback.
*   Model and Swiggy failures returned to the browser are fixed sentences. They must not contain `Authorization`, the token, or the model key.

Health `GET /api/health` returns 200:

```json
{
  "mode": "mock",
  "llmKeySet": false,
  "allowlist": [
    "search_restaurants",
    "search_menu",
    "get_restaurant_menu",
    "fetch_food_coupons",
    "get_addresses",
    "search_restaurants_dineout",
    "get_restaurant_details",
    "get_available_slots"
  ]
}
```

`llmKeySet` is true only when `LLM_API_KEY` is non-empty after trimming. The token and the key are never in the body.

### Radar data and model

Nine hostels: A Neem Court (capacity 280, veg share 0.42, distance to gate 0.35 km), B River Block (320, 0.30, 0.55), C Mango Yard (240, 0.48, 0.20), D Cedar Wing (180, 0.62, 0.80), E Lotus Court (260, 0.38, 0.45), F Palm House (200, 0.70, 0.60), G Jasmine House (220, 0.78, 0.50), H Banyan Block (340, 0.28, 0.90), I Coral Wing (190, 0.55, 0.30). Hostel codes are 0–8 in that order.

Slots, in order, codes 0–4: breakfast 0.45, lunch 1.20, snacks 0.65, dinner 1.40, late_night 0.80. Weekday factors from the civil weekday, Monday through Sunday: 0.92, 0.96, 1.00, 1.02, 1.12, 1.28, 1.22. Friday 11 December 2026 uses 1.12. Weekend is Saturday and Sunday.

History is every hostel, slot, and day from 15 December 2025 through 14 December 2026 inclusive. Expected orders before noise:

`max(0.4, capacity / 22 * slot_factor * weekday_factor * exam_factor * fest_factor * mess_factor * allowance_factor * trend * (1 - 0.08 * distance_to_gate))`

Exam factor is 2.15 for late night, 1.30 for dinner, and 1.05 otherwise, on exam dates. Fest multiplies by 1.70. Mess closed multiplies by 2.30. The 1st of a month multiplies by 1.18. Trend is `1 + 0.12 * (day - 2025-12-15).days / 365`. Draw with `numpy.random.default_rng(42).poisson(mean)` once per cell, looping hostel A–I, then date, then slot. That loop order is part of the series. A different loop is a different series even with seed 42.

Exam ranges, inclusive: 8–19 December 2025, 13–24 April 2026, 1–18 December 2026. Fests, inclusive: 13–15 February 2026 and 18–20 September 2026. Mess closed: 25 December 2025, 26 January 2026, 14 March 2026, 15 August 2026, 2 October 2026, 27 November 2026, 8 December 2026.

Features are known before the slot being predicted. Every lag is the same hostel. `lag_slot` is the previous slot that day, or yesterday's late night for breakfast. `lag_day` is the same slot yesterday. `lag_week` is the same slot seven days earlier. `roll7` and `roll28` are means of earlier same-slot days only, not including the row's own orders. If fewer than 7 or 28 earlier days exist, the value is NaN. Do not impute. A training row uses no order from 17 November 2026 onward.

Other columns: `dow` Monday 0 through Sunday 6, `slot_code` 0–4, `month` 1–12, `days_to_exam` (0 on an exam day, otherwise days until the next exam start, capped at 30, and 30 when no later exam exists), flags 0 or 1 for exam, fest, mess closed, weekend, and allowance day (day-of-month 1), plus capacity, veg share, distance to gate, and hostel code.

Train on rows that have `lag_week`, with date before 17 November 2026. Rows with `lag_week` and a NaN `roll28` stay in training. Hold out 17 November 2026 through 14 December 2026 inclusive: 28 days, 9 × 5 × 28 = 1260 rows. The hold-out does not drop rows for missing lags.

Model: `lightgbm.LGBMRegressor(n_estimators=180, learning_rate=0.08, num_leaves=31, subsample=0.9, colsample_bytree=0.9, bagging_freq=1, random_state=42, n_jobs=1)`. `bagging_freq=1` is required so `subsample` is actually used. Objective is the library default L2 regressor. Predictions are clipped at 0.

Baselines on the same 1260 rows: seasonal naive is `lag_week`; rolling mean is `roll7`. Both are lag-only. They do not receive the event flags. MAE is the mean of `|actual - clipped_prediction|` on those rows, using the unrounded clipped float. WAPE divides the sum of those absolute errors by the sum of actual orders. The two cannot reverse each other. Peak-slot recall uses the glossary rule on the same unrounded values. Compute and store these metrics before any recursive write-back.

The acceptance test records the three MAEs. It does not require LightGBM to win as proof of model class. The screen uses the footnote in CUJ 4. A lower LightGBM MAE is the expected result of giving the tree the generator's event switches, and of giving it day-of-week while `roll7` averages the week. Fest dates are outside this hold-out. Exam dates 1–18 December 2026 and mess-closed dates 27 November and 8 December 2026 are inside it.

Display integers, heatmap counts, series points, batching order counts, and the next-7-days strip use `floor(clipped + 0.5)` on values that are already clipped at 0. Streak maths do not use those integers. Recursive lag history stores the unrounded clipped float. The chart's `forecast` is the display integer. The metric table is not recomputed from those integers.

The heatmap date is 11 December 2026. Cells from lunch through late night use that day's earlier actual slot as `lag_slot`. Breakfast uses 10 December late night. The series is Hostel C, `late_night`, one-step, 17 November through 14 December 2026.

Event impact is the mean of simulated actual orders on the flagged rows divided by the mean of the other rows, minus 1, on the full history 15 December 2025–14 December 2026. Exam impact uses late night only. Fest and mess closed use all slots. Overlapping flags stay mixed. The bars restate the generator. They are not a campus measurement. No percentage is hardcoded.

The next 7 days are 15–21 December 2026, recursive, one hostel and slot at a time in slot order, after metrics are stored. Do not replace an actual on or before 14 December 2026.

The API trains once on the first `/api/radar` call in the process and reuses the memory.

Radar routes take no query string. The page's heatmap, series, and batching cell are fixed: 11 December 2026, hostel C, late night.

`GET /api/radar` returns `dataLabel` `Simulated data`, `footnote` set to the CUJ 4 sentence, `metrics` (three objects in order, labels `Seasonal naive`, `7-day rolling mean`, `LightGBM`, fields `mae`, `wape`, `peakSlotRecall`), `events` (`examLateNight`, `fest`, `messClosed`, each a relative lift), `streaks`, and `next7Days`. Streak objects are `{hostelId, lateNightMean, pooledOrders, weeklyTarget, reward}`. `lateNightMean` is that hostel's historical late-night average, unrounded. `next7Days` is hostel C, dates 2026-12-15 through 2026-12-21, five slots, display integers.

`GET /api/radar/heatmap` returns `{dataLabel, date: "2026-12-11", weekday: "Friday", cells: [{hostelId, slot, orders}]}` with 45 cells.

`GET /api/radar/series` returns `{dataLabel, hostelId: "C", slot: "late_night", points: [{date, actual, forecast}]}` with 28 points.

### Batching nudge

This is a scenario. The join-rate constants are assumed. They are not a measured response to a discount.

Inputs are the selected cell's display-integer forecast, an incentive of 0, 5, 10, 15, 20, 25, 30, 35, or 40 rupees, and a join threshold of 3. Rider capacity is 4. The ordinary delivery fee is ₹40.

Join rate = `min(0.92, 0.22 + incentive / 40 * 0.62)`. Joiners = `round(orders * join_rate)` with Python 3 round-half-even, which does not arise for the locked examples below. The discount is unlocked only when joiners are at least 3 and the incentive is above 0. Trips before = one trip per order. Trips after = orders that did not join, plus `ceil(joiners / 4)`. These trip formulas still run when the discount is locked. Trips saved = max(0, before − after). Joiners pay `40 - incentive` when unlocked, and ₹40 otherwise. Everyone else pays ₹40. The displayed field is mean delivery rupees avoided per order, including orders that still pay ₹40: `40 - (total fees / orders)`. ETA is +8 minutes when joiners are at least 1, else 0.

For `orders` 0, every numeric field is 0, `unlocked` is false, and the formula does not divide.

Locked checks: 24 orders and incentive ₹0 give joiners 5, unlocked false, trips 24 then 21, trips saved 3, rupees avoided 0.00, ETA 8. Incentive ₹40 gives join rate 0.84, joiners 20, unlocked true, trips 24 then 9, trips saved 15, total fees 160, rupees avoided 33.33, ETA 8.

`POST /api/radar/batching` body is `{"orders": <int>, "incentive": <int>}`. Any other incentive, a missing field, or a negative `orders` is 400 `{"detail":"Invalid batching input"}`. The response includes `dataLabel`, `tripsBefore`, `tripsAfter`, `tripsSaved`, `savedPerStudent` (half-up to 2 decimals), `unlocked`, `etaChangeMinutes`, and `joiners`. The panel text is `This is a scenario, not a measured result.`

### Campus Streaks

Approved rule: targets differ by hostel because each one uses that hostel's own history. `lateNightMean` is the mean of that hostel's actual `late_night` orders across the simulated history, 15 December 2025 through 14 December 2026. That slot is the 10 PM–2 AM window. It is not the recursive forecast and it is not an all-slot weekly total. `pooledOrders = lateNightMean * 0.35`. `weeklyTarget = clamp(ceil(pooledOrders * 1.2), 2, 7)`. Reward is `Dineout 15% for the group` when the target is 5 or more, `Free delivery on the next pooled order` when it is 3 or 4, and `₹40 off the next pooled order` when it is 2. The screen states: `The target uses each hostel's own historical late-night average (10 PM–2 AM), not a single weekly total. Pooled orders are 35% of that average. The target is a 20% stretch.`

The nine hostels must not all receive the same target. Pure function checks, independent of the generator: mean 10 → target 5 and the Dineout reward; mean 8 → target 4 and free delivery; mean 4 → target 2 and ₹40 off.

### Screens and visual rules

Tokens live in `DESIGN.md`.

| Token | Hex | Use |
| --- | --- | --- |
| orange | `#FF5200` | Wordmark, heatmap peak |
| orange-deep | `#C2410C` | Primary buttons, white label text |
| orange-soft | `#FFF1E8` | Poolie bubble, selected chip |
| ink | `#1C1917` | Text |
| ink-soft | `#44403C` | Secondary text |
| paper | `#FFFFFF` | Cards |
| mist | `#F6F3EF` | Page background |
| line | `#E7E0D8` | Borders |

Display face: Bricolage Grotesque, weights 600–800, through `next/font/google`. Body and numbers: Figtree, weights 400–700, tabular numbers for money. Fallback: Palatino, then Georgia. Do not use Inter, Roboto, Arial, `system-ui`, or a purple gradient. Do not draw the Swiggy logo. Do not vendor font files. A failed request to `fonts.googleapis.com` or `fonts.gstatic.com` does not fail the screenshot gate. An application `console.error`, and `documentElement.scrollWidth > innerWidth + 1`, do fail it.

Diet colours: Veg `#1F7A4D`, Egg `#B45309`, Non-veg `#9A3412`, with the word as well as the colour.

Desktop `/pool` is two columns at 1024 px and above: thread on the left, order and Dineout on the right. Below that they stack, chat first. A wide chart scrolls inside its card. The page does not scroll sideways.

Landing `/` shows the title Campus Pool and links to `/pool` (Hostel chat) and `/radar` (Demand radar).

### Schedule

Tuesday 15 December 2026 is this design day. No feature work happens on it. The build days are Wednesday 16 through Saturday 19 December. Freeze is the end of Saturday 19 December. Recording is Sunday 20 and Monday 21. Submission is Tuesday 22 December, 11:59 PM IST.

| Day | Work | Stop if |
| --- | --- | --- |
| Wed 16 Dec | Milestone 1. Parser, fixtures, guard, coupon, split, graph, CUJ 1 money. | The four Milestone 1 test files fail |
| Thu 17 Dec | Milestone 2. Generator, LightGBM, radar routes, batching, streaks. | `pytest` fails |
| Fri 18 Dec | Milestone 3. Screens, README, `scripts/dev.sh`, browser walk of CUJ 1 and CUJ 4. | Build fails, or the screenshot gate fails |
| Sat 19 Dec | Freeze. Fix only a CUJ that cannot be repeated. | A scripted play produces two different totals |
| Sun 20–Mon 21 Dec | Vraj records. Code changes only for a blocker he hits on camera. | — |
| Tue 22 Dec | He submits. No new scope. | — |

The four build days assume this document is approved on 15 December and the paused tree is edited, not replaced. If a day is lost, cut in this order: the rephrase call, the edit path, Docker Compose, then streaks and the recursive week. Do not cut the scripted bill, the read-only guard, the Dineout card on the mock path, the metric table, the one-step chart, or the screenshots. Live mode stays in the guard tests with a fake client. A real token is not required to finish.

Prophet, accounts, and a second forecast model are not on this schedule.

## Alternatives Considered

### Alternative A: Let the model pick the restaurant, the coupon, and the split

*   **Pros:** Fewer hand-written rules. The chat can sound more varied.
*   **Cons:** The same four messages can produce different money on two takes. The model can invent a discount.
*   **Reason for rejection:** Rejected by author: the recording has to be repeatable, so money stays in ordinary code. The model only parses text and may rephrase a sentence the code already wrote.

### Alternative B: Call `update_food_cart` so the coupon and fees come from Swiggy

*   **Pros:** Fees and coupon eligibility would match a real cart.
*   **Cons:** The tool writes the signed-in user's Food cart. The docs mark it mutating. `applicable` on a coupon refers to that cart, which this app never writes.
*   **Reason for rejection:** Rejected by author: the prototype is read-only. Fees are labelled estimates. A parsed minimum is checked against the shadow item total.

### Alternative C: Prophet, or a second LightGBM that sees only lags

*   **Pros:** A second model could separate "trees beat lags" from "the tree was shown the exam flag".
*   **Cons:** Prophet pulls a heavy install. A second model is another training path in a four-day build. The radar's job is to show the simulated pattern and to say what the comparison is.
*   **Reason for rejection:** Rejected by author: both are out of this submission. The metric footnote states the feature gap instead of implying a model-class win.

### Alternative D: A free tool-calling loop

*   **Pros:** Adding a tool later does not require a graph edit.
*   **Cons:** The loop can call a mutating tool if it is visible, and two runs can take different paths.
*   **Reason for rejection:** Rejected by author: the graph is a fixed sequence. The model request has no tool list. The allowlist is a second gate, and it contains only the eight tools that sequence calls.

### Alternative E: Chalkboard-green "notice board" visual

*   **Pros:** It was an earlier visual direction.
*   **Cons:** Vraj replaced it with Swiggy-like orange, white surfaces, and rounded cards.
*   **Reason for rejection:** Rejected by author: the override wins. Logo artwork is still not copied.

### Alternative F: All-slot weekly streak targets

*   **Pros:** It uses the whole forecast.
*   **Cons:** Capacity, five slot factors, 0.35, and 1.2 put every hostel above the clamp of 7. The table would show one reward.
*   **Reason for rejection:** Rejected by author: the target uses the late-night mean so the three reward bands can occur. This choice is listed under Open Questions so Vraj can reverse it at approval.

## Non-Functional Requirements

### Security and privacy

*   The repo and any recording stay private. `scripts/dev.sh` binds uvicorn to `127.0.0.1:8000` and the web app to `127.0.0.1:3000`. Do not add a public host or a deploy command.
*   Compose service names are `api` and `web`. Inside the containers the processes listen on `0.0.0.0`. The host publishes only `127.0.0.1:3000:3000` and `127.0.0.1:8000:8000`. The web service sets `API_PROXY_URL=http://api:8000`. No image is pushed. Listening on `127.0.0.1` inside a container would make the published port unreachable, so the loopback restriction is on the host publish, not on the container bind.
*   `SWIGGY_ACCESS_TOKEN` and `LLM_API_KEY` are read from the environment. They are not written to the repo, logs, health JSON, or the browser. `.gitignore` contains `.env`. `.env.example` has empty values. `dev.sh` and Compose pass those two secrets only to the API process.
*   The browser talks only to the Next.js origin. It calls `/backend/api/...`. The rewrite source is `/backend/:path*` and the destination is `${API_PROXY_URL}/:path*` or `http://127.0.0.1:8000/:path*`. The demo call `POST /backend/api/pool/rooms/{id}/demo` arrives at the API as `POST /api/pool/rooms/{id}/demo`.
*   The live bearer token is sent only to `mcp.swiggy.com`, only as the Authorization header.

### Demo reliability

*   CUJ 1 uses fixtures and the keyword parser. It has no network dependency besides the two local processes.
*   Play can be pressed twice. The second press resets the room and produces the same totals.
*   An empty model key makes no model request. A failed parse does not rephrase and does not change a rupee. Live mode without a token returns 400 and does not pretend to be mock.

### Performance

*   The radar trains once per API process.
*   With an empty model key, the scripted chat's HTTP call finishes in under 5 seconds. The browser then spaces the four pairs for the camera. A key-set success path may use up to 8 seconds for parse and 8 seconds for rephrase, per message. That path is not the video path.

### Risks and mitigations

| Risk | What we do |
| --- | --- |
| A second function calls Swiggy without the guard | One `call`. The verifier fails the milestone if another file imports the MCP client or opens `mcp.swiggy.com`. |
| Coupon text has no amount | The coupon is ineligible. Discount stays ₹0. The note is `No COD coupon fits`. |
| `applicable` describes Swiggy's cart, not the shadow cart | False rejects the coupon. True still has to pass the parsed minimum against the shadow item total. |
| A reader treats the MAE gap as proof that trees beat lags | The table carries the feature-gap footnote. No second model is trained. |
| The hold-out chart is read as live Swiggy demand | Radar titles say Simulated data. |
| Rooms vanish when the API restarts | The page creates a new room and plays again when demo returns 404. The README says to start the apps, then press Play. |
| 16–19 December loses a day | The cut order in the schedule is the only extra scope removal. |
| The paused tree disagrees with this document | Change the code. Do not change this document unless Vraj approves that edit. |

--------------------------------------------------------------------------------

### Additional Resources

*   Swiggy builder docs, the local file the MCP review read. Tool names and the unwrap rules above come from that dump.
*   Visual tokens: `DESIGN.md`.

### Future Improvements

*   **Live recording.** A short live segment if Vraj completes the phone OTP on his own machine.
*   **Survey weights.** Replace 0.35, the event multipliers, and the join-rate constants with survey answers.
*   **A lag-only model**, after the submission, if a model-class comparison is worth a second training path.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

Do not start until Vraj approves this document. One milestone is implemented, then a fresh verifier checks it against this document and writes `docs/VERIFICATION_LOG.md`. The executor does not edit that log. Each entry has `milestone`, `command`, `exitCode`, and `result` (`pass` or `fail`).

The 15 December tree may already contain files marked Modify. Create a listed file if it is missing. Change a listed file until it matches this document. An unlisted file that the running app imports, and that contradicts this document, is rewritten or removed in the milestone that owns that behaviour. Do not add a dependency, a page, or a route that is not listed here. Do not delete the document to match the tree.

Pinned stacks, already chosen, and not to be bumped to another major: Python 3.12. API floors in `services/api/requirements.txt`: fastapi>=0.115.0, uvicorn>=0.32.0, pydantic>=2.9.0, pydantic-settings>=2.6.0, langgraph>=0.2.60, langchain-core>=0.3.20, langchain-mcp-adapters>=0.1.0, httpx>=0.27.0, pandas>=2.2.0, numpy>=2.0.0, lightgbm>=4.5.0, scikit-learn>=1.5.0, pytest>=8.3.0. Web: next ^15.1.6, react and react-dom ^18.3.1, recharts ^2.15.4, tailwindcss ^3.4.17. The LLM client uses `httpx` with an 8-second timeout. No React 19.

`.env.example` lines, in order, values empty: `SWIGGY_MODE=`, `SWIGGY_ACCESS_TOKEN=`, `LLM_API_KEY=`, `LLM_BASE_URL=`, `LLM_MODEL=`, `API_PROXY_URL=`. Empty `SWIGGY_MODE` means mock. Empty `LLM_BASE_URL` means `https://api.openai.com/v1`. Empty `LLM_MODEL` means `gpt-4o-mini`. Empty `API_PROXY_URL` means `http://127.0.0.1:8000`.

### Milestone 1 — API contract, guard, and CUJ 1 money

Implement the room routes, parser, score, dishes, coupons, split, Dineout selection, and guard exactly as written above. Files:

*   `services/api/requirements.txt` (Modify)
*   `services/api/pytest.ini` (Modify)
*   `services/api/app/main.py` (Modify)
*   `services/api/app/config.py` (Modify)
*   `services/api/app/swiggy/allowlist.py` (Modify)
*   `services/api/app/swiggy/fixtures.py` (Modify)
*   `services/api/app/swiggy/mock.py` (Modify)
*   `services/api/app/swiggy/live.py` (Modify)
*   `services/api/app/swiggy/adapter.py` (Modify)
*   `services/api/app/agent/parse.py` (Modify)
*   `services/api/app/agent/scoring.py` (Modify)
*   `services/api/app/agent/coupons.py` (Modify)
*   `services/api/app/agent/split.py` (Modify)
*   `services/api/app/agent/llm.py` (Modify)
*   `services/api/app/agent/graph.py` (Modify)
*   `services/api/app/agent/rooms.py` (Modify)
*   `services/api/tests/test_allowlist.py` (Modify)
*   `services/api/tests/test_split.py` (Modify)
*   `services/api/tests/test_coupons.py` (Modify)
*   `services/api/tests/test_agent.py` (Modify)

Tests, and the assertions they lock:

*   `test_allowlist_contents`: the eight names, in the order in the guard section.
*   `test_forbidden_tools_raise_before_network`: on mock and on live, `place_food_order`, `book_table`, `update_food_cart`, `apply_food_coupon`, `get_food_cart`, and `not_a_tool` raise `ReadOnlyViolation`, and `MultiServerMCPClient` is not constructed. A blank live token raises before that constructor.
*   `test_keyword_parser_cuj1_lines`: the four rows in the parser table, including case as written in CUJ 1.
*   `test_cuj1_demo_money`: create a room, post demo, status 200, `restaurantId` `rest_spice`, lines Paneer Roll, Chicken Dum Biryani, Egg Roll, Veg Manchurian at 120, 180, 110, 140, `couponCode` `POOL50`, `grandTotalRupees` 566, dues 124, 184, 114, 144, `dineout.restaurantId` `dout_terrace`, `selectedTime` `8:30 PM`, `perHeadRupees` 350, `isFree` true.
*   `test_diya_only_does_not_order`: one message from Diya, `order` null, `poolieText` `Diya is in. Who else is in?`
*   `test_split_remainder_display_order`: nets 16, 18, and −2 across the four members give the examples in the split section.
*   `test_save80_threshold`: `POOL50` at item total 550, `SAVE80` at 900. `test_mega120_never_wins`.
*   `test_coupon_code_is_not_cod`: the word "code" without "cash on delivery" or a whole-word "cod" does not qualify a mock coupon.
*   `test_llm_empty_key_makes_no_request` and `test_llm_non_json_keeps_cuj1_money`.

Milestone 1 is done when this command exits 0:

`cd services/api && .venv/bin/pytest tests/test_allowlist.py tests/test_split.py tests/test_coupons.py tests/test_agent.py`

Do not require `test_forecast.py` in this milestone. If that file is collected by a bare `pytest` and fails for Milestone 2 reasons, Milestone 1 still uses the command above.

### Milestone 2 — Radar

Implement the generator, features, model, baselines, recursive week, batching, streaks, and radar routes exactly as written above. Files:

*   `services/api/app/radar/generate.py` (Modify)
*   `services/api/app/radar/forecast.py` (Modify)
*   `services/api/app/radar/simulate.py` (Modify)
*   `services/api/app/main.py` (Modify)
*   `services/api/tests/test_forecast.py` (Modify)

Tests:

*   `test_holdout_1260`: 1260 rows. Metrics exist for all three methods and were computed from unrounded clipped predictions. The response footnote text is present on `GET /api/radar`.
*   `test_rng_loop_is_hostel_date_slot`: the first Poisson draw uses hostel A, 15 December 2025, breakfast. This locks the loop order.
*   `test_batching_24_orders`: the ₹0 and ₹40 records in the batching section, exactly.
*   `test_streak_reward_bands`: means 10, 8, and 4 produce targets 5, 4, and 2 and the three reward sentences.
*   `test_heatmap_friday`: `date` `2026-12-11` and `weekday` `Friday`.

Milestone 2 is done when `cd services/api && .venv/bin/pytest` exits 0 and no test file other than the five named in Milestones 1 and 2 exists.

### Milestone 3 — Web app, script, and screenshots

Files, and no other hand-written web source:

*   `DESIGN.md` (Modify)
*   `apps/web/package.json` (Modify) with `"dev": "next dev --hostname 127.0.0.1 --port 3000"` and `"build": "next build"`
*   `apps/web/next.config.ts` (Modify) with the rewrite in the security section
*   `apps/web/tsconfig.json` (Modify)
*   `apps/web/tailwind.config.js` (Modify)
*   `apps/web/postcss.config.js` (Modify)
*   `apps/web/app/layout.tsx` (Modify)
*   `apps/web/app/page.tsx` (Modify)
*   `apps/web/app/globals.css` (Modify)
*   `apps/web/app/icon.svg` (Modify)
*   `apps/web/app/pool/page.tsx` (Modify)
*   `apps/web/app/radar/page.tsx` (Modify)
*   `apps/web/components/Header.tsx` (Modify)
*   `apps/web/components/PoolApp.tsx` (Modify)
*   `apps/web/components/RadarApp.tsx` (Modify)
*   `apps/web/lib/api.ts` (Modify)
*   `apps/web/lib/types.ts` (Modify)
*   `README.md` (Modify)
*   `.env.example` (Modify)
*   `.gitignore` (Modify) so `.env` is ignored
*   `scripts/dev.sh` (Create)
*   `docker-compose.yml` (Create)
*   `services/api/Dockerfile` (Create)
*   `apps/web/Dockerfile` (Create)
*   `docs/VERIFICATION_LOG.md` (Create, verifier only)

The pool page implements CUJ 1 and CUJ 2. The radar page implements CUJ 4, including the footnote, the Friday heatmap, the scenario line, the next-7-days strip, and the streaks sentence. There is no `/chat` route.

`scripts/dev.sh` starts uvicorn `app.main:app --host 127.0.0.1 --port 8000` and the web `dev` script, and stops both on exit. Compose follows the security section.

The README documents the six environment names and their empty-value defaults, mock with no key, in-memory rooms, and this three-minute script: landing (about 20 seconds), play the chat through the split (about 90 seconds), point at Dineout and the confirm sentence (about 30 seconds), radar footnote, Friday heatmap, slider, streaks (about 60 seconds).

Screenshot files, after both apps are up in mock mode with no LLM key, headless Chromium:

*   `design/qa/chat-1440x900.png`
*   `design/qa/chat-375x812.png`
*   `design/qa/radar-1440x900.png`
*   `design/qa/radar-375x812.png`

The chat image is taken after Play has revealed the fourth message, and it includes the bill and the Dineout card. Viewports are 1440×900 and 375×812.

Milestone 3 is done when `npm run build` in `apps/web` exits 0, the screenshot gate passes, and the README script can be followed with no key.

### Verification Plan

*   **Compilation/Build:** `cd apps/web && npm run build`. Python: the pytest commands above.
*   **Unit Tests:** Milestone 1 command, then `cd services/api && .venv/bin/pytest`.
*   **Static Analysis & Linting:** `cd services/api && .venv/bin/python -m compileall app`. TypeScript is checked by `next build`. Do not add a new linter. `eslint.ignoreDuringBuilds` may stay true.
*   **Test Coverage Requirement:** Not a percentage. The named tests must exist and pass.
*   **E2E/Integration:** CUJ 1 through the demo endpoint, then the browser walk. The verifier reads this document, runs the commands, walks CUJ 1 and CUJ 4, and does not take the executor's word for a pass.

--------------------------------------------------------------------------------

*Drafted with EGM*
