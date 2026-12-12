# Last Cup: handover

Last updated December 8, 2026. Read this first when picking up the project in a new chat or project.

## Links

| What | Where |
|---|---|
| Code (source of truth) | https://github.com/bpopken/last-cup |
| Live app (GitHub Pages) | https://bpopken.github.io/last-cup/ |
| Live app (Claude artifact) | https://claude.ai/artifact/5ND5EUawzjvnvtfVq13Z3G (slug `235a9d31-ea64-4dec-a905-449684fbd653`) |
| Mockup canvas (Claude Design artifact) | https://claude.ai/artifact/HUqXw6pTkdhJoMYxMPTDB1 (slug `857535c7-5aa9-478e-9241-b6f1be07b924`) |
| Latest commit at handover | `8c1e6dd` Merge Craving into a Help tab |

The Claude artifact and GitHub Pages serve the same `index.html`. Keep them in step: every shipped change goes to both.

## What Last Cup is

A phone web app that helps people taper off coffee by mug fill level instead of milligram math. Each day it shows a fill line, you pour to it, and the line drops until the mug is empty (or, for people cutting back, until they reach a level they chose). It is evidence-based: every claim on screen cites a study, and the app is honest about weak or mixed evidence (for example, the withdrawal-reversal debate, and that urge surfing has only been tested in smokers).

There's a physical companion, a printed mug (Printify Clear Glass Mug, 10 oz) with fill lines. See "Open items".

## How we work (standing rules)

**Process**
1. Research the claim first, then propose in plain words.
2. **Mock it on the canvas before building.** New features and new screens get artboards on the Design artifact first. Small fixes to existing screens can go straight to the build. "Build it all" or "go ahead" means build without a mockup.
3. Build only after approval, then test, publish to the artifact, and commit and push to GitHub.
4. After in-depth work, ask whether the process should become a skill.
5. Never delete files or data without approval.

**Copy**
- No em dashes. Use periods, colons or commas.
- **No one- or two-word last lines** on any wrapped text, mockups included. Reword shorter or bind the last words with `&nbsp;`. The app has a guard (`noOrphans`) for paragraphs and citations: it glues the last three words when the last two are short (30 characters or less). Headings use `text-wrap:balance`, and short heading endings are bound with `&nbsp;`.
- Spell out acronyms on first use. Lead with the answer. Plain words, short lines.
- **Mug, not cup,** for servings ("2 mugs at 85%", "Mugs a day"). "Cups" only means the measuring-cup unit. Past days never say "today".
- Cite every factual claim (see `SRC`). Never invent studies or numbers. Keep health claims modest.

**Design**
- Area 17, Edward Tufte and Cole Nussbaumer Knaflic, not a default "house" look: Archivo (display) and Source Serif 4 (body), black ink on white, fine rules, direct labels, no decoration.
- **One accent, one meaning.** Orange `--accent` `#e8480c` marks today's target, hard-day help, the Help tab bolt and the urge-surf wave, and caffeine-sensitivity flags. It's never used for success states (those use ✓).
- **Today must never scroll.** It's a calm screen for tired people. Once logged, it becomes "All done for today."
- **The tab bar is never hidden.** Sheets, urge surfing, the reaction check, the fridge chart, Edit plan, the days before a plan starts and the intro replay all stop above it (`--navh`), and tapping a tab closes whatever is open (`closeOverlays`). Only first-run onboarding has no tab bar, because there is no plan yet.
- **Drawn text is never under 10 px on screen.** `fitSvgText` grows small SVG labels; the mug's 25/50/75/100 scale hides instead.
- **Every menu, sheet and tab opens at its top.** Only a redraw of the same screen (same title) keeps its scroll position.
- iPhone 17 is 402 × 874 pt. 44 px tap targets, including details summaries and the range sliders. Only on screens under 600 px tall do Today's round buttons draw at 36 px, with a `::before` that keeps the tap area at 44 px. Test at 402 × 874, 375 × 667 and 440 × 956.

**Git**
- Commit and push as the user: `git -c user.name="bpopken" -c user.email="ben@bpopken.com" commit ...`
- No Claude co-author line in commits.

## Architecture

