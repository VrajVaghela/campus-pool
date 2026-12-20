# Design tokens

Campus Pool is a hostel group-order prototype for Swiggy's Food for Thought 2.0. The interface should feel like a friendly food app: warm orange, white and stone surfaces, rounded cards, and prices you can scan in a second.

This is not Swiggy's product UI. Do not redraw the Swiggy or Dineout logos. Attribute results with the words **Powered by Swiggy** and **Powered by Dineout** beside the block they belong to.

## Colour

Five roles. Orange is the only accent.

| Token | Hex | Use |
| --- | --- | --- |
| `--orange` | `#FF5200` | Wordmark, active chips, focus ring, heatmap peak, agent accent |
| `--orange-deep` | `#C2410C` | Primary buttons. White label text sits on this, not on `#FF5200` |
| `--orange-soft` | `#FFF1E8` | Your chat bubble, selected slot, soft highlights |
| `--ink` | `#1C1917` | Body text, prices, outlines |
| `--ink-soft` | `#44403C` | Secondary text. Dark enough to read on white |
| `--paper` | `#FFFFFF` | Cards, bubbles, inputs |
| `--mist` | `#F6F3EF` | Page background |
| `--line` | `#E7E0D8` | Hairline borders, ledger rules |

Diet marks add a functional green and rust, always with a word, never as decoration:

| Mark | Hex | Label |
| --- | --- | --- |
| Veg | `#1F7A4D` | Veg |
| Egg | `#B45309` | Egg |
| Non-veg | `#9A3412` | Non-veg |

Heatmap cells step from `--mist` through `--orange-soft` to `--orange`. Exam, fest, and mess-closed are stamped as words on the cell, not as extra theme colours.

## Type

Two faces, both from Google Fonts (SIL Open Font License).

| Role | Family | Weights |
| --- | --- | --- |
| Display, wordmark, hostel names | Bricolage Grotesque | 600, 700, 800 |
| UI, chat, prices | Figtree | 400, 500, 600, 700 |

Prices and bill-split figures use `font-variant-numeric: tabular-nums`.

Do not use Inter, Roboto, Arial, or `system-ui`. The CSS fallback if a webfont is blocked is Palatino, then Georgia.

## Shape and elevation

- Cards and bubbles: 20px radius. Buttons and inputs: 14px.
- Border is 1px `--line`. Shadow is a short warm lift: `0 10px 30px rgba(28, 25, 23, 0.06)`.
- No purple gradients, no glassmorphism, no all-caps eyebrow labels.
- The proposal is one ledger. The Dineout alternative is a ticket under it. The radar is a heatmap plus charts, not a row of identical stat cards.

## Voice

Poolie is the agent: short, specific, and numeric only when the number came from code. The ledger is the source of truth for money. Chat text introduces the decision; it does not redo the arithmetic.

## Attribution and honesty

- Food results, the pooled cart, coupons, and the bill split carry **Powered by Swiggy**.
- Dineout results and slots carry **Powered by Dineout**.
- Mock mode shows a persistent **Simulated Swiggy data** badge. Radar shows **Simulated data**.
- The last action on an order is **Confirm in Swiggy app**. It does not place an order.
