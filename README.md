# Last Cup

**Quit coffee by the line on your mug.** Each day Last Cup shows a fill line. You pour to it, and the line drops a little until the mug is empty or you reach the level you chose. No milligram math. Free, private, no account.

Try it at [bpopken.github.io/last-cup](https://bpopken.github.io/last-cup/). It's one self-contained `index.html` plus a small service worker (`sw.js`) for offline use. No build step, no server and no dependencies beyond Google Fonts. It's sized for iPhone 17 (402 × 874 points) and works in any modern browser.

## What it does

### Setup

A welcome and two short cards, then seven questions, one per screen: your mug, pour, mugs per day, coffee strength, one safety question about medicines and pregnancy, your goal (quit, or cut back to 1 mug, 200 milligrams (mg) or 100 mg) and why you're cutting back now. It ends with a plan reveal: "Coffee free by" a date. Every screen fits without scrolling.

The rest of the caffeine sensitivity screener and "what keeps you reaching for it" come later, on days 2 and 3, so the plan shows up first.

### Four tabs

- **Today.** A mug drawing with today's orange fill line and a Log button. Once you log, it becomes "All done for today," with a one-line look at tomorrow, caffeine skipped so far and at most one gentle nudge. Today never scrolls.
- **Progress.** Daily caffeine against the plan, milestones you can share, headaches by kind, craving stats, a focus test and the weekly check-in.
- **Help.** "Craving right now? Surf it." sits at the top, with a quick craving log and your if-then plans. Below are hard-day kits for poor sleep, travel and deadlines, and tips for each withdrawal symptom.
- **Learn.** A rotating research finding, a Research page of cited sources grouped by topic, and benefits in context.

### Tools for hard moments

- **Urge surfing.** A full-screen, 60-second wave. Rate the urge before and after and see the change.
- **Headache help.** Pick the kind: fuzzy, throbbing or strong after a big cut. Each kind gets its own advice, repeated headaches can pause or slow the plan, and every headache screen lists the warning signs that need a doctor.
- **Break glass.** A measured small amount of caffeine, decaf first, for a day you really need it. It's logged without breaking the plan.
- **Reaction check.** A 30-second tap test you can take before and after coffee, to see whether it really sharpens you.

### A plan that adapts

- **Weekly check-in.** It reviews your logs and symptoms, then suggests holding, slowing down or keeping going.
- **Lock-in.** After 3 days in a row under target, or 3 days on fewer mugs, the app offers to restart the line from your new lower level. You can go back later.
- **Catch-up.** Missed a few days? It asks what you drink now and restarts from there.
- **Your measure.** Track fill as a percentage, milliliters, ounces or cups.

### Staying with it

- **Daily reminder.** Adds a daily event to Apple, Outlook or Google Calendar, since a web app can't send its own alerts without a server.
- **Milestones.** Down 25%, down to one mug, half the caffeine, your first coffee-free day, a week and 30 days. Each one makes a shareable image with the link.
- **Share my plan.** An image of your plan and end date, from Progress, the menu or the fridge chart.
- **After the plan.** A one-tap "Still coffee free today?", a weekly watch for the "just today" excuses, and a kind word after a slip, with an option to restart a short taper.
- **Fridge chart.** A printable chart of the whole plan, saved as an image.
- **Evening notes.** An optional prompt after 5 pm.

## Data and privacy

Everything is saved on your device in `localStorage`. Your plan and logs are never sent anywhere, and nothing syncs between devices. The app counts anonymous usage with [GoatCounter](https://www.goatcounter.com/), with no cookies: only fixed labels such as "opened on day 4 to 7" or "logged a day", never your numbers, notes or reasons. Turn it off in the menu under Anonymous counts. Backup and restore are in the menu, and the app reminds you to back up after a week of logs.

On iPhone, add the app to your Home Screen and open it from the icon. Safari can erase a site's data after 7 days of use without a visit. Home Screen apps are exempt, and the two keep separate data. On day 2 the app offers to copy your plan, so you can add it to your Home Screen and paste it in there.

## Run it

Open `index.html` in a browser. To use it on your phone, host it with GitHub Pages:

1. In the repo, go to **Settings > Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. Open the published address on your phone and use **Share > Add to Home Screen**.

## The science

Every claim in the app cites a source, and the full list is on the Research page. The app says plainly when evidence is weak or mixed.

- **Taper.** The plan follows the gradual reduction approach tested at Johns Hopkins (Evatt, Juliano and Griffiths, 2016; Sweeney et al., 2019). It never cuts more than about 25% of your starting amount in a week.
- **Withdrawal timing.** Symptoms usually start 12 to 24 hours after a cut, peak at 20 to 51 hours and last 2 to 9 days (Juliano and Griffiths, 2004).
- **Symptom check.** The daily ratings follow four clusters of the Caffeine Withdrawal Symptom Questionnaire (Juliano et al., 2012).
- **Reaction check.** A 3-minute smartphone reaction test held up against a 10-minute lab test (Grant et al., 2017). Whether caffeine helps regular users beyond reversing withdrawal is still debated (James and Rogers, 2005).
- **Urge surfing.** It has been tested in smokers (Bowen and Marlatt, 2009), not in coffee drinkers.

The check-in and lock-in thresholds are this app's own rules, built from these findings. No trial has tested those exact numbers.

## Disclaimer

Not medical advice. If you are pregnant, take lithium, clozapine or another psychiatric medicine, take medication for attention deficit hyperactivity disorder (ADHD) or your heart, or have an anxiety disorder, check your plan with a clinician.
