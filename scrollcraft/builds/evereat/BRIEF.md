> **v3 notu (güncel):** Kullanıcı isteğiyle kaydırma, önceki sitelerdeki tam ekran slayt düzenine (fp.js) çevrildi; scroll-craft motoru çıkarıldı. Açılış, müşterinin orman görseli üzerinde asılı platformlara oturtulmuş ürünlerle kuruldu. Aşağıdaki brief v1 (galeri) dönemine aittir.

# Evereat · BRIEF

> Self-authored under explicit creative delegation. The user chose Evereat, separate
> scenes, the company's own images plus minimal generation, and "Sen karar ver" for
> direction. They approved one generated photo (~1 credit) and no video. The photo
> was generated but could not be retrieved (Higgsfield's listing tools returned
> schema errors), so the page uses only Evereat's own images. Nothing was regenerated.

## 1. What this is, and who it is for
Evereat (Ankara) sells freeze-dried fruit in two lines: **Daily** (white doypack
pouches, 15 to 30 g, 95 to 170 TL) and **Premium** (printed tins, 20 to 40 g, 215 to
380 TL). Their buyers are parents packing a school bag, office snackers, and people
who read labels. Their own story starts with a mother reading labels.

## 2. What the visitor must believe by the end
"There is nothing in this but fruit, and I know exactly which one I want."

## 3. The one next action
**Kutuyu evereat.com'da tamamla.** One label, used in the chrome and at the close.

## 4. What exists
Logo (red badge), 18 product packshots with fruit around them (cut out to alpha),
8 fruit cutouts from their theme, 18 lifestyle photos, one nutrition table image
(strawberry, per 100 g), SSS, about text, contact details. Prices and stock come from
their ikas store data (18 products, no discounts).

## 5. Art direction
A gallery wall, not a shop. Cool pale wall (#eceeec), Evereat red as the single
accent, a deep crimson room for the peak. Labels typeset like museum cards in a mono
face. Photographic, never illustrated. No cream and brass.

## 6. Journey
1. **Recognition**: the first object, already labelled. You are in a collection.
2. **Range, small**: the Daily pouches walk past. Everyday, cheap, white.
3. **Turn (peak)**: one strawberry, enlarged until you see the dried flesh. What
   freeze drying actually does, in three plain sentences.
4. **Range, kept**: the Premium tins walk past. Slower, darker, more expensive.
5. **Substance**: the strawberry's real nutrition table, per 100 g.
6. **Commitment**: the box you filled while walking, typeset as the last label.

## 7. Feeling curve
| Act | Feeling | Cause |
|---|---|---|
| Hero | curiosity | a single object on a wall, labelled, with fruit drifting past at different depths |
| Daily rail | ease | light pouches gliding sideways, prices low, nothing asks for anything |
| Peak | wonder | the strawberry grows until its dried flesh fills the room, the wall turns crimson |
| Premium rail | appetite | darker tins, heavier walk, the box in the corner starting to fill |
| Nutrition | trust | real numbers counting up from their own label |
| Close | ownership | the box you built, listed with a real total |

No two adjacent rows share a feeling. The peak has the largest span.

## 8. The tell-someone sentence
"It's the site where you walk past every fruit like in a gallery and drop the ones
you want into a tin in the corner."

## Grammar: Gallery / catalog (§2.6)
The visitor's real question is "which one", across 18 products in two lines. That
is the definition of a range.

Why the other seven lost:
- **Filmic one-shot**: one continuous camera needs a scrub film; video was declined.
- **Chaptered editorial**: Evereat has little long-form story to chapter; their
  site text is short and their product descriptions are empty.
- **Live surface**: a working tool (a calculator, a configurator) would invent
  functionality the store does not have.
- **Continuous world**: requires a flown 3D or filmed world; no video budget.
- **Typographic poster**: the products are the most persuasive thing they own;
  hiding them behind type wastes them.
- **Split stage**: a fixed half for one subject suits a single hero product, not 18.
- **Rhythmic cutlist**: fast cuts need many strong frames of motion; the packshots
  are static.

## Signature move: the fruit box
Every label carries "+ kutuya". A small tin sits fixed in the corner of the chrome.
Adding an object throws that fruit's cutout from the label into the tin, where it
lands in a heap that stays (each piece has its own rotation and offset). The tin's
lid shows the running count and the real TL total, and a thin band fills toward
Evereat's real free-shipping threshold (500 TL). The close plate lists the box line
by line. Echoes their own "Kendi Paketini Oluştur" product. Stored locally, so the
heap survives a reload. Coded in the page, engine untouched.

## Fingerprint gate
Registry is empty. First build, nothing to clear.

## Score
| Beat | Device | Span | Why |
|---|---|---|---|
| Recognition | `pin` + parallax planes | 1.3 | object one held still while the near and far fruit planes move at different rates |
| Range, small | `pan` | 2.2 | lateral travel reads as options |
| Turn (peak) | `pin` + `--sc-p` scale + `reveal` iris | 3.2 | the only big change on the page, largest span |
| Range, kept | `pan` + `tilt` | 2.4 | second walk, slower; tins tilt like objects you would pick up |
| Substance | `flow` + `count` | flow | real numbers, nothing pinned |
| Commitment | `flow` + `in` stagger | flow | the box plate resolves and holds |

Device families: pin, pan, reveal, count, flow, tilt. No family twice in a row
(pin, pan, pin, pan, flow, flow-close: the two flows are a count act then a plate;
the close is the label, not another device act). No scrub at all. Six acts,
total about 11 viewport heights, outside the 13.6 to 13.8 band.

## Layer contract (hero)
| Plane | Asset | Movement |
|---|---|---|
| Far | big blurred strawberry cutout, low contrast | parallax -0.3 |
| Focal | Premium Bütün Çilek tin (packshot with fruit) | holds, slight tilt on pointer |
| Near | sharp strawberry cutout at the edge of frame | parallax 1.2 |
| Type | the label card | stable |

Mobile: the tin centred and larger, the label below it, the near fruit cropped at the
bottom right.

## Label schema (every object, no exceptions)
`Name` / `Line · format` / `net weight` / `Dondurularak kurutulmuş` / `price TL` / `+ kutuya`

## Facts used (all from evereat.com)
Prices, weights, line names, mix contents, 500 TL free shipping, the strawberry
nutrition per 100 g, vegan and gluten-free, no added sugar, sweetener, preservative
or colouring, ships within 2 business days, contact details. General freeze-drying
science (freezing, ice turning to vapour under low pressure) is stated without
brand-specific figures.

## Build notes (after verification)
- Drift was dropped: the page ground turning crimson hid the iris that opens the
  crimson room, so the room carries the colour change itself.
- Under reduced motion the rails become horizontal scrollers and their vertical
  runway is shrunk in page JS before mount, so they are not dead scroll.
- On phones the box moves into the top bar so it never covers a label's button
  or the peak copy.

## Feel check (cold scroll, one word per act)
Hero: calm. Daily: easy. Peak: big. Premium: richer. Nutrition: plain. Close: mine.
Against the curve: curiosity / ease / wonder / appetite / trust / ownership. Matches
apart from the hero reading calmer than "curious"; accepted, a gallery opens quietly.
