# Goldfish reviews

*   **Design:** `docs/design/ELEPHANT.md`
*   **Date:** 2026-12-15
*   **Status:** Revised. Waiting for Vraj's approval. No further feature work until then.

Reviewers were fresh subagents. Each one was told to read only `docs/design/ELEPHANT.md`. The Swiggy reviewer was also allowed to read the local builder dump `llms-full_59d4.txt`. None of them were given this chat, `PLAN.md`, or the application source.

## How this followed EGM, and where it did not

EGM's review skill runs five stages: zoom out, comprehension, critic, a second zoom out, and implementation readiness. Those stages were run. The lenses Vraj named (feasibility, the demo journey, Swiggy MCP correctness, read-only safety, forecasting, and the 16–22 December window) were separate reviewers on the same snapshot.

Departures from the skill, and why:

*   The skill stops after each stage and asks one question. Vraj asked for the full pass, a revision, and a report, then a stop. The interactive gates were not used.
*   Zoom-out and the implementation-readiness skill both want the reviewer to search the codebase. Vraj's rule was stricter: reviewers see the design, not the source. They did not search the code. After the reviews, fixture ids and the existing dependency floors were copied into the design so the pins match the paused tree. That copy was done by the author, not by a goldfish.
*   Stages ran in parallel on one snapshot, then the document was revised, then one intermediate zoom-out read only the revised document. EGM would have fed earlier reports into later stages. Parallel reviews were used so no reviewer saw another reviewer's notes.

"Fixed" means the design text changed. "Rejected" means the design kept the earlier rule, with the reason below. No application source was edited in this pass.

## Feasibility and timeline

**1. Blocker. The schedule's weekdays contradicted the calendar.** Fixed. Tuesday 15 December 2026 is a Tuesday, so 11 December 2026 is Friday, 16 December is Wednesday, 19 December is Saturday, and 22 December is Tuesday. The schedule table now uses those names. The build window is Wednesday 16 through Saturday 19. The cut order, if a day is lost, is the rephrase call, the edit path, Docker Compose, then streaks. The scripted bill, the guard, the mock Dineout card, the metric table, and the screenshots stay.

**2. Major. The radar restates the simulator, and streaks were not in the roommate problem.** Partially fixed. The metric table now says a lower error is expected because LightGBM sees event flags the baselines do not. Rejected the request to drop streaks and the recursive week: the brief asks for a Campus Streaks recommender. The streak base was changed so the table is not one repeated reward. See Open Questions.

**3. Major. Live mode, Compose, a second model call, and the edit path are more than the mock demo needs.** Rejected as cuts from the default scope. The brief asks for live mode, Compose, and an LLM parse. The video path is mock with an empty key, so it does not wait on the model. Live mode is specified and is not required to finish. The cut order above is what happens if a day is lost.

**4. Major. Confirm registration before building.** Rejected as a build gate. The form closed on 7 December. This prototype does not contact Swiggy, and registration does not change the build. It stays an open question for Vraj.

**5. Nit. `get_food_cart` and `render_restaurants_dineout` are allowlisted but unused.** Fixed. The allowlist is the eight tools the graph calls. Both names now raise `ReadOnlyViolation`.

No false compromise was reported on the first snapshot. The forecast footnote was added so the MAE gap is not presented as proof that a tree beats lags.

## Comprehension

The paraphrase matched the proposal: a private two-screen prototype, a shadow cart, and a simulated radar. The "existing system" paraphrase matched the document: Swiggy searches for one user, and the paused tree is not the spec.

**1. Blocker. Diet and craving matches were lowercase while the script is title case.** Fixed. Diet, craving, intent, and coupon text match case-insensitively. The four script lines have a pinned parse table.

**2. Major. "COD" in the glossary versus "cod" in the matcher.** Fixed. Matching is case-insensitive. The whole word is required, so "code" does not count. Live mode does not also require the letters, because the coupons tool is already COD-only. See the MCP section.

**3. Major. One sentence discarded the keyword result whenever a key was set.** Fixed. The keyword parser always runs first. A failed model call keeps it whole.

