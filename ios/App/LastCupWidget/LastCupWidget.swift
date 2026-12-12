import WidgetKit
import SwiftUI

// Last Cup Home Screen widget: today's caffeine against today's limit, and the coffee-free streak.
// Data comes from the app (index.html widgetData) through the App Group's shared UserDefaults.
// Design follows the app: black ink on white, fine rules, one orange accent that marks today's limit.

enum LastCupShared {
    static let appGroup = "group.com.bpopken.lastcup"   // must match both .entitlements files
    static let key = "lastcup.widget"
}

struct DayInfo: Decodable {
    let limit: Int
    let had: Int?
}

struct Summary: Decodable {
    let plan: Bool
    let quit: Bool?
    let today: String?
    let streak: Int?
    let streakAsOf: String?
    let zero: String?
    let days: [String: DayInfo]?

    static func load() -> Summary? {
        guard let json = UserDefaults(suiteName: LastCupShared.appGroup)?.string(forKey: LastCupShared.key),
              let data = json.data(using: .utf8) else { return nil }
        return try? JSONDecoder().decode(Summary.self, from: data)
    }
}

/// What one widget entry shows on a given date.
struct Snapshot {
    enum Kind { case noData, noPlan, taper, free }
    var kind: Kind
    var limit: Int = 0
    var had: Int? = nil
    var streak: Int = 0
    var streakNote: String? = nil

    static func on(_ date: Date, from s: Summary?) -> Snapshot {
        guard let s = s else { return Snapshot(kind: .noData) }
        guard s.plan else { return Snapshot(kind: .noPlan) }
        let day = isoDay(date)
        var snap = Snapshot(kind: .taper)
        if let info = s.days?[day] {
            snap.limit = info.limit
            // "had" is only known for the day the app last saved
            snap.had = (day == s.today) ? info.had : nil
        } else {
            return Snapshot(kind: .noData)
        }
        // Streak: counted by the app up to streakAsOf. Still current if that was today or yesterday.
        let streak = s.streak ?? 0
        if let asOf = s.streakAsOf, asOf == day || asOf == isoDay(date.addingTimeInterval(-86_400)) {
            snap.streak = streak
        } else if streak > 0, let asOf = s.streakAsOf {
            snap.streak = streak
            snap.streakNote = "Last log " + shortDate(asOf)
        }
        if s.quit == true, let zero = s.zero, day >= zero { snap.kind = .free }
        return snap
    }
}

func isoDay(_ d: Date) -> String {
    let f = DateFormatter()
    f.calendar = Calendar(identifier: .gregorian)
    f.locale = Locale(identifier: "en_US_POSIX")
    f.dateFormat = "yyyy-MM-dd"
    return f.string(from: d)
}

func shortDate(_ iso: String) -> String {
    let p = DateFormatter(); p.locale = Locale(identifier: "en_US_POSIX"); p.dateFormat = "yyyy-MM-dd"
    guard let d = p.date(from: iso) else { return iso }
    let f = DateFormatter(); f.locale = Locale(identifier: "en_US"); f.dateFormat = "MMM d"
    return f.string(from: d)
}

struct Entry: TimelineEntry {
    let date: Date
    let snap: Snapshot
}

struct Provider: TimelineProvider {
    func placeholder(in context: Context) -> Entry {
        Entry(date: Date(), snap: Snapshot(kind: .taper, limit: 140, had: 95, streak: 0))
    }

    func getSnapshot(in context: Context, completion: @escaping (Entry) -> Void) {
        let s = Summary.load()
        completion(Entry(date: Date(), snap: s == nil ? placeholder(in: context).snap : Snapshot.on(Date(), from: s)))
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<Entry>) -> Void) {
        // One entry now, then one at each of the next 3 midnights, so the limit turns over with the day
        // even if the app isn't opened. The app reloads the timeline after every save.
        let s = Summary.load()
        let cal = Calendar.current
        var entries = [Entry(date: Date(), snap: Snapshot.on(Date(), from: s))]
        var next = cal.startOfDay(for: Date())
        for _ in 0..<3 {
            next = cal.date(byAdding: .day, value: 1, to: next)!
            entries.append(Entry(date: next, snap: Snapshot.on(next, from: s)))
        }
        completion(Timeline(entries: entries, policy: .atEnd))
    }
}

