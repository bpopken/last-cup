import Foundation
import Capacitor
import WidgetKit

/// Hands the web app's daily summary to the Home Screen widget.
/// index.html calls window.Capacitor.Plugins.LastCupWidget.update({ json }) after each save (see widgetSync there).
/// The summary goes into the App Group's shared UserDefaults, which the widget extension reads.
@objc(LastCupWidgetPlugin)
public class LastCupWidgetPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "LastCupWidgetPlugin"
    public let jsName = "LastCupWidget"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "update", returnType: CAPPluginReturnPromise)
    ]

    /// Must match the App Groups entry in App.entitlements and LastCupWidget.entitlements,
    /// and LastCupShared.appGroup in the widget.
    static let appGroup = "group.com.bpopken.lastcup"
    static let key = "lastcup.widget"

    @objc func update(_ call: CAPPluginCall) {
        guard let json = call.getString("json") else {
            call.reject("Missing json")
            return
        }
        guard let shared = UserDefaults(suiteName: Self.appGroup) else {
            call.reject("App Group \(Self.appGroup) isn't set up for this app")
            return
        }
        shared.set(json, forKey: Self.key)
        WidgetCenter.shared.reloadAllTimelines()
        call.resolve()
    }
}

/// The app's web view controller, with Last Cup's own plugin registered before the page loads.
class LastCupViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(LastCupWidgetPlugin())
    }
}
