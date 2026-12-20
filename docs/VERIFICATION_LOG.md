# Verification log

## 2026-12-16

- milestone: 1
- command: `cd services/api && .venv/bin/pytest tests/test_allowlist.py tests/test_split.py tests/test_coupons.py tests/test_agent.py -q` and `.venv/bin/python -m compileall app`
- exitCode: 0
- result: pass
- what was checked:
  - `test_forbidden_tools_raise_before_network`: `place_food_order`, `book_table`, and `update_food_cart` raise `ReadOnlyViolation` on mock and live before `MultiServerMCPClient` is constructed (`created["n"] == 0`)
  - `test_cuj1_demo_money` and `test_llm_empty_key_makes_no_request`: no-key demo is Spice Route Kitchen, `POOL50`, grand total 566, dues 124, 184, 114, 144
  - `test_cuj1_demo_money`: Dineout `dout_terrace` (The Terrace Cafe), `selectedTime` `8:30 PM`, `booked` false
  - `test_diya_only_does_not_order`: Diya alone leaves `order` null
  - `compileall app` succeeded
- fixes: none on this pass

## 2026-12-16

- milestone: 2
- command: `cd /agent/repos/tmp-af55d6af6f5e2169/services/api && .venv/bin/pytest` and `.venv/bin/python -m compileall app`
- exitCode: 0
- result: pass
- what was checked: the five forecast tests, the footnote, historical per-hostel streak targets, the batching 400, compileall, and that the allowlist test still blocks place_food_order, book_table, and update_food_cart
- fixes: none on this pass

## 2026-12-16

- milestone: 3
- command: `cd services/api && .venv/bin/pytest`; `cd services/api && .venv/bin/python -m compileall app`; `cd apps/web && npm run build`; browser walk of http://127.0.0.1:3000/pool at 1440×900 (Play hostel chat, confirm button) and http://127.0.0.1:3000/radar (slider set to 40), with overflow also checked at 375
- exitCode: 0
- result: pass
- what was checked: build, the no-key play journey (₹566, Terrace Cafe 8:30 PM unbooked, confirm sentence with no Swiggy call), radar footnote and slider, overflow, screenshots, README, and the allowlist test
- fixes: none on this pass