**4. Major. Model JSON uses `likes`, and the keyword parser uses cravings.** Fixed. A valid `likes` array replaces cravings. `dislikes` and `allergies` are stored and ignored by the maths. Invalid fields keep the keyword value.

**5. Major. Intent `dineout` had no effect.** Fixed by stating the rule. The table card is attached whenever a food order exists. A dineout-only message does not build an order. Rejected a separate dineout path: the video must show the card without depending on those words.

**6. Major. The waiting line was never written, because the wait path stopped before the present step.** Fixed. The collect step writes the waiting template and clears both cards.

**7. Major. "Under" versus "at or under", and overlap was undefined.** Fixed. The rule is at or under the budget everywhere. Overlap is the length of the longest listed craving contained in the dish name. Diet-legal is defined. Ties break by diet preference, then lower price, then id.

**8. Major. The preliminary score was not a formula.** Fixed. It is the final weights with coverage set to 0.5. Ties sort by score, then rating, then id.

**9. Major. Negative shared rupees did not say which division to use.** Fixed. Toward-zero quotient, then a remainder walk in bill order, with examples for 16, 18, and −2.

**10. Major. An unparseable coupon both "shows the title" and says no coupon fits.** Fixed. The coupon is ineligible. The note is `No COD coupon fits`. The browser does not receive the upstream body.

**11. Major. Callers were told to read `structuredContent.data`, and mock was told to return the inner object.** Fixed. `call` returns a normalized payload. The live branch follows the unwrap rules in the MCP section.

**12. Major. Slot date could miss the fixture on recording day.** Fixed. Mock slots are the same three dinner times for every date. The North Indian fixture includes The Terrace Cafe. If it or 8:30 PM is missing, the food order stays and the no-table line is used.

**13. Major. A failed search both aborted the room and was supposed to keep the other results.** Fixed in the revision and again after the intermediate zoom-out. One failed restaurant search is caught and the loop continues. All searches failing uses the no-open line. A failed address lookup skips the coupon and keeps the order. A failed Dineout call keeps the order. Only a total menu failure for the chosen restaurant uses `Swiggy call failed.`

**14. Major. Two model calls could each wait 8 seconds, against a single 8-second cap.** Fixed. Each parse timeout is 8 seconds. Rephrase runs only after a successful parse, with its own 8-second timeout. CUJ 3 skips the rephrase. The under-5-second rule applies only when the key is empty. Four timeouts may take 32 seconds. That path is not the video.

**15. Major. A short rephrase could invent an amount.** Fixed. Templates are written out and contain no rupee amounts. A rephrase that adds `₹`, a dish, or a restaurant not in the template is discarded.

**16. Major. The order card was both always "simulated" and "live" in live mode.** Fixed. The order badge follows the mode. Radar stays `Simulated data` in both modes, because the history is simulated.

**17. Blocker. 11 December was called Friday, and the schedule called 16 December Tuesday.** Fixed. 11 December 2026 is Friday. The schedule weekdays were wrong and are corrected. Weekday factors use the civil weekday.

**18. Major. Seed 42 did not fix the series, and several features were undefined.** Fixed. Draws use `numpy.random.default_rng(42)` in hostel, then date, then slot order. Weekend is Saturday and Sunday. `roll28` stays NaN when the window is short and is not imputed. `days_to_exam` is 30 when no later exam exists. `bagging_freq` is 1 so subsample is used. `n_jobs` is 1.

**19. Major. MAE, the heatmap, and batching did not say whether predictions are rounded.** Fixed. Metrics use the unrounded clipped float. Display, heatmap, series, batching, and the next-7-days strip use half-up on non-negative clipped values. Streak maths use the unrounded late-night mean.

**20. Major. CUJ 4 said trips before change when the slider moves.** Fixed. Trips before stay equal to the order count. Trips after, trips saved, and rupees avoided can change.

**21. Major. The next-7-days strip was easy to miss as a screen.** Fixed. It is a visible strip and a field on `GET /api/radar`.

**22. Major. The `/backend` rewrite did not say what path the API receives.** Fixed. The browser calls `/backend/api/...`. The rewrite keeps the path after `/backend`. The demo arrives as `POST /api/pool/rooms/{id}/demo`.

