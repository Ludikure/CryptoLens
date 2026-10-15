import SwiftUI

struct SentimentView: View {
    let info: CoinInfo
    let symbol: String

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label("Market Sentiment", systemImage: "gauge.medium")
                .font(.subheadline)
                .fontWeight(.semibold)
                .foregroundStyle(.secondary)

            LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 4), spacing: 8) {
                sentimentItem("24h", value: info.priceChangePercentage24h)
                sentimentItem("7d", value: info.priceChangePercentage7d)
                sentimentItem("14d", value: info.priceChangePercentage14d)
                sentimentItem("30d", value: info.priceChangePercentage30d)
            }

            Divider()

            HStack {
                VStack(alignment: .leading, spacing: 2) {
                    Text("ATH").font(.caption2).foregroundStyle(.tertiary)
                    Text(info.ath > 0 ? Formatters.formatPrice(info.ath) : "—")
                        .font(.caption).fontWeight(.medium)
                }
                Spacer()
                VStack(alignment: .center, spacing: 2) {
                    Text("ATH Dist").font(.caption2).foregroundStyle(.tertiary)
                    Text(Formatters.formatPercent(info.athChangePercentage))
                        .font(.caption).fontWeight(.medium).foregroundStyle(.red)
                }
                Spacer()
                VStack(alignment: .trailing, spacing: 2) {
                    Text("24h Range").font(.caption2).foregroundStyle(.tertiary)
                    Text(info.low24h > 0 && info.high24h > 0
                         ? "\(Formatters.formatPrice(info.low24h)) – \(Formatters.formatPrice(info.high24h))"
                         : "—")
                        .font(.caption).fontWeight(.medium)
                }
            }
        }
        .padding()
        .background(Color(.secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 12))
    }

    /// nil = the feed didn't carry it: "—", not a fake "+0.00%".
    private func sentimentItem(_ label: String, value: Double?) -> some View {
        VStack(spacing: 3) {
            Text(label)
                .font(.caption2)
                .foregroundStyle(.tertiary)
            Text(value.map { Formatters.formatPercent($0) } ?? "—")
                .font(.callout)
                .fontWeight(.semibold)
                .foregroundStyle(value.map { $0 >= 0 ? Color.green : Color.red } ?? Color.secondary)
        }
    }
}
