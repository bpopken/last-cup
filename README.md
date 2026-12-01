# Last Cup

A phone-sized web app that helps you quit coffee by tapering how full you fill your mug. No milligram math: each day it shows a fill line, you pour to it, and the line drops a little until the mug is empty.

Built as a single self-contained `index.html` (no build step, no server, no dependencies beyond Google Fonts). Sized for iPhone 17 (402 pt wide) and works in any modern browser.

## Features

- **Install prompt and menu.** Onboarding explains that Last Cup is a web app and walks iPhone and Android users through saving it to the Home Screen before setup, since an iPhone Home Screen app keeps its own data separate from Safari. A menu (top right) holds Edit plan, the fridge chart, install steps, a data and privacy explainer, sources, and Reset.
- **Opening screen and first-run onboarding.** A brief launch screen on every open, then for new users a welcome, four short science cards, four one-question setup screens, and a plan reveal with your coffee-free date and a choice to start today or tomorrow.
- **Personal taper plan.** Enter mug size, usual fill, mugs per day and coffee strength. The plan runs 4 to 6 weeks depending on your starting dose and never cuts more than about 25% of your starting amount per week.
- **Fewer, fuller cups.** The plan tracks total daily coffee and splits it into the fewest cups that fit in a full mug, so two 50% cups become one full cup.
- **Daily logger with a mug drawing.** Black outline mug on white, hatched to show what you poured, with an orange line for today's target.
- **Symptom check.** Rate headache, focus, mood and fatigue each day (None, Mild, Moderate, Severe), based on four clusters of the Caffeine Withdrawal Symptom Questionnaire.
- **Weekly check-in.** Reviews logged caffeine and symptoms, then recommends holding, slowing down, resetting from your actual level, or keeping going, and shows the new coffee-free date before you apply it.
- **What to expect tomorrow.** After you log, a banner explains tomorrow's pour and the likely withdrawal timing.
- **A research finding on every open.** 24 rotating findings, each linked to its source study.
- **Progress chart.** Daily caffeine vs plan, with the planned fill % and cup count for every day.
- **Withdrawal toolkit.** Tap a symptom for evidence-based alternatives (acetaminophen or ibuprofen, walks, daylight, 10 minute naps, meditation).
- **Fridge chart.** A letter-size printable sheet with a bar chart and a check-off calendar, one box per cup. Save it as an image and print from Photos.

## Run it

Open `index.html` in a browser. To use it on your phone, host it with GitHub Pages:

1. In the repo, go to **Settings > Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. Open the published URL on your phone and use **Share > Add to Home Screen**.

## Data and privacy

All logs are stored in `localStorage` on the device you use. Add the app to your Home Screen and set it up from the icon: on iPhone, Safari can clear a site's data after 7 days of Safari use without a visit, Home Screen apps are exempt, and the two do not share data. Nothing is sent to a server, and data does not sync between devices or browsers. Clearing site data erases your log.

## The science

The taper follows the gradual reduction approach used in Johns Hopkins trials:

- Evatt, Juliano & Griffiths, *J Consult Clin Psychol*, 2016: a 5 week progressive reduction cut intake substantially, with no significant rebound for up to a year.
- Sweeney et al., *Drug Alcohol Depend*, 2019: the program also worked as a self-guided manual.
- Juliano & Griffiths, *Psychopharmacology*, 2004: withdrawal starts 12 to 24 hours after a cut, peaks at 20 to 51 hours and lasts 2 to 9 days.
- Rogers et al., *Neuropsychopharmacology*, 2010, and James & Rogers, *Psychopharmacology*, 2005: in regular users, caffeine's apparent benefits are mostly the reversal of withdrawal.

Full source links are listed inside the app. The weekly check-in thresholds are this app's own rules built from these findings; no trial has tested those exact numbers.

## Disclaimer

Not medical advice. If you are pregnant, take ADHD or heart medication, or have an anxiety disorder, check your plan with a clinician.