**23. Major. Localhost bind and Compose publish were different networks.** Fixed. `dev.sh` binds `127.0.0.1`. Containers listen on `0.0.0.0`. The host publishes `127.0.0.1:3000` and `127.0.0.1:8000` only. Inside Compose, `API_PROXY_URL` is `http://api:8000`.

**24. Major. Price, stock, slot time, and deal title were not named.** Fixed from the builder dump. `inStock` is a number and must be greater than 0. `displayTime` selects 8:30 PM. Deal `title` and `isFree` come from the slot. Items with `variations` or `variantsV2` are skipped.

**25. Major. The no-craving query said `nonveg` while the diet is `non-veg`.** Fixed. The stored diet is `non-veg`. The fallback query is `biryani` for that diet, `roll` for egg, and `thali` for veg.

**26. Major. Day 1 could pass pytest while CUJ 3 had no test.** Fixed. Milestone 1 includes the empty-key test, the non-JSON test, and the Diya-only test.

**27. Nit. "The floor of the mean is 0.4" could mean a rounding step.** Fixed. The mean is `max(calculated, 0.4)`.

**28. Nit. Every streak target clamps to 7.** Fixed. The target uses the late-night mean, not the all-slot weekly total. The reason is in Open Questions so Vraj can reverse it. Rejected keeping the all-slot formula: the three reward sentences could not appear.

**29. Nit. "One message every 700 ms" did not say whether Poolie's line counted.** Fixed. One roommate line and its `poolieText` appear together every 700 ms. The cards stay hidden until the fourth pair is shown.

## Demo journey

**1. Blocker. Case and the coupon word.** Fixed. Same change as comprehension findings 1 and 2. The `POOL50` fixture text includes a flat ₹50, a ₹499 minimum, and cash on delivery.

**2. Blocker. Valid JSON could change the CUJ 1 money while CUJ 3 only covered non-JSON.** Fixed for the failure path: non-JSON keeps the keyword result whole and does not rephrase. Rejected the request to ignore a successful parse. The brief asks the model to parse preferences when a key is present. The "always the same money" goal is now limited to an empty key. The video path leaves the key empty.

**3. Blocker. Play could spend far more than 8 seconds, and a rephrase could replace the template.** Fixed. Same timeout rules as comprehension finding 14. CUJ 3 shows the template.

**4. Major. Overlap and the final tie-break could pick a different biryani.** Fixed. Aarav's craving is the word `biryani`. Chicken Dum Biryani and Veg Biryani tie on length. The non-veg preference selects Chicken Dum Biryani at ₹180. The stock field is the official `inStock` number. Rejected shrinking the fixture menu to four items: the extra dishes are what the tie-break has to get right.

**5. Major. Equal restaurant scores had no winner.** Fixed. Sort by score, then rating, then id.

**6. Major. An empty restaurant set had no next step.** Fixed. No cards. Poolie says no open restaurant fits.

**7. Major. A coupon with no amount could show two different notes.** Fixed. Ineligible, discount ₹0, note `No COD coupon fits`.

**8. Major. "About ₹350" and an unset `isFree`.** Fixed. The card says ₹350 a head. The 8:30 PM deal is `isFree` true, title `Free dinner`, not sold out. Missing Terrace or missing 8:30 PM drops only the Dineout card.

**9. Major. After a restart, Play had no specified result.** Fixed on the client. A 404 from demo creates a room and plays that id. Rejected making `POST .../demo` create a room: an unknown id stays 404 so a stale id is visible.

**10. Major. The order card could appear before the fourth line.** Fixed. Cards render only after the fourth pair is revealed.

**11. Major. The rephrase was optional and could invent an amount.** Fixed. It runs only after a successful parse, at temperature 0, and is discarded when it adds money, a dish, or a restaurant.

**12. Nit. "You's food cost" was used for a ₹144 due on a ₹140 dish.** Fixed. The settlement sentence lists the grand total, each reimbursement, and "your own due is ₹144". It says the app collects no payment.

