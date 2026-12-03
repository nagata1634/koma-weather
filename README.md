# Koma Weather

**Made for [koma](https://github.com/nagata1634/koma)** — a grid desktop for KDE Plasma 6 — and also works on its own
as an ordinary Plasma widget.

Weather whose main message changes with its size: the sky now in 1×1, hours ahead in 4×2, the week in 4×4. No key or account.

![Koma Weather](store/gallery.png)

Every size (columns × rows on the koma grid):

![Every size](store/sizes/sizes.png)

Sizes on the koma grid: 1×1, 2×2, 4×2, 4×4, 6×2, 2×4, 6×4 (columns × rows). On a normal desktop, resize it freely.

- Settings: pick a place by name, or use the current location.
- Sources, chosen by country (all free, no key): JMA in Japan, NWS in the USA, Bright Sky in Germany, Open-Meteo elsewhere. Terms and limits: [weather/README.md](weather/README.md).
- The position sent out is rounded to about 1 km. It refreshes about every 30 minutes. The source is always shown on the piece.

日本語は下にあります（[日本語](#日本語)）

## Install

KDE Store: right-click the desktop → Add or Manage Widgets… → Get New Widgets… → search “Koma Weather”.
Or download the `.plasmoid` from [Releases](../../releases): `kpackagetool6 -t Plasma/Applet -i koma-weather-1.0.plasmoid`.

## Develop

```sh
git clone https://github.com/nagata1634/koma ../koma   # once: koma's tools and grid math
./build.sh                      # refresh the copies (core.js, weather/ → contents/bin)
../koma/koma try .              # try it in a window
../koma/koma check .            # lint
../koma/koma pack . dist        # make the .plasmoid
```
Tests: `cd weather && python3 -B test_advice.py`. The rules every piece follows: [PIECES.md](https://github.com/nagata1634/koma/blob/main/PIECES.md).

License: MIT. A hobby project; replies may be slow.

---

## 日本語

# コマの天気

**[koma](https://github.com/nagata1634/koma)（KDE Plasma 6 のマス目のデスクトップ）のための駒**です。koma が無くても、普通の Plasma のウィジェットとして動きます。

大きさごとに主役が変わる天気。1×1 は今の空、4×2 はこの先の時間ごと、4×4 は 1 週間。鍵・登録なし。

koma のマス目での大きさ: 1×1, 2×2, 4×2, 4×4, 6×2, 2×4, 6×4（列×行）。普通のデスクトップでは自由な大きさで使えます。

![大きさごとの見え方](store/sizes/sizes.png)

- 設定: 場所を名前で選ぶか、現在地を使う
- 取得元は国ごと（どれも無料・鍵なし）: 日本は気象庁、アメリカは NWS、ドイツは Bright Sky、ほかは Open-Meteo。条件は [weather/README.md](weather/README.md)
- 外へ送る位置は約 1km に丸めます。取得は約 30 分ごと。出典は駒に必ず出します

入れ方: デスクトップを右クリック →「ウィジェットを追加・管理」→「新しいウィジェットを入手」で「Koma Weather」を探す。
[リリース](../../releases)の `.plasmoid` を `kpackagetool6 -t Plasma/Applet -i` で入れても同じです。

作る・試す: 隣に koma を置き（`git clone https://github.com/nagata1634/koma ../koma`）、`./build.sh` → `../koma/koma try .`。試験は `cd weather && python3 -B test_advice.py`。

許諾: MIT。個人の趣味なので、返事は遅いことがあります。