- **One file:** `index.html` holds markup, CSS and JS inline. No build step, no server, no dependencies beyond Google Fonts.
- **Storage:** everything is in `localStorage` under the key `lastcup.v1`, on the device only. Nothing syncs.
- **Rendering:** a global `render()` draws the current tab (`tab` = `today`, `progress`, `help`, `learn`) into `#app`. Sheets go through `sheetOpen(html)`. Full-screen takeovers are `#surfx` (urge surfing) and `#rtx` (reaction check). The tab bar has five tabs: Today, Progress, Surf, Help, Learn. Surf is not a `tab` value: tapping it opens `#surfx` above the bar, and `syncTabs()` marks Surf as current while it's open.
- **Other files:**
  - `manifest.webmanifest` and the icons make it installable.
  - `README.md` is the public description. It's partly out of date: it predates the Help tab and the newer features.

**Plan engine** (search for these names):
- `segs(su)` builds the taper as segments from `state.setup` plus adjustments in `state.adj`.
- `rawFill(su,day)` gives the target fill as a percentage per mug at the starting mug count. It's floored by `goalRaw` for people cutting back.
- `planFor(su,day)` returns `{fill, mugs, mg}`. `phases(su)` returns totals, memoized in `_pc`; reset it with `_pc={k:null}` after changing `state.adj`.
- `applyAdj({start,hold,rate},day)` is how every plan change happens: weekly check-in, a headache hold, smaller steps and lock-ins.
- **Amounts:** `mgTxt(v)` and `amtBtn([a,b])` draw a tappable amount (`.amt`, dotted underline); `amtFmt(v)` is the plain text version for tooltips and sentences; `mgAmt` and `amtK` do the conversion. A delegated click handler cycles `state.amt`, updates every `.amt` in place, redraws, and shows a toast. The pour measure on Today (`unit`, ↻ button) stays separate. Break-glass drinks and cut-back goals stay in mg. Don't confuse `mgAmt` with the older `amtNum`, which formats pour amounts.
- **Catch-up:** `needCatchup` is true when 3 or more plan days in a row have no log, break glass or catch-up answer (`lastActive`). Today then shows `catchupHTML` ("How much do you drink now?") instead of Log. `catchupRestart` adds an `adj` entry with `cu:true` and `top` (so a restart can sit above the original fill), at a rate of at most 25% of the new level a week, and closes the missed weekly check-ins. A check-in with 0 logs shows "No logs" and offers the same screen (`catchupForce`).
- **Past days:** `openPastDays(o)` lists plan days before today, newest first (14, then "Show earlier days"; `{week:w}` for one week, with `back` to return to the check-in). `openPastDay(day,back)` is the small editor in the sheet: fill, mugs, Log or Update, and "How did you feel?" once logged (`openFeel(day,back)` returns to it). Saving keeps symptoms and never changes the plan or today. Entry points: the done screen's third link ("Add yesterday" when yesterday is empty, else "Past days"), the date on Today's log screen, "Missed a day? Fill it in" under the Progress chart, Menu › Your plan › Past days, "Fill in missed" in the weekly check-in, and the catch-up's "I kept to the plan, I just didn't log". The ‹ › arrows on Today still work too.
- **Mug drop:** when today and the 2 days before were all logged with fewer mugs than planned, `lockCheck` sets `drop`. It waits for day 3, not 2, so the 20 to 51 hour withdrawal peak after the drop has passed before the plan locks it in (clinical review, Dec 8, 2026). The done screen then shows "Down to one mug? Make that your plan" ahead of the headache nudge, and the lock-in sheet is worded for mugs. Menu › Your plan › What you drink now opens the catch-up screen any time (`catchupForce="menu"`): it restarts from tomorrow if today is logged and leaves check-ins alone.
- **Headaches following cuts (Dec 12, 2026):** `headPattern()` counts days in the last 2 weeks rated moderate or worse (or kind `eyes`) that fall on or within 2 days after a logged caffeine drop of more than 2 mg, counting only days after `headSlowed`. At 3 (`HEAD_PATTERN_N`), and when `slowerPreview` allows, `headNudge()` puts "Headaches are following your cuts. Adjust your taper?" on the done screen (after the mug-drop nudge, before "Headache today?") and in the Progress headache section. Both open `openTaperAdj`: smaller steps from tomorrow, or hold 3 days then smaller steps, with `lockMini` (flip labels) and finish dates. If the new finish is past the first plan's finish (`origSu`), a confirm screen shows both dates. Applying sets `headSlowed`; Keep my plan snoozes 7 days (`headAskUntil`). The threshold is the app's own rule and says so on screen. Test: `test_head_taper.py`.
- **Last step before zero:** for quit plans, on the day before zero the done screen offers "Zero tomorrow. Not ready? Hold this level 3 days" (`openLastHold`). The hold is `applyAdj({start,hold:3,rate},ti+1)`. Either answer sets `lastHoldAsked`, so it asks once.
- `mgOf`, `cupLbl`, `logFill`, `isCut`, `endLabel` and `planNow()` (today's state, whether you're holding, current rate) are helpers.