private let ink = Color(red: 0.067, green: 0.067, blue: 0.067)
private let accent = Color(red: 0.91, green: 0.282, blue: 0.047)   // #e8480c, today's limit
private let muted = Color(red: 0.42, green: 0.42, blue: 0.42)
private let rule = Color(red: 0.85, green: 0.85, blue: 0.85)

struct Eyebrow: View {
    let text: String
    var body: some View {
        Text(text.uppercased())
            .font(.system(size: 11, weight: .heavy))
            .tracking(0.8)
            .foregroundStyle(muted)
    }
}

/// Today's caffeine against today's limit, with a fine bar. The orange tick marks the limit.
struct TodayBlock: View {
    let snap: Snapshot
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Eyebrow(text: "Today")
            if let had = snap.had {
                HStack(alignment: .firstTextBaseline, spacing: 3) {
                    Text("\(had)").font(.system(size: 34, weight: .heavy)).monospacedDigit()
                    Text("/ \(snap.limit) mg").font(.system(size: 13, weight: .bold)).foregroundStyle(muted)
                }
                GeometryReader { g in
                    let scale = Double(max(snap.limit, had, 1))
                    ZStack(alignment: .leading) {
                        Rectangle().fill(rule).frame(height: 2)
                        Rectangle().fill(ink).frame(width: g.size.width * Double(had) / scale, height: 6)
                        Rectangle().fill(accent).frame(width: 2, height: 12)
                            .offset(x: max(0, g.size.width * Double(snap.limit) / scale - 2))
                    }
                    .frame(maxHeight: .infinity, alignment: .center)
                }
                .frame(height: 12)
                Text(had <= snap.limit ? "Logged. Within today's limit." : "Logged. Over today's limit.")
                    .font(.system(size: 11, weight: .semibold)).foregroundStyle(muted).lineLimit(2)
            } else {
                HStack(alignment: .firstTextBaseline, spacing: 3) {
                    Text("\(snap.limit)").font(.system(size: 34, weight: .heavy)).monospacedDigit().foregroundStyle(accent)
                    Text("mg").font(.system(size: 13, weight: .bold)).foregroundStyle(muted)
                }
                Text("Today's limit. Not logged yet.")
                    .font(.system(size: 11, weight: .semibold)).foregroundStyle(muted).lineLimit(2)
            }
        }
    }
}

struct StreakBlock: View {
    let snap: Snapshot
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Eyebrow(text: "Coffee free")
            HStack(alignment: .firstTextBaseline, spacing: 4) {
                Text("\(snap.streak)").font(.system(size: 34, weight: .heavy)).monospacedDigit()
                Text(snap.streak == 1 ? "day" : "days").font(.system(size: 13, weight: .bold)).foregroundStyle(muted)
            }
            Text(snap.streakNote ?? (snap.streak == 0 ? "Log a day without coffee to start." : "In a row, logged."))
                .font(.system(size: 11, weight: .semibold)).foregroundStyle(muted).lineLimit(2)
        }
    }
}

struct Message: View {
    let text: String
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Eyebrow(text: "Last Cup")
            Text(text).font(.system(size: 14, weight: .bold)).foregroundStyle(ink)
        }
    }
}

struct LastCupWidgetView: View {
    @Environment(\.widgetFamily) var family
    let entry: Entry

    var body: some View {
        Group {
            switch entry.snap.kind {
            case .noData: Message(text: "Open Last Cup to see today's limit.")
            case .noPlan: Message(text: "Set up your plan in Last Cup.")
            case .taper, .free:
                if family == .systemSmall {
                    if entry.snap.kind == .free { StreakBlock(snap: entry.snap) } else { TodayBlock(snap: entry.snap) }
                } else {
                    HStack(alignment: .top, spacing: 14) {
                        TodayBlock(snap: entry.snap).frame(maxWidth: .infinity, alignment: .leading)
                        Rectangle().fill(rule).frame(width: 1)
                        StreakBlock(snap: entry.snap).frame(maxWidth: .infinity, alignment: .leading)
                    }
                }
            }
        }
        .foregroundStyle(ink)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .containerBackground(.white, for: .widget)
    }
}

@main
struct LastCupWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "LastCupWidget", provider: Provider()) { entry in
            LastCupWidgetView(entry: entry)
        }
        .configurationDisplayName("Last Cup")
        .description("Today's caffeine against your limit, and your coffee-free streak.")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}
