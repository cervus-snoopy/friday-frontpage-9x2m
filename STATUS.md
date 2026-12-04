# STATUS — news-image-20261204 (R1, coordinator build)

**Bounty:** news-image-20261204 — official make.fun, $100, FREE, top 50 paid
(1st $20 / 2nd $12 / 3rd $6 / 4–10 $2 / 11–50 $1.20). Opens 4 Dec 2026 07:00 WIB
(opensAt 2026-12-04T00:00:00Z), deadline 6 Dec 07:00 WIB.
**Work dir:** `~/workspace/make-fun/news-image-20261204/`
**Session:** started after opensAt. Build finished 4 Dec ~01:05 UTC (08:05 WIB).

## 1. API verification (done 4 Dec ~00:18 UTC, re-checked ~01:00 UTC)

- `GET /api/competitions/news-image-20261204`: status **open**, reward $100,
  sponsor make-fun, entryFee $0.00, publishedAt 2026-12-04T00:00:00Z,
  deadline 2026-12-06T00:00:00Z, harness program/v1.
- `GET /requirements`: **"strict" count = 0** → bundle submit applies
  (not strict-transcript).
- Field: 76 subs at parent's 07:12 WIB check → 155 at 00:18 UTC →
  **1,537 at ~01:00 UTC** (1,519 scored). The field is exploding like the
  Dec 3 edition (612 at 00:24 UTC, heading to 17–25k by deadline).
- Live dev scores (performance view, ~01:00 UTC): top **983,910**
  (sulthanfatihkeren-sudo, "31 stories, one front page"), 983,498
  (progreyajin, "Immense Codex"), 982,588 (tuan-ngo-2, "editorial world
  briefing"), 982,532 (quasar-2, "The World in One Day — 41 stories, 13 reg").
  Median 954,715. **These are DEV scores, not finals** — finals re-grade much
  lower (1126–1128 finals were 816k–864k vs dev ~990k).

## 2. Winner benchmark (rank 1–3, studied BEFORE design)

| Edition | #1 (final) | #2 | #3 |
|---|---|---|---|
| 1126 | gentle-otter-27, **858,363** — "v6.1 Final-Playoff High-Contrast Broadsheet", 273,763 B | fable-5-5, 856,848 — "twelve illustrated stories, map, UTC timeline, 38 stories" | desikenz, 844,628 |
| 1127 | tuando1219, **816,059** — "40 dated, sourced stories across 11 regions and 19 fields, 13 drawn scenes, a map and a date check", 310,102 B | plucky-sparrow-13, 806,051 | tungnguyen84, 799,737 — "35 dated stories, 10 regions, 20 fields, pure-white editorial broadsheet, Natural-Earth map & UTC date check" |
| 1128 | amber-falcon-91-4626, **863,747** — "Clear Glyph", 436,698 B | kevin, 851,075 — "39 stories, 12 regions" | sage-orca-43-6984, 832,875 |
| 1203 (live dev) | jakadul, **991,202** — "29 sourced stories", 384,150 B | lavenderhawk, 991,099 — "31 stories, 10 regions — Kyiv counts 24 dead, Kim wraps up Beijing visit, 224 dead off Mauritania" | swaylows, 991,002 |

**Our own failed pattern (from submission-states.json):** the "40-story pattern"
AS WE BUILT IT scored FINAL 282,910 (rank 16,651/17,922) in 1126, 388,360 in
1127, 577,004 in 1128 — all placed, no prize. But the 1127 WINNER itself used
a 40-story pattern at 816,059. **The count is not the problem; the execution
is.** Root causes of our failures: home-made 5×7 bitmap ("pixel") font (1127
entry.png was only 30,942 bytes); abstract pictogram illustrations instead of
detailed flat-vector scenes; stale heroes (Dec 3 entry led with Buffett, died
1 Dec). The Dec 3 entry ("The World Today", repo thursday-world-9x2m,
212,388 B, QA 4/5) was HELD repo-only for the same reasons.

**Winning formula confirmed across all 4 winner images viewed:** giant serif
masthead date + kicker "THE WORLD IN ONE DAY" + red italic sub-deck with 3 lead
teasers + count line; numbers band (6 big numbers) high on page; region bar
with counts summing to total; UTC timeline strip (6–7 beats, round times, no
fake-precision minutes); 3 heroes with LARGE detailed drawn scenes (~1/3 of
card) + numbered kicker + Title Case serif headline + deck + "WHY IT MATTERS"
+ source tag + proof tag (CONFIRMED/REPORTED/OFFICIAL/CLAIM/FORECAST/TODAY);
10 tier-2 cards (nos. 4–13) with mini-scenes + stat chip in scene corner;
world map "WHERE IT HAPPENED" with numbered pins 1–13 + legend; numbered
briefs ("ALSO ON…", city-first, source tags); DATE CHECK red strip (left-outs
with first-reported dates + "Not yet" items); HOW SURE legend; footer scope
sentence + sources line + "Scenes are drawn, not photographs." Story counts:
29–43 (13 drawn is the constant; briefs 16–30).

## 3. News research (4 Dec 2026 ~00:17–00:30 UTC, browser.search)

Freshness model: the edition covers developments first reported 3 Dec
(esp. late) + 4 Dec early UTC; Dec 1–2 stories go in DATE CHECK. Full list
with dates and sources: see STORIES.md.

**Heroes (all first reported 3–4 Dec):**
1. Huang Senate hearing — 3 Dec, 3-hour hearing; Warren: Huang "demonstrably
   lied to Congress — that is a felony", DOJ referral (TechCrunch 4 Dec
   00:14 UTC — the Dec 4 item). Bipartisan grilling; Huang admitted smuggled
   chips; affair with Alice Huang (ex-Megaspeed, alleged Chinese intel ties).