**State keys:**

| Key | What it holds |
|---|---|
| `setup` | The plan: mug size, mugs, strength, start date. `goal:{type:"cut",mg}` for people cutting back |
| `adj` | Plan adjustments. Lock-in entries carry `lock:true` |
| `orig` | `{setup, date}`: the plan as first built (onboarding or Edit plan, via `snapOrig`). The original line is `planFor(orig.setup)` with no `adj`. Older saves get it backfilled from the current setup (`backfill:true`) by `origSu()` |
| `logs` | Per-day log: `{fill, mugs, sx:{head,focus,mood,tired}, hk}`. `hk` is the headache kind: `fuzzy`, `throb` or `eyes` |
| `checkins` | Weekly check-ins |
| `sens` | Caffeine sensitivity screener result |
| `why` | Why you drink coffee (menu: "Why you drink coffee") |
| `quitWhy` | Main reason to cut back `{k, own}`: `k` from `QUIT_WHY` (health, sleep, depend, anxious, doctor, other), `own` is their own words, up to 80 characters. Shown on Help, the urge-surf start and Menu › You |
| `plans` | If-then plans |
| `cravings`, `surfs` | Craving log and urge-surf history |
| `bg` | Break-glass days |
| `rt`, `rtNudge` | Reaction checks `{date, med, n, slow, fs, ctx:"before"/"after"/"earlier", taps}` and the nudge toggle |
| `notes`, `notePrompt` | Evening notes `{date:{text,ts}}` and the after-5 pm prompt toggle |
| `catchup` | Last catch-up answer `{date, mg, restart}` or `{date, kept}`. Counts as activity, so Today doesn't ask again |
| `lockStack`, `lockAskAfter` | Lock-in history (the `adj` snapshot before each lock) and when to ask again |
| `headAskUntil`, `zeroAskUntil` | Snooze dates for nudges |
| `headSlowed` | Date the plan was last slowed from the headache screen; earlier headache days stop counting toward the nudge |
| `lastHoldAsked` | Date the last-step hold was offered and answered |
| `askTriggers` | Whether to ask questions after surfing |
| `surfIntro`, `onboarded`, `unit` | Flags, how you measure your pour (%, ml, oz or cups) |
| `factSeen` | The date today's fact was last opened (clears the Learn dot). `factIdx` is old and unused |
| `amt` | How amounts show: `mg` (caffeine, default), `oz` or `ml` (of coffee, worked out from `setup.mg8`). Tapping any amount cycles it |
| `snd` | Unused, because sounds are on hold |
| `nudge` | Snooze dates per done-screen nudge `{rem, inst, sens, why, bk}` |
| `reminder` | Calendar reminder `{time, set}` |
| `ms`, `msInit` | Milestones `{key: date}` and the one-time backfill flag |
| `lastBackup` | Date of the last backup or plan copy |
| `sensMeds` | The setup answer to the medicine and pregnancy question |
| `share`, `gcDay` | Anonymous counts (`false` = off) and the last day an active count was sent |