**13. Nit. Poolie lines were not written down.** Fixed. Waiting, order, edit, no-restaurant, and no-table templates are exact, and none of them contain a rupee amount.

## Swiggy MCP, against the builder dump

The reviewer confirmed the tool names and that `place_food_order`, `book_table`, `update_food_cart`, and `apply_food_coupon` are marked mutating. The design's refusal to call them matches the dump. `limit` 5 on Dineout search is a real argument. `search_restaurants` has no `limit`, and the design does not send one.

**1. Blocker. `get_restaurant_menu` was called without a location.** Fixed. The call sends `restaurantId` plus hostel latitude and longitude.

**2. Major. Not every payload is `structuredContent.data`.** Fixed. `structuredContent` is the payload when it holds the business keys. A nested `.data` is unwrapped only for `get_restaurant_details`. If `structuredContent` is missing, the first content text block is parsed and its `data` is used. Food `success: false` does not invent a restaurant, and `error.message` is not shown to the browser.

**3. Major. Coupons have no numeric discount; `applicable` means the real Swiggy cart; the tool is already COD-only; terms are an object.** Fixed. The joined text includes `bullet_texts`. Live mode does not require the letters "cod". Mock mode still requires them, because the fixtures are not the server filter. `applicable: false` rejects the coupon. `applicable: true` still has to pass the parsed minimum against the shadow item total. The code shown to the user is the coupon `id`.

**4. Major. `defaultAddressId` can be a suggestion, or missing.** Fixed. `needsUserClarification` or a missing id skips the coupon call. The live card says the coupons are for the saved address, while search used the hostel pin.

**5. Major. Menus are paginated, `inStock` is a number, and variation prices are not the listed price.** Fixed. Follow `hasMore` for at most 3 extra pages. Read `items` and `subcategories[].items`. `inStock` must be greater than 0. Skip rows that have `variations` or `variantsV2`, or no price. Rejected an unbounded crawl: the cap is there so a live menu cannot loop.

**6. Major. Slot selection ignored inventory, `soldOut`, and where `costForTwo` lives.** Fixed. Select `displayTime` `8:30 PM` and `slotGroupName` Dinner only when inventory is positive and the deal is not sold out. Per head comes from the Dineout search row or from `data.restaurant.costForTwo`.

**7. Unverified. The dump types `costForTwo` as a string and shows no sample.** Fixed. "First integer" is stated as an assumption. No integer means skip the price drop, or omit per-head, rather than inventing a number.

**8. Nit. Bearer header and the two URLs.** No change required. The reviewer found the URLs, `MultiServerMCPClient`, and `Authorization: Bearer` in the dump. The design now also says the token is the OAuth access token from the phone flow, and that this app does not refresh it. A 401 returns a fixed sentence.

**9. Nit. The argument name is `restaurantId`, not `id`.** Fixed.

## Read-only safety

**1. Major. Unused tools left on the allowlist.** Fixed. Eight tools. `get_food_cart` and `render_restaurants_dineout` raise.

**2. Major. Two adapters and named methods could skip the guard.** Fixed. One public function, `SwiggyAdapter.call`. Mock and live are branches after `assert_readonly`. No other file imports the MCP client. The verifier fails the milestone if one does.

**3. Major. "Confirm" could still be a checkout link.** Fixed. The control has no `href` and no fetch. The revealed sentence says no order was placed and the cart was not changed. Other `/api/pool` paths return 404.

**4. Major. Tests named only three forbidden tools.** Fixed. The test list includes `apply_food_coupon`, `get_food_cart`, and `not_a_tool`, on mock and live, and asserts the client is not constructed.

**5. Major. Upstream errors and Compose could leak the token.** Fixed. Browser-facing failures are fixed sentences. Health does not return secrets. `.gitignore` includes `.env`. Secrets go only to the API process.

**6. Major. A blank live token could still open a session, and Compose published every interface.** Fixed. Blank token raises before the client import. Host ports are bound to `127.0.0.1`. Rejected binding the process to `127.0.0.1` inside the container: the published port would not reach it. The container listens on `0.0.0.0`.