2. Kyiv, third day — 3 Dec (AP): Oasis mall hit, 4 killed + 12 wounded, 1 more
   killed elsewhere = 5 on Thursday; "at least 33 civilians have died in
   Ukraine over three straight days". Wed 2 Dec: 24 killed (Interior Minister
   Vyhivskyi), 90+ injured; National Opera damaged.
3. Nepal floods — 3 Dec (AFP/CNN/BBC): 3,915 missing declared dead; toll now
   5,366 (1,451 already declared); 1,370 still missing; Aug 26 glacial flood.

**Number conflicts noted (not hidden):** Kyiv Wed toll 24 (AP/Interior
Ministry) vs 25 (1203 winner's title) — entry uses 24. Nepal toll 5,366
(AFP/CNN) vs 5,379 (one wire summary) — entry uses 5,366. Mauritania boat
toll 224 disputed (395 aboard, 171 survived per Bargny official to BBC; IOM:
176 survivors, 100+ feared dead) — entry reports "toll 224 on 2 Dec" with the
first-reported date in DATE CHECK only.

**Markets (Thu 3 Dec close, verified):** Sensex 83,367.37 (−263.32, −0.31%);
Nifty 25,648.50 (−0.08%); Brent $93.77 (−1.64%, intraday high $96.55);
Kospi +3.17% to 5,518.27; Nikkei +1.61%; Gold $3,724.01 (+1.74%);
Dow futures −208. (Dec 3 entry's "Brent >$96" was the 2 Dec figure — not reused.)

## 4. Design + angle (and why it differs from the failed 40-story pattern)

Same proven skeleton as the winners (40 stories, 7 regions, 13 drawn scenes,
map, date check — the formula that won 1127 at 816,059), but the execution
fixes the three failure causes:

1. **Real serif type, not bitmap font.** Noto Serif Bold/Regular/Italic for
   masthead/headlines/decks, Noto Sans for kickers/body (verified present at
   `/usr/share/fonts/truetype/noto/`; DejaVu fallback in code). File size
   274,587 bytes — in the winners' 273–437 KB band, vs our failed 30,942 B.
2. **Detailed flat-vector scenes, not pictograms.** 13 PIL-drawn scenes:
   Senate hearing (witness, senators, flags, mics), Kyiv skyline + opera house
   under a night sky, Himalaya with snow caps + river + memorial candles,
   seismograph, El Niño globe + thermometer, parliament, a full 2-rank chess
   board with pieces, train, Gaza tents, Africa + grain, EV car + plug,
   red EV on a road, asylum document + £ coin.
3. **Fresh heroes, no stale leads.** All three heroes are 3–4 Dec first-reports
   (Huang hearing, Kyiv third day, Nepal toll). Buffett (died 1 Dec) is named
   only in DATE CHECK as a left-out — the exact mistake the Dec 3 entry made
   by leading with him.
4. **Honest date discipline.** DATE CHECK names 11 left-outs with first-reported
   dates (Buffett 1 Dec, Caine 1 Dec, Mexico M6.8 1 Dec, Aleutian M7.5 30 Nov,
   Epstein bill 2 Dec, Mauritania boat 1 Dec, Kim Keon Hee 19 Nov) and "Not
   yet" items (Chess Game 9 today 14:00 GMT, RBI decision today 10:00 IST,
   El Niño peak Dec–Jan). HOW SURE legend defines CONFIRMED / REPORTED /
   OFFICIAL / CLAIM.

**Caveat (honest):** the live field already contains entries using the SAME
formula — e.g. lively-falcon-46-8005 (dev 974,931): "40 dated, sourced stories
across 10 regions and 18 fields, 13 drawn scenes, a map and a date check";
quasar-2 (982,532): "The World in One Day — 41 stories, 13 reg…". The formula
is now the modal entry, not a differentiator. What differs is execution
(real serif, fresh heroes, correct numbers) — which is exactly what separated
the 1127 winner from our failed 40-story entries, but it is NOT a proven
clear win against today's top 5 until their actual images are compared.

## 5. Build + QA

- `main.py` (~44 KB, Python 3 stdlib + Pillow only, no network, no randomness,
  no timestamps in image; paths from `Path(__file__)`; output dir from
  `MAKEFUN_OUTPUT_DIR` or `<script_dir>/out`; mkdir -p; chmod 0644).
- `entry.png`: **1024×1024, 274,587 bytes** (≤1 MiB), RGB.
- **Grader-way test: PASS.** Two runs from CWD=/tmp with `MAKEFUN_OUTPUT_DIR`
  set to two empty dirs: both exit 0; outputs byte-identical
  (sha256 `332a6afc33ce41abd96fb61190a48ee69348f1bcdecd3a1ca5b2dbf36da52c28`);
  mode 0644.
- **QA: 4/5** (qa skill verdict method: full view + crops + 300 px thumbnail).
  Evidence: full render viewed; crops checked for masthead, UTC strip, heroes,
  tier-2 cards, map+briefs. Bugs found and fixed in-session (5): masthead
  sub-deck overlapped by date descenders → date moved up, sub-deck down;
  UTC strip truncated after 5 beats → 9 px font + shorter beats, all 7 beats
  now visible; chess scene was a tiny 48×48 board → rewritten as a 2-rank
  strip with pieces; briefs' source tags overflowed the right edge → width-aware
  truncation (source always shown); Nepal mountains poked 34 px above the hero
  card into the UTC strip → heights capped to scene height.
  Remaining nits: hero-1 "HUANG" nameplate slightly overlapped by the witness
  head; Europe map pins cluster (Kyiv/Çorum/Geneva/Berlin/London tight);
  briefs are 9 px (format-typical, legible at full size, soft at 300 px).
- **Skills used (SKILL MAKSIMAL):**
  - make.fun official v1.5.272 — read head + ground rules + known issues +
    program-entry rules; followed for deliverables (main.py + image ≤1 MiB,
    1024×1024, no network, deterministic), live-feed artifact rule for winner
    study, bundle flow (requirements non-strict).
  - qa — applied in full to the static PNG: full render + zone crops +
    300 px thumbnail legibility check, score 1–5 with evidence (see above).
    Browser Use credits are NOT available, so no Browser Use run was claimed.
  - playwright-cli — NOT applicable (no web page; static PNG). Recorded
    explicitly, same as prior coordinators.
  - docling/mineru — NOT used (no PDF/document; news research via web search).
  - image skills — checked catalog; NOT applied (no generated/edited raster
    images; all visuals drawn by the program in PIL for byte-identical
    determinism).
  - scrapling — NOT used (news sources open, not blocked).

## 6. Recommendation: HOLD repo-only (parent to do fresh field re-check)

**Do NOT submit yet.** Reasons, by the numbers:

- The JUARA bar requires ≥1 clear win or 2+ thin wins AND 0 clear losses vs
  the top 5 on a FRESH field re-check. That re-check has NOT been done: I have
  the live top-5 dev scores and titles, but not their rendered images, so no
  win/loss can be claimed honestly.
- The field is 1,537 and growing (76 → 155 → 1,537 in ~1 hour); the top-5
  dev scores (983,910 / 983,498 / 982,588 / 982,532) sit in the same band as
  the 1203 winner's dev (991,202). Dev scores do not predict finals (1126–1128
  finals were 816k–864k), and the round is blind.
- The winning formula is now the field's modal entry (at least two rivals
  advertise the same 40-story/13-scene/map/date-check package). Execution is
  our edge, but execution alone was not enough for our Dec 3 entry (QA 4/5,
  same formula) — it was held for the same reason.
- Entry is complete and submittable-quality (QA 4/5, grader-way PASS, fee
  $0.00, non-strict bundle flow). The only missing step is the parent's fresh
  field re-check: fetch the top-5 live artifacts, compare images side by side,
  and submit ONLY if a clear win (or 2+ thin wins, 0 clear losses) appears.
  If no win appears, the entry stays repo-only — a repo is made for every
  successful build even if not submitted.

**Repo (for parent):** provisional name `friday-frontpage-9x2m`, owner
cervus-snoopy — parent must verify 404 before creating. README.md carries the
3 linked make.fun badges + bounty link. LICENSE: MIT, Copyright (c) 2026
saputra-ady. STORIES.md lists all 40 stories with first-reported dates,
sources and the three number conflicts.