**Content arrays**
- `SRC` has 82 sources, each `{c: citation, u: url}`. `SRC_GROUPS` sorts them into 8 topics (the 8th is Safety: medicines, pregnancy, warning signs) for the Research page, and `SRC_KEY` holds one-line findings.
- **Adding a source** means adding it to all three, or `srcFinding()` falls back to the first sentence it can find.
- The other content arrays:
  - `FACTS` (42 findings, one rotating on open)
  - `SYMPTOMS` (9 symptom sheets)
  - `HARD` (sleep, travel, deadline)
  - `BG_OPTS` (break-glass drinks: decaf first at 7 mg, the top of McCusker 2006's brewed range per 8 oz, then green tea, cola, dark chocolate, black tea)
  - `HEAD_KINDS`
  - `MOTIVES` (6 reasons)
  - `OB_INTRO` (2 onboarding story cards, each a list of `rows`: why quitting is hard, and how Last Cup works and adapts. Skip jumps to the plan questions. Cards can also carry `help` lists or a paragraph)
  - `TRIGS` and `WHERES` (craving log)
- `SOUND_ON=false` turns the sound feature off.

## What's built (as of this handover)

**Onboarding (11 screens, Dec 8, 2026):** welcome (promise line "Quit coffee by the line on your mug."), then 2 story cards (skippable): why it's hard and how Last Cup works. Then:
- mug, with measuring options
- pour
- mugs per day
- strength
- one safety question: the medicine and pregnancy question (`SENS_Q` key `meds`), kept in setup by Ben's choice on Dec 8. It's saved as `state.sensMeds` and prefills the full screener later
- goal: quit, or cut back to 1 cup, 200 mg or 100 mg
- why cut back now (`QUIT_WHY`, pick one, with a finding and optional own words)
- the plan reveal (no "finish by" rule on day 1; Today still shows it)

There is no install step, no full sensitivity screener and no why-you-drink question in first run any more. They come back as done-screen nudges (see Growth). `renderInstallStep` is kept but unused.

Every screen fits without scrolling, with Next pinned.

**Today**
- **Before logging:** the mug with today's orange fill line and a Log button on its own line. Today never mentions break glass (Ben, Dec 7, 2026): break glass lives in Help (Hard day, Headache) and its day card on Progress.
- **Today's fact:** one quiet line above the mug ("Today's fact" plus a short headline), and a card under the nudge once logged. Both open a sheet with the full finding and its source. One fact a day: plan day N shows `factAt(N)` (`factDayN`, `todayFact`). Headlines live in `FACT_H`, keyed by each finding's opening words; each restates its finding, no new claims. Under 720 px tall the line is one row; under 600 px it hides so Log still fits.
- **After logging:** "All done for today."
  - **What it shows:** what you had, "You got this. Come back tomorrow." and a one-line tomorrow summary that opens the details.
  - **At most one nudge**, in this order:
    1. After the plan, coffee logged: "Had some coffee? A slip isn't a restart" (`openSlip`)
    2. "Keep going to zero?" (cut-back users at their level), or for quit plans on the day before zero, "Zero tomorrow. Not ready? Hold this level 3 days"
    3. "Down to one mug? Make that your plan" (3 days at fewer mugs)
    4. "Headaches are following your cuts. Adjust your taper?" (3 moderate or worse headache days within 2 days of a cut, last 2 weeks)
    5. "Headache today? What helps"
    6. A milestone earned today: share it (`msToday`, `shareMilestone`)
    7. "3 days under target. Lock in the lower level"
    8. "Want a nudge each morning? Add a daily reminder" (until set)
    9. Day 2+, phones not on the Home Screen: "Keep your plan safe. Add it to your Home Screen"
    10. Day 2+: the sensitivity screener; day 3+: why you drink it
    11. 7+ logs and no backup in 14 days: "Back them up in 10 seconds"
    12. after 5 pm, "How did today go? Add a note"
    13. "Got 30 seconds? Check your reaction time"
  - Tapping a new nudge snoozes it (`nudgeSnooze`, 3 days; install "Not now" 7 days; backup 7 days).
  - The done bar shows caffeine skipped so far once it passes 100 mg (`skippedMg`, `skipTxt`). Before logging, the hero shows it under "Down X%"

**Progress**
- **The main chart** (`drawChart`): three series with direct labels, no legend: "Original plan" (dashed gray), "Latest plan" (solid) and "You" (orange logs). With no changes to the plan, one line labelled "Plan". The tooltip and table add the original where it differs. The break-glass and keep-going cards sit below the chart. (The older "Before lock-in" ghost line was replaced by the original plan line, Dec 8, 2026.)
- **Weekly check-in** shows the same chart in compact form (`{compact:true,week:w}`), with the week being checked shaded.
- **Headaches:** a section with a caffeine strip above headache bars by kind, a count by kind, and a smaller-steps suggestion. The caffeine strip sits in its own band below the CAFFEINE label, and its start and end values try above, below and beside their dot until they touch no line, dot or label (Dec 12, 2026).
- **The rest:** craving stats, the focus test (now led by the reaction check experiment chart) and the weekly check-in.

**Surf tab** (orange wave, Dec 11, 2026: Ben brought it back as its own tab): opens the urge-surf takeover straight away. Its start screen has "Just log it, don't surf". If-then plans are in Menu › You.

**Help tab** (orange bolt). Ben (Dec 11): it must be calm and short for someone hurting right now. Keep it to labels and icons, no subtitles or explainer text.
- **Layout:** "What's hard right now?", your why (if set), then 8 symptoms in a two-column ruled grid, "Hard day ahead" (Short on sleep, Traveling, Deadline) in three columns, and a quiet "Craving? Surf the urge" link at the bottom.
- **Headache:**
  - **The picker:** fuzzy, throbbing or strong (after a big cut; key `eyes` kept for saved logs). Each kind has its own advice. Every headache screen ends with the same red-flag note (`HEAD_FLAGS`): sudden worst-ever headache, fever, stiff neck, confusion, weakness, vision changes, head injury, new headache after 50.
  - **Throbbing:** a hold-2-days button after repeated headaches.
  - **Strong, after a big cut:** an eye-pain check first (acute glaucoma), then break glass, "make my steps smaller" and a migraine note. It was "Behind the eyes" until the Dec 8, 2026 clinical review.
  - **Quiet note:** "Doesn't fit the pattern?"

**Urge surfing:** a full-screen takeover.
- **The steps:**
  1. Intro on first use.
  2. Rate the urge to start.
  3. A 60-second wave with a countdown.
  4. Rate it again and see a before/after chart.
  5. Optional questions on triggers and where you were, which can be turned off in the menu.

**Reaction check:** a 30-second tap test, kept out of the tab bar.
- **How it works:** a dot appears every 2 to 5 seconds. Tapping early counts as "Too soon", and 3 seconds without a tap is a miss.
- **The result:** your typical (median) tap time against your usual range, then a before/after-coffee tag.
- **Your experiment:** a weekly before-and-after-coffee chart inside the focus test.

**Lock-in:**
- **When it asks:** after 3 days in a row at least 5% under target. Not on break-glass days or after a moderate or severe headache.
- **What it does:** restarts the line from your highest low day at the same pace.
- **Go back:** undoes lock-ins only. Holds and pace changes made since then carry over. Available from Progress and from Menu › Your goal.

**Menu** (grouped)

| Section | Rows |
|---|---|
| You | reason, sensitivity, if-then plans, questions after surfing, notes, craving log |
| Your plan | goal, edit plan, how you measure, reaction check and its nudge, fridge chart |
| App and data | Home Screen, backup and restore, privacy |
| About | Research, replay intro |

Reset is a quiet link at the bottom.

**Learn:** opens on today's fact ("Today's finding"); Another moves on for that visit only. The dot on the tab shows until today's fact is opened. Also a research page with collapsed topic groups (one open at a time), and benefits in context.

## Growth (Dec 8, 2026)

From the product and growth review. Everything is free: no server, no paid service.
- **Share preview:** Open Graph and Twitter tags in `<head>`, image `og.png` (1200 × 630, drawn with the app's canvas code; regenerate by re-running the same drawing if the promise line changes).
- **Offline:** `sw.js` (network first for the page, cache first for fonts and icons). Registered only on https and never inside the artifact frame. Bump `VERSION` to drop old caches.
- **Daily reminder:** web push needs a sending server, so the reminder is a calendar event. `openReminder` offers an .ics file (`icsText`, repeats daily until a month after the plan ends) and a Google Calendar link (`gcalUrl`). Menu › Your plan › Daily reminder. `state.reminder={time,set}`. Needs a real iPhone test: how iOS handles the .ics download in Safari and from the Home Screen app.
- **Install on day 2:** `openInstallNudge`. On iPhone it copies the plan (backup text) first, because Safari and the Home Screen app keep separate data; the Home Screen welcome says "Bring your plan over", and the restore sheet has a Paste button that reads the clipboard.
- **Milestones:** `MS_ORDER` (start, cut25, onemug, half, level, free1, free7, free30), saved in `state.ms` when a log earns them (`msCheck`), backfilled once (`msBackfill`, `state.msInit`). Listed on Progress with Share.
- **Share cards:** `drawCard` draws a 1080 × 1350 PNG on a canvas; `shareCanvas` uses the share sheet on phones, else shows the image with Copy the link. `sharePlan` from Progress, the menu and the fridge chart (which now prints the link too).
- **Life after the plan (quit users):** `freeHTML` replaces the log screen: "Still coffee free today?" Yes logs zero, "I had some" opens the normal log (`freeLogOpen`). Every 7th day it shows the excuses watch with if-then plans.
- **Learn:** `FACTS` now opens with quit findings (first cup mostly reverses withdrawal, the Hopkins taper, sleep). The 5 Benefits findings moved to the end; they're still there.
- **Anonymous counts (Ben, Dec 8):** GoatCounter, free for non-commercial sites, cookieless, on by default, with an off switch at Menu › App and data › Anonymous counts (`state.share=false`). It uses the no-JavaScript pixel (`gc(path)`). Only fixed paths are sent: `/active/day-0`, `day-1`, `day-2-3`, `day-4-7`, `day-8-14`, `day-15-30`, `day-31-plus` (once a day), `/active/home-screen`, and `/event/plan-started`, `logged`, `milestone-<key>`, `reminder`, `share-plan`, `share-milestone`. `GC_CODE` is `bpopken` (Ben's GoatCounter site, Dec 12, 2026; dashboard at bpopken.goatcounter.com). The app uses the pixel endpoint instead of GoatCounter's count.js, so only the fixed paths above are counted, never the page URL. Set `GC_CODE` to "" to switch counting off for everyone. Never sent inside the artifact frame or off https.
- **Later (Ben, Dec 8):** a "Coffee free by February" campaign in late December. Not built.

## Native iOS app (Dec 12, 2026)

A Capacitor 9 shell in `ios/` wraps the same `index.html`. Mac steps, signing and limits are in `native/README.md`.
- `python3 build.py` copies the web app into `www/` (Capacitor's `webDir`); `npm run sync` also runs `npx cap sync ios`. GitHub Pages still serves the repo root.
- In `index.html`, `ENV.native` is true inside the app and `NP(name)` returns a plugin from `window.Capacitor.Plugins` (null in a browser, so every native helper does nothing there).
- **Notifications** (`openReminderNative`, `notifList`, `remSync`): morning reminder, caffeine cutoff 30 minutes before `sensCutoff()`, and 24 h / 3 day / 7 day coffee-free alerts for quit plans. One-off notifications, rebuilt on open and 1.2 s after each save; ids 7000+, 7100+, 7200+, under iOS's 64. `state.reminder={time,set,native:true,morning,cutoff,streak}` (each kind on unless `false`). In a browser the reminder stays the calendar event.
- **Widget:** `ios/App/LastCupWidget/` (SwiftUI). `widgetData()` sends `{today, streak, streakAsOf, zero, quit, days:{date:{limit,had}}}` (14 days) through the app plugin `LastCupWidget` (`ios/App/App/LastCupWidgetPlugin.swift`) into App Group `group.com.bpopken.lastcup`.
- **Also:** `buzz()` haptics (log, surf, milestone), `nativeShare()` for cards, `nStatus()` status bar, and `nativeSave`/`nativeRestore` mirror `lastcup.v1` to Preferences.
- Test: `test_native.py` (fake plugins in Chrome). The Swift code hasn't been compiled in the cloud session.

## Mockup canvas

Each row of artboards is one feature. The canvas layout file is `project/canvas.json` in the Design artifact. Read it before adding rows.

| Row (y) | Topic |
|---|---|
| 0 | Hard day kit |
| 1300 | Urge surfing takeover |
| 2600 | Surf, one tap away |
| 3900 | Menu in sections |
| 5400 | Cravings and research |
| 7000 | Headaches |
| 8300 | Calm home: all done for today |
| 9600 | Reaction check |
| 10900 | Moving cards off Today, nudge toggle |
| 12200 | Evening note |
| 13500 | Ahead of your taper: lock in or go back |
| 14800 | Craving and Help merged, icon options |
| 16100 | Onboarding: why it's hard, and how Last Cup helps |
| 17400 | Tap any amount: mg, oz or ml |
| 18700 | Your reason to cut back, and where it comes back |

**Next free row:** y = 20000, with its title note at about y = 19700. Boards are 402 × 874, spaced 482 apart.

The mockups are hand-written HTML artboards (`*.dc.html`). They show intent; the app is the source of truth where they differ.

## Testing

`dev/tests/` holds Playwright scripts. They need Python, `playwright` and Chrome; point the `CHROME` environment variable at the binary if it isn't `/usr/bin/google-chrome`.

- `seed.py` holds `SEED`, which fills in a realistic plan and logs. Use it with `page.evaluate(SEED, "easy"|"mid"|"hard")`.
- `test_headache.py`, `test_done_and_reaction.py`, `test_notes.py`, `test_lockin.py`, `test_scroll_top.py`, `test_help_tab.py` (also the Surf tab), `test_daily_fact.py` (Today's fact line and card, sheet, Learn, next-day change, headlines), `test_onboarding_story.py`, `test_chart_tip.py`, `test_units.py`, `test_why.py`, `test_break_glass.py` (five choices, decaf first, Log button pinned above the tab bar) and `test_nav_fit.py` (Log fits, tab bar on every screen, no text under 10 px) each print what they check and end with `errs []` when there are no page errors.
- **Before shipping:**
  1. Pull the main `<script>` into a file and run `node --check` on it.
  2. Run `grep -c $'\u2014' index.html`, which counts em dashes. It must be 0.
  3. Look at screenshots at the three phone sizes, checking for orphans and overflow.

`test_mug_drop.py` logs 1 mug against a 2-mug plan and checks the 2-day offer, the sheet, the plan after accepting, and the menu's What you drink now (pass an output folder and a size).

`test_taper_lines.py` checks the original, latest and logged lines on Progress and in the check-in, label overlap and size at the three sizes, the table and tooltip, and the backfill of `orig` for older saves.

`test_today_no_bg.py` checks that Today never mentions break glass, even on a break-glass day, and that the Progress card still shows.

`test_past_days.py` checks every Past days entry point, saving and updating a past day (symptoms kept, plan and today untouched), the check-in round trip, and fit at the three sizes.
`test_growth.py` walks the 11-screen onboarding, every new nudge in order, the reminder file, milestones and share cards, the skipped line, the plan-complete screen and a slip. Run it with an iPhone user agent (it sets one).

`test_head_chart.py` checks the Progress headache chart with 7 data shapes (falling, rising, a late drop, zigzag, flat low, a gap, the seed) at the three sizes: the caffeine line, its dots and its values never touch a label or each other, stay inside the chart, and no text is under 10 px.

`test_catchup.py` checks the catch-up screen after missed days, a check-in with 0 logs, and that the check-in symptom rows never overlap.

Chrome can't reproduce Safari quirks, so test on a real iPhone when possible.

## Open items

1. **Mug calibration.** The fill lines in `mug/` are provisional, built on assumed dimensions: the print area starting about 10 mm above the base and a straight inner wall about 73 mm across.
   - **What's needed:** print `mug/lastcup-mug-test-ruler.png` on a test mug, add water in 25 g steps and record the water height in mm against the ruler.
   - **Then:** regenerate the fill lines with `mug/gen.py`.
2. **Sounds are on hold** (`SOUND_ON=false`). The ideas were pour, drip and steam ritual sounds for logging and completing things. Revisit only if asked.
3. **Real-device testing on an iPhone**, especially Home Screen install, storage and the reaction check's touch timing.
4. **README** was refreshed on Dec 8, 2026. Keep it in step with this file.
5. **Skill proposals** were offered in chat and may or may not have been saved:
   - digital-product-design (no-orphans rule, open-at-top rule)
   - evidence-to-feature
   - second-half-app-builder
   - evidence-based-tracker-app
   - maine-adult-soccer-site

   Check the saved skills.

## Research notes worth keeping

- **Taper:** gradual reduction following the Johns Hopkins trials (Evatt 2016; Sweeney 2019), never more than about 25% of the starting amount per week.
- **Withdrawal timing:** onset 12 to 24 hours, peak 20 to 51 hours, gone in 2 to 9 days (Juliano and Griffiths 2004).
- **Withdrawal headache:**
  - **Definition:** the ICHD-3 (International Classification of Headache Disorders) criteria under 8.3.1.
  - **How common:** Couturier 1997 found that half of 20 volunteers got a moderate to severe headache after 24 hours without caffeine, and all recovered within an hour of caffeine.
  - **Migraine:** Alstadhaug 2020 found that stopping caffeine suddenly set off severe migraine attacks in 7 of 9 people with migraine.
  - **Where it hurts:** no research sorts withdrawal headaches by location, and ICHD-3 defines them by timing (starts within 24 hours, clears within an hour of 100 mg or within 7 days, after more than 200 mg a day). The app says so.
- **Safety (clinical review, Dec 8, 2026):** the meds question names lithium and clozapine (cutting caffeine raised lithium above range in Song 2024, a case report; lowered clozapine 47% in Carrillo 1998, 7 patients). Pregnancy shows the ACOG under-200 mg advice. Pain reliever tips carry FDA label cautions (acetaminophen with liver disease or 3+ drinks a day; NSAIDs with ulcers, kidney disease, blood thinners, or from 20 weeks of pregnancy). Chest pain says call 911. The 25% weekly ceiling is still cited to WebMD consumer guidance (`webmd`), because no primary source states that number.
- **Reaction time:**
  - **Phone tests work:** a 3-minute smartphone reaction test was valid against a 10-minute lab test (Grant et al. 2017, not Basner).
  - **Withdrawal slows reactions:** Rogers 2013 found that caffeine withdrawal slows simple reaction time.
  - **Not settled:** the withdrawal-reversal question is debated (James and Rogers 2005; Haskell 2005).
- **Decaf as break glass:** Mills et al. 2023 (61 heavy coffee drinkers, 24 hours without caffeine): decaf eased withdrawal more than water, even when people were told it was decaf. Short-term only. Brewed decaf measured 8.6 to 13.9 mg per 16 oz (McCusker 2006), so up to about 7 mg per 8 oz.
- **Urge surfing:** tested in smokers (Bowen and Marlatt 2009), not in coffee drinkers. The app says so.
- **Excuses:** Fotuhi et al. 2013 (smokers, International Tobacco Control survey) found justifications for smoking faded after quitting and returned with relapse. Confirmed from summaries; the full text wasn't read. Smokers only, and onboarding says so.
- **Reasons to cut back:** Juliano 2012 (94 treatment seekers): health concerns 59%, not wanting to be dependent 35%, 43% advised by a medical professional to cut back. Rodda 2020 (online survey on cutting back): sleep problems and dependence worries were the harms cited most. Both checked against abstracts, not full text.
- **77% cut:** from the American University news release on Evatt 2016 (`evattNews`). The paper's full text couldn't be reached from the cloud session, so the app attributes 77% to the release only, and onboarding no longer states it.
- **25% a week:** WebMD, "How caffeine may help (and cause) headaches", says experts suggest cutting by no more than 25% a week (checked by web search, Dec 6, 2026). It's consumer guidance, not a trial number, and the app says so.
- **Top-up study** (`topup2005`): Heatherley, Hayward, Seers and Rogers, Psychopharmacology 2005, PubMed 15696321.