**7. Nit. The model request could grow a `tools` array.** Fixed. The body has exactly `model`, `temperature`, and `messages`. A `tool_calls` response is discarded. The model client cannot import the MCP session.

## Forecasting

**1. Nit. "Before the day" was false for same-day `lag_slot`.** Fixed. Features are known before the slot. Lags are the same hostel. Training rows use no order from 17 November 2026 onward.

**2. Nit. MAE could be read as the recursive week.** Fixed. Goals, CUJ 4, and the model section say the table is one-step, lags are actuals, and the 15–21 December path is excluded from MAE. The heatmap is labelled one-step.

**3. Major. LightGBM sees event flags the baselines do not, so a lower MAE is expected.** Fixed by the footnote. The acceptance test no longer treats "MAE must be lower" as proof of model class. Rejected a second lag-only LightGBM: Alternative C records that cut. The four-day window does not add a model.

**4. Major. MAE and peak-slot recall were not one figure.** Fixed. MAE is the mean absolute error of the unrounded clipped prediction on the 1260 rows. WAPE is the pooled ratio. Peak-slot recall is the overlap of two 126-row sets, with the stated tie-break.

**5. Nit. Scenario sentences read like measurements.** Fixed. CUJ 4 and the panel say the batching numbers are a scenario. The join-rate constants are labelled assumed. Event bars are labelled as a restatement of the generator.

**6. Major. Seed 42 did not identify the series.** Fixed. `default_rng(42)`, hostel then date then slot. A test locks the first cell: hostel A, 15 December 2025, breakfast.

**7. Nit. The heatmap weekday contradicted the schedule.** Fixed. One civil calendar. 11 December 2026 is Friday. Factor 1.12.

## Implementation readiness

The pins below are the ones that were accepted. Several proposed pins contradicted the builder dump or the brief and were rejected.

**1. Blocker. Milestone 1 and Milestone 2 both exited on a full pytest run.** Fixed. Milestone 1 runs the four pool test files. Milestone 2 runs the full suite, which by then contains only the five named test modules.

**2. Blocker. A missing file, an unlisted contradicting file, and the manifests were unspecified.** Fixed. Create a listed file if it is missing. Rewrite an imported unlisted file that contradicts the document. `requirements.txt`, `package.json`, `next.config.ts`, and the other listed web files are on the list.

**3. Blocker. `apps/web/**` and unpinned stacks.** Fixed by listing every hand-written web path. Routes are `/`, `/pool`, and `/radar`. Rejected `/chat`: the screen is the pool. Rejected exact lockfile versions that are not in the tree: the document pins the floors and majors already chosen (Python 3.12, Next 15, React 18.3, Recharts 2.15) and forbids a major bump. Rejected vendored `.woff2` files. Fonts load through `next/font/google`. A fonts host failure does not fail the screenshot gate. An app `console.error` and horizontal overflow do.

**4. Blocker. Room JSON, member ids, and statuses were open.** Fixed. Ids are `diya`, `aarav`, `kabir`, `you`. The room, order, and dineout JSON in the document is the contract. Dish names match the fixtures: Paneer Roll, Chicken Dum Biryani, Egg Roll, Veg Manchurian. Rejected the proposed settlement sentence that called ₹144 "your food": the due includes ₹4 of shared charges. Rejected a demo route that creates a room.

**5. Blocker. Radar response fields were open.** Fixed. Health, radar, heatmap, series, and batching bodies are written out, including the footnote field added after the second zoom-out. Rejected keeping `get_food_cart` in the health allowlist.

**6. Blocker. Tool arguments and a uniform `structuredContent.data` wrapper.** Partially fixed. Argument names and the hostel coordinates are pinned. Fixture ids are the ones already in the paused fixtures (`rest_spice`, `rest_closed` Midnight Dhaba, `rest_far` Silver Platter, `dout_terrace`). Rejected a boolean `inStock` and a made-up envelope with `structuredContent.message`. Those contradict the builder dump. The adapter normalizes to the fields the graph reads, and the design names the official source fields.

**7. Blocker. Craving list, model fields, and overlap.** Fixed. The craving list is closed. The four keyword rows are pinned. Overlap and diet rules are pinned.

