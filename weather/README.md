# 天気の取得元

どれも**鍵・登録なし**で、同じ形（`common.py` の `result()`）を返します。1 つ取れなければ次を使います。条件は 2026-12-01 に各公式ページで確かめたものです。**変わることがあるので、使う前に見てください。**

| 名前 | 範囲 | 使う順 | 条件 |
|---|---|---|---|
| `jma` | 日本（142 区域） | 日本で先 | [公共データ利用規約](https://www.jma.go.jp/jma/kishou/info/coment.html)。出典と、加工したことを書く。公式の API ではない |
| `nws` | アメリカと属領 | アメリカで先 | [無料](https://www.weather.gov/documentation/services-web-api)。使いすぎると断られる |
| `bright-sky` | ドイツ周辺 | ドイツで先 | [Bright Sky](https://brightsky.dev/)。元は DWD の公開データ |
| `open-meteo` | 世界 | それ以外と、予備 | [非商用だけ](https://open-meteo.com/en/terms)、1 日 1 万回未満、CC BY 4.0 |
| `met-norway` | 世界 | 予備 | [連絡先の申告が必須](https://api.met.no/doc/TermsOfService)（`contact` を書いた人だけ）、CC BY 4.0 |

- 画面には `credit` と `credit_url` を必ず出してください（出典の表示）
- 外へ送る位置は約 1km に丸めます。取得は 30 分に 1 回くらいで十分です
- `met-norway` は、作り物のデータでしか試していません
- 鍵が要るもの（OpenWeather、WeatherAPI など）は、まだありません

足すには、`collect(place)` を持つファイルを 1 つ作り、`weather.py` の `ALL` に 1 行足します。
