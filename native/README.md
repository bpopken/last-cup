# Last Cup on iPhone (Capacitor)

The iOS app is a native shell around the same `index.html` that GitHub Pages serves. The web app still has no real build step, and it still works the same in Safari, from the Home Screen and in the Claude artifact. In the app, it adds a few native features:

| Feature | Plugin or file | What it does |
|---|---|---|
| Notifications | `@capacitor/local-notifications` | **Morning reminder** at your time ("Pour to today's line."), skipped on days you already logged. **Caffeine cutoff**, 30 minutes before your noon cutoff (10 am if the sensitivity screener rates you high). **Coffee-free streak** at 24 hours, 3 days and 7 days, for quit plans once the plan reaches zero. Each one has its own on/off switch. They're scheduled on the phone, so they fire with the app closed or the phone locked. They stop a month after the plan ends. |
| Home Screen widget | `ios/App/LastCupWidget/` (WidgetKit, SwiftUI) | Small: today's caffeine against today's limit, or the coffee-free streak once you're at zero. Medium: both. It reads a summary the app writes to a shared App Group (`group.com.bpopken.lastcup`). |
| Haptics | `@capacitor/haptics` | A light tap when you log, a firmer one after you surf an urge, a success buzz for a milestone. |
| Share sheet | `@capacitor/share`, `@capacitor/filesystem` | Milestone and plan cards open the iOS share sheet with the image and link. |
| Status bar | `@capacitor/status-bar` | Dark status bar text on the white screens, light on the black reaction check. |
| Safer storage | `@capacitor/preferences` | Every save is also kept in iOS storage. If the web view's storage is ever cleared, the app restores your plan from it. |

In a browser none of the plugins exist, so the reminder stays the calendar event and nothing else changes. Everything is free: no server and no paid service. Nothing goes to the App Store.

## One-time setup on your Mac

1. **Install Xcode 27 or later** from the Mac App Store. Capacitor 9 requires it. Open it once and let it install its components.
2. **Install Node.js 24 or later.** Capacitor 9 requires it. Use the macOS installer at [nodejs.org](https://nodejs.org), then check with `node -v` in Terminal.
3. **Get the code** (skip if you already have it), then install the packages:
   ```
   git clone https://github.com/bpopken/last-cup.git
   cd last-cup
   npm install
   ```

## Open it in Xcode

```
npm run ios
```

That runs `python3 build.py` (copies `index.html`, the manifest and icons into `www/`), then `npx cap sync ios` (copies `www/` into the iOS project and updates the plugins), then opens the project in Xcode. The first time, Xcode takes a minute to fetch the Swift packages. There's no CocoaPods step.

## Signing (both targets)

The project has two targets: **App** and **LastCupWidget** (the widget). Both need a team.

1. In Xcode, click **App** at the top of the left sidebar.
2. Pick the **App** target, open **Signing & Capabilities**, tick **Automatically manage signing**, and pick your team. With a free Apple ID, add it first under Xcode › Settings › Accounts; it shows as "Your Name (Personal Team)".
3. Do the same for the **LastCupWidget** target.
4. **App Groups:** both targets already list `group.com.bpopken.lastcup`. If Xcode shows it in red, click the refresh button next to it, or remove and re-add it with the + under App Groups.
5. **If the bundle id is taken** (Xcode says "Failed to register bundle identifier"), change `com.bpopken.lastcup` to something of yours, such as `com.yourname.lastcup`. Then change the widget's to match (`com.yourname.lastcup.LastCupWidget`) and the App Group in both targets, `LastCupWidgetPlugin.swift` and `LastCupWidget.swift` (they must all be the same).

**Free Apple ID or paid?** Notifications, haptics and sharing work with a free Apple ID. The widget needs an App Group, and reports differ on whether a free Personal Team can register one. If Xcode won't sign the widget with your free team, select the **App** target, open **Build Phases**, and remove `LastCupWidget.appex` under **Embed Foundation Extensions** and `LastCupWidget` under **Target Dependencies**. Then, under **Signing & Capabilities**, remove App Groups from the App target. That builds the app without the widget. Everything else still works. A paid Apple Developer account ($99 a year) supports App Groups.

## Run it on your iPhone

1. Plug in your iPhone and tap **Trust** on the phone if asked.
2. Turn on **Developer Mode** on the phone: Settings › Privacy & Security › Developer Mode, then restart. It shows up after the phone has been connected to Xcode once.
3. Pick your iPhone in the device menu at the top of Xcode, with the **App** scheme selected, and press **Run** (▶).
4. If the phone says "Untrusted Developer": Settings › General › VPN & Device Management, tap your Apple ID, then **Trust**.
5. **Add the widget:** long-press the Home Screen, tap **Edit** › **Add Widget**, search for Last Cup, and pick small or medium. Open the app once first, so the widget has data.

With a free Apple ID, the app runs for 7 days before it needs another Run from Xcode. With a paid account, it's a year.

## After you pull new changes

```
git pull
npm install
npm run sync
```

Then press Run in Xcode again. `npm run sync` copies the new `index.html` into the app. Without it, the app keeps the old copy.

## Bring your plan over from Safari

The app starts empty, because Safari, the Home Screen web app and the native app each keep their own data.

1. In Safari (or the Home Screen web app), open the menu, tap **Back up or restore**, then **Copy as text**.
2. In the native app, on the welcome screen, tap **Bring your plan over**, then **Paste**.

## Try the notifications

Menu › Your plan › **Notifications** › **Turn on notifications**. iOS asks once: tap **Allow**. To see one fast, set the morning time two minutes ahead, lock the phone and wait. If you tapped Don't Allow, turn it on in Settings › Notifications › Last Cup.

## What's in the repo

| Path | What it is |
|---|---|
| `build.py` | Copies the web app into `www/`, Capacitor's web folder. Stops if `index.html` has an em dash |
| `package.json` | Capacitor 9 and the plugins. `npm run build`, `npm run sync`, `npm run ios` |
| `capacitor.config.json` | App id `com.bpopken.lastcup`, app name, `webDir: www`, plugin settings |
| `ios/App/App.xcodeproj` | The Xcode project (made by `npx cap add ios`, then the widget target was added) |
| `ios/App/App/LastCupWidgetPlugin.swift` | A small app plugin that writes the widget summary into the App Group and reloads the widget |
| `ios/App/LastCupWidget/` | The widget's SwiftUI code, Info.plist and entitlements |
| `dev/tests/test_native.py` | Runs the app's native paths in Chrome with fake plugins |
| `www/`, `node_modules/` | Made on your Mac by the commands above; not in Git |

No signing certificates, team ids or other secrets are in the repo. Xcode keeps those on your Mac.

## Limits, said plainly

- **Not built in Xcode yet.** The project was generated in a Linux cloud session, which can't run Xcode or the iOS Simulator. The web side is tested (`dev/tests/test_native.py` fakes the plugins in Chrome), but the Swift code (the widget and its plugin) hasn't been compiled. If the first build shows an error, send it over.
- **Anonymous counts** (GoatCounter) only run on the https site, so the app sends none.
- **Push notifications** (sent from a server) would need a paid account, a push key and a sending server. Local notifications cover everything here without them.
- The app icon is the 512 px web icon scaled up to 1024 px. A sharper redraw would help before anyone else sees it.
