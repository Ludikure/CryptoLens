import SwiftUI

/// A single price level worth watching — the structured, chartable version of the levels the
/// analysis discusses in prose ("$60,658 resistance", "cascade toward $59,025"). Built entirely
/// on-device from the same indicator data the worker fed the prompt (S/R, VWAP, POC/value area,
/// structure swings) plus the trade setup, so the chart shows exactly what the text is talking about.
enum WatchLevelRole {
    case resistance, support, vwap, poc, valueArea, entry, stop, target

    var color: Color {
        switch self {
        case .resistance: return .red
        case .support:    return .green
        case .vwap:       return .purple
        case .poc:        return .orange
        case .valueArea:  return Color.orange.opacity(0.75)
        case .entry:      return .cyan
        case .stop:       return .red
        case .target:     return .green
        }
    }

    /// Setup levels (entry/stop/target) are drawn dashed to distinguish them from structural S/R.
    var isSetupLevel: Bool {
        switch self { case .entry, .stop, .target: return true; default: return false }
    }

    /// Merge priority when two levels land on top of each other (keep the more actionable one).
    var priority: Int {
        switch self {
        case .entry, .stop, .target: return 5
        case .vwap: return 4
        case .poc: return 3
        case .valueArea: return 2
        case .resistance, .support: return 1
        }
    }
}

enum LevelProximity { case inPlay, nearby, distant }

struct WatchLevel: Identifiable {
    let price: Double
    let role: WatchLevelRole
    let label: String
    let distanceATR: Double
    let proximity: LevelProximity
    let isAbove: Bool          // above the current price?
    // Stable identity (was `UUID()` regenerated every build → SwiftUI tore down + rebuilt every
    // line/label in the ForEach on each List recompute, breaking diffing/animation).
    var id: String { "\(role)-\(price)" }
}

enum WatchLevels {
    /// Assemble the near-price levels worth watching for this analysis, ranked and de-duplicated.
    /// Filters to within ~2.5×ATR of price (the "in play" band the prompt tags), merges levels
    /// closer than 0.2×ATR (keeping the higher-priority role), and caps the count to avoid clutter.
    ///
    /// The setup's entry/stop/targets are drawn only while the server still has that setup open.
    /// The analysis keeps its own frozen copy, so without this check a setup the server invalidated
    /// or resolved kept its lines on the chart for as long as the analysis stayed cached.
    @MainActor
    static func build(result: AnalysisResult, maxLevels: Int = 8) -> [WatchLevel] {
        let closed = result.tradeSetups.first.map {
            TrackedSetupsSnapshot.shared.isClosed($0, symbol: result.symbol)
        } ?? false
        return build(result: result, maxLevels: maxLevels, includeSetup: !closed)
    }

    /// The Chart tab's "Levels" chip. Off hides the structural context (S/R, swings, VWAP, volume
    /// profile) and keeps a live setup's entry/stop/targets, which are the trade itself.
    static func forChart(_ levels: [WatchLevel], showStructural: Bool) -> [WatchLevel] {
        showStructural ? levels : levels.filter { $0.role.isSetupLevel }
    }

    static func build(result: AnalysisResult, maxLevels: Int, includeSetup: Bool) -> [WatchLevel] {
        let price = result.daily.price
        // Belt-and-braces on the ATR fallback (2026-07-31). `??` only catches a NIL atr, never a
        // ZERO one — and the worker used to round every price-shaped value to 2dp, so on any
        // sub-dollar coin (ADA at $0.167 has an ATR near $0.003) it arrived as a hard 0.0. The guard
        // below then returned [], and the chart drew NO levels at all — not even the setup's own
        // entry/stop/targets, since this runs before they're added. The rounding is fixed worker-side
        // (`rPrice`), but treating 0 as "missing" here means a future upstream zero degrades to a
        // 1%-of-price estimate instead of silently emptying the chart.
        let reportedATR = result.tf2.atr?.atr ?? result.daily.atr?.atr ?? 0
        let atr = reportedATR > 0 ? reportedATR : (price * 0.01)
        guard price > 0, atr > 0 else { return [] }

        var raw: [(price: Double, role: WatchLevelRole, label: String)] = []

        // Support / resistance (daily + 4H).
        for r in result.daily.supportResistance.resistances { raw.append((r, .resistance, "Resistance")) }
        for s in result.daily.supportResistance.supports { raw.append((s, .support, "Support")) }
        for r in result.tf2.supportResistance.resistances { raw.append((r, .resistance, "Resistance")) }
        for s in result.tf2.supportResistance.supports { raw.append((s, .support, "Support")) }
        // VWAP (prefer 4H).
        if let v = (result.tf2.vwap ?? result.daily.vwap)?.vwap { raw.append((v, .vwap, "VWAP")) }
        // Volume profile.
        if let vp = result.tf2.volumeProfile ?? result.daily.volumeProfile {
            raw.append((vp.poc, .poc, "POC"))
            raw.append((vp.valueAreaHigh, .valueArea, "VAH"))
            raw.append((vp.valueAreaLow, .valueArea, "VAL"))
        }
        // Structure swing levels (recent).
        if let ms = result.tf2.marketStructure ?? result.daily.marketStructure {
            for h in ms.swingHighs.prefix(2) { raw.append((h, .resistance, "Swing high")) }
            for l in ms.swingLows.prefix(2) { raw.append((l, .support, "Swing low")) }
        }
        // Trade setup levels — always kept while the setup is live.
        if includeSetup, let setup = result.tradeSetups.first {
            raw.append((setup.entry, .entry, "Entry"))
            raw.append((setup.stopLoss, .stop, "Stop"))
            raw.append((setup.tp1, .target, "TP1"))
            if let tp2 = setup.tp2 { raw.append((tp2, .target, "TP2")) }
        }

        // Filter to the in-play band (keep all setup levels regardless of distance).
        let band = 2.5 * atr
        var kept = raw.filter { $0.role.isSetupLevel || abs($0.price - price) <= band }

        // Merge near-duplicates (within 0.2×ATR), keeping the higher-priority role.
        let mergeDist = 0.2 * atr
        kept.sort { $0.role.priority > $1.role.priority }
        var merged: [(price: Double, role: WatchLevelRole, label: String)] = []
        for lvl in kept {
            if merged.contains(where: { abs($0.price - lvl.price) < mergeDist }) { continue }
            merged.append(lvl)
        }

        // Map to WatchLevel + rank by closeness; cap the count. Setup levels (entry/stop/targets)
        // are ALWAYS kept — pre-2026-07-02 the closeness cap could evict a setup's own TP2 (the
        // farthest level at ~3 ATR) whenever 8+ structural levels sat closer, leaving the chart
        // showing a setup with no visible target. Only the STRUCTURAL remainder is capped.
        let levels = merged.map { lvl -> WatchLevel in
            let dATR = abs(lvl.price - price) / atr
            let prox: LevelProximity = dATR < 0.4 ? .inPlay : (dATR < 1.2 ? .nearby : .distant)
            return WatchLevel(price: lvl.price, role: lvl.role, label: lvl.label,
                              distanceATR: dATR, proximity: prox, isAbove: lvl.price >= price)
        }
        let setupLevels = levels.filter { $0.role.isSetupLevel }
        let structural = levels.filter { !$0.role.isSetupLevel }.sorted { $0.distanceATR < $1.distanceATR }
        let kept2 = setupLevels + Array(structural.prefix(max(0, maxLevels - setupLevels.count)))
        return kept2.sorted { $0.price > $1.price }
    }
}
