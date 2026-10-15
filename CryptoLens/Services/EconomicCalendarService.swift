import Foundation

class EconomicCalendarService {
    private let session: URLSession
    private var cache: (events: [EconomicEvent], fetched: Date)?
    private var blsCache: (actuals: [String: String], fetched: Date)?

    init() {
        let config = URLSessionConfiguration.default
        config.timeoutIntervalForRequest = 10
        session = URLSession(configuration: config)
    }

    func fetchUpcomingEvents() async -> [EconomicEvent] {
        // 5-minute cache, but only 1 minute while a US release from today still lacks its
        // actual: the worker polls the publishers from the release minute (2026-10-15).
        if let cache = cache {
            let awaiting = cache.events.contains { $0.country == "USD" && $0.isRecentlyReleased && !$0.hasActual }
            if Date().timeIntervalSince(cache.fetched) < (awaiting ? 60 : 300) { return cache.events }
        }

        async let fairEconomy = fetchFairEconomy()
        async let blsActuals = fetchBLSActuals()

        var events = await fairEconomy
        let actuals = await blsActuals

        // Merge BLS actuals into released events that are missing actuals
        if !actuals.isEmpty {
            var etCal = Calendar(identifier: .gregorian)
            etCal.timeZone = TimeZone(identifier: "America/New_York")!
            let today = etCal.startOfDay(for: Date())
            // Sort keys longest first so "Core CPI m/m" matches before "CPI m/m"
            let sortedKeys = actuals.keys.sorted { $0.count > $1.count }
            events = events.map { event in
                guard !event.hasActual, event.country == "USD",
                      event.date < Date(),  // already released
                      event.date >= today    // released today
                else { return event }
                // The worker keys actuals by the exact calendar title, already checked to be the
                // month this release reports on. Substring is the fallback for older workers.
                let exact = actuals.first { $0.key.caseInsensitiveCompare(event.title) == .orderedSame }?.value
                guard let actual = exact ?? sortedKeys.first(where: { event.title.localizedCaseInsensitiveContains($0) }).flatMap({ actuals[$0] })
                else { return event }
                return EconomicEvent(
                    title: event.title, date: event.date, impact: event.impact,
                    country: event.country, forecast: event.forecast,
                    previous: event.previous, actual: actual
                )
            }
        }

        // Keep events released today or upcoming
        let relevant = events
            .filter { $0.isRecentlyReleased || $0.isUpcoming || $0.date.timeIntervalSinceNow > 0 }
            .sorted { $0.date < $1.date }


        // Only cache non-empty results to avoid poisoning from startup network failures
        if !relevant.isEmpty {
            cache = (relevant, Date())
        }
        return relevant
    }

    func highImpactRelevant() async -> [EconomicEvent] {
        let events = await fetchUpcomingEvents()
        return events.filter { $0.isHighImpact && ($0.isUpcoming || $0.isRecentlyReleased) }
    }

    // MARK: - FairEconomy

    private func fetchFairEconomy() async -> [EconomicEvent] {
        guard let url = URL(string: "https://nfs.faireconomy.media/ff_calendar_thisweek.json") else { return [] }
        do {
            let (data, response) = try await session.data(from: url)
            guard let http = response as? HTTPURLResponse, http.statusCode == 200 else { return [] }
            guard let array = try JSONSerialization.jsonObject(with: data) as? [[String: Any]] else { return [] }

            let dateFormatter = ISO8601DateFormatter()
            dateFormatter.formatOptions = [.withInternetDateTime]

            var events = [EconomicEvent]()
            for item in array {
                guard let title = item["title"] as? String,
                      let dateStr = item["date"] as? String,
                      let impact = item["impact"] as? String,
                      let country = item["country"] as? String
                else { continue }

                var date: Date?
                date = dateFormatter.date(from: dateStr)
                if date == nil {
                    let df = DateFormatter()
                    df.dateFormat = "yyyy-MM-dd'T'HH:mm:ssZ"
                    df.locale = Locale(identifier: "en_US_POSIX")
                    date = df.date(from: dateStr)
                }
                if date == nil {
                    let df = DateFormatter()
                    df.dateFormat = "MM-dd-yyyy HH:mm:ss"
                    df.locale = Locale(identifier: "en_US_POSIX")
                    df.timeZone = TimeZone(identifier: "America/New_York")
                    date = df.date(from: dateStr)
                }

                guard let eventDate = date else { continue }

                let forecast = item["forecast"] as? String
                let previous = item["previous"] as? String
                let actual = item["actual"] as? String

                events.append(EconomicEvent(
                    title: title, date: eventDate, impact: impact,
                    country: country, forecast: forecast, previous: previous, actual: actual
                ))
            }
            return events
        } catch is CancellationError {
            return []
        } catch let error as NSError where error.code == NSURLErrorCancelled {
            return []
        } catch {
            #if DEBUG
            print("[MarketScope] Economic calendar fetch failed: \(error)")
            #endif
            return []
        }
    }

    // MARK: - BLS Actuals

    private func fetchBLSActuals() async -> [String: String] {
        // Short cache: the worker answers from its own cache and decides when to hit the
        // publishers. An hour here used to hide a fresh release for up to an hour.
        if let cache = blsCache, Date().timeIntervalSince(cache.fetched) < 60 {
            return cache.actuals
        }

        guard let url = URL(string: "\(PushService.workerURL)/bls/actuals") else { return [:] }
        var request = URLRequest(url: url)
        request.setValue("marketscope-ios", forHTTPHeaderField: "X-App-ID")

        guard let (data, response) = try? await session.data(for: request),
              let http = response as? HTTPURLResponse,
              (200...299).contains(http.statusCode)
        else {
            #if DEBUG
            print("[MarketScope] BLS actuals: fetch failed")
            #endif
            return [:]
        }

        guard let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let actuals = json["actuals"] as? [String: String]
        else { return [:] }

        if !actuals.isEmpty {
            blsCache = (actuals, Date())
        }
        return actuals
    }
}