**8. Blocker. Preliminary score and the wait path.** Fixed. The formula, the tie-break, and the templates are pinned. A missing `costForTwo` integer drops the restaurant only when a budget was posted.

**9. Blocker. Shared-rupee division.** Fixed. Toward zero, then remainder walk, with the three examples.

**10. Blocker. Coupon join order and percent rounding.** Fixed. Join order, case folding, word-boundary "cod" in mock mode, half-up percent savings, and the 550 / 900 / `MEGA120` cases are pinned. Live mode does not require the letters "cod".

**11. Blocker. Forecast encoding.** Fixed, with one rejection. The draw is `default_rng(42)`, hostel then date then slot. Rejected the other proposed loop (hostel, then slot, then day): two orders cannot both be the series, and the forecasting review owns that pin. `bagging_freq=1` was added so subsample is real.

**12. Blocker. Batching when the discount is locked, and orders are 0.** Fixed. Trip maths still run when the fee is locked. Orders 0 does not divide. The 24-order examples are pinned: ₹0 saves 3 trips and does not unlock; ₹40 saves 15 and avoids ₹33.33.

**13. Blocker. The model HTTP body.** Fixed. The body is pinned. Empty key opens no socket. Rephrase is not optional once the parse has succeeded. Rejected running the rephrase when the parse failed.

**14. Blocker. `SWIGGY_MODE` and Docker bind.** Fixed. Empty or `mock`, or `live`, and 400 otherwise. Dev binds loopback. Compose publishes loopback on the host and uses `http://api:8000` inside the network.

**15. Major. Test names were too vague to look up.** Fixed. The test names and the assertions are listed under each milestone, including CUJ 3, the remainder examples, and the streak bands on means 10, 8, and 4.

**16. Major. Screenshot file names and the font-error gate.** Fixed. Four PNG paths and both viewports are named. Rejected treating a Google Fonts network error as a product failure, and rejected adding font binaries.

**17. Major. `.env.example` was inconsistent about empty values.** Fixed. Six names, all empty, with the defaults stated once.

**18. Major. The verification log was required and unlisted.** Fixed. The verifier creates `docs/VERIFICATION_LOG.md`. The executor does not edit it. Each entry has `milestone`, `command`, `exitCode`, and `result`.

**19. Nit. Screen sentences should be copied once.** Fixed. The scenario line, the streak line, the confirm sentence, and `No COD coupon fits` are exact strings in the document.

## Intermediate zoom-out, after the revision

The reviewer saw only the revised document. The schedule weekdays matched Tuesday 15 December 2026. No false compromise was reported. Eight contradictions remained and are now fixed:

**1. Major. "Equal whole rupees" contradicted the remainder examples, and a coupon larger than ₹66 drops dues below the dish prices.** Fixed. The goal says the coupon is subtracted from the ₹66 pool, may exceed it, and the shares differ by at most one.

**2. Major. "Always the same money" contradicted a successful model parse.** Fixed. That guarantee is only for an empty key.

**3. Major. One failed search could not both continue and abort the room.** Fixed. See comprehension finding 13.

**4. Major. One demo call of four timeouts is not one 8-second wait.** Fixed. The cap is per message.

**5. Major. Streak inputs were both rounded and unrounded.** Fixed. The half-up list no longer includes streak inputs. The mean stays unrounded.

**6. Nit. The footnote was required on the API response and missing from the schema.** Fixed. `GET /api/radar` includes `footnote`.

**7. Nit. "Ratios" versus "mean divided by mean, minus 1".** Fixed. CUJ 4 calls the bars relative lifts and states the formula.

**8. Nit. "Any other path returns 404" would 404 the radar routes.** Fixed. The 404 rule applies to other `/api/pool` paths. Health and radar routes are listed separately.

## Still needs Vraj

These are copied into the design's Open Questions. They are not implemented.

*   Approve this document before any further build.
*   Registration is his to confirm. It is not a build gate.
*   The video path is mock only unless he later asks for a live segment.
*   Streaks use the late-night mean so the reward bands can differ. He can reverse that at approval.
