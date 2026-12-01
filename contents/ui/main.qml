// SPDX-FileCopyrightText: 2026 nagata1634
// SPDX-License-Identifier: MIT
// 天気の駒。大きさごとに主役が 1 つ: 最小=次の変化 / 横長=今日の流れ / 縦長=一週間 / 大=今日の判断 / 最大=全部
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PC
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    property var data_: null
    property string problem: ""
    readonly property bool fixed: Plasmoid.configuration.lat !== "" && Plasmoid.configuration.lon !== ""
    property var current: null // 現在地 {lat, lon}。保存しない
    property bool lost: false  // 現在地が取れなかった
    readonly property bool useHere: Plasmoid.configuration.useCurrent && current !== null
    readonly property bool placed: useHere || (fixed && (!Plasmoid.configuration.useCurrent || lost))
    readonly property string placeName: useHere ? i18n("現在地") : Plasmoid.configuration.placeName
    readonly property var place: {
        if (useHere) return { lat: current.lat, lon: current.lon }
        const c = Plasmoid.configuration, p = { lat: Number(c.lat), lon: Number(c.lon) }
        if (/^[A-Z]{2}$/.test(c.country)) p.country = c.country
        if (/^\d{6}$/.test(c.jma)) p.jma = c.jma
        if (c.tz) p.tz = c.tz
        return p
    }
    onPlaceChanged: refresh()
    onPlacedChanged: refresh()
    Loader {
        id: hereLoader
        active: Plasmoid.configuration.useCurrent
        source: active ? "Here.qml" : ""
        onActiveChanged: { root.current = null; root.lost = false }
        onStatusChanged: if (status === Loader.Error) root.lost = true
        Connections {
            target: hereLoader.item
            ignoreUnknownSignals: true
            function onFound(lat, lon) {
                root.lost = false
                if (!root.current || root.current.lat !== lat || root.current.lon !== lon) root.current = { lat: lat, lon: lon }
            }
            function onFailed() { if (!root.current) root.lost = true }
        }
    }

    // 引数は encodeURIComponent して、シェルの特別な文字を残さない
    function quoted(text) { return "'" + encodeURIComponent(text).replace(/'/g, "%27") + "'" }
    function refresh() {
        if (!placed) return
        const program = Qt.resolvedUrl("../bin/cli.py").toString().replace("file://", "")
        runner.connectSource("python3 -B '" + program.replace(/'/g, "'\\''") + "' get " + quoted(JSON.stringify(place)))
    }
    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (source, result) => {
            disconnectSource(source)
            try {
                const d = JSON.parse(result.stdout)
                if (d.error) throw new Error(d.error)
                root.data_ = d
                root.problem = d.stale ? i18n("%1分前の予報です", d.stale) : ""
            } catch (e) {
                root.problem = i18n("予報を取れませんでした")
            }
        }
    }
    Timer { interval: 30 * 60 * 1000; running: true; repeat: true; onTriggered: root.refresh() }
    Component.onCompleted: refresh()

    // ---- 言葉 ----
    function word(kind) { return ({ s: i18n("晴れ"), p: i18n("晴れとくもり"), c: i18n("くもり"), r: i18n("雨"), w: i18n("雪") })[kind] ?? "" }
    function icon(kind, at) {
        const hour = at ? Number(String(at).slice(11, 13)) : 12
        const night = hour < 6 || hour >= 18 ? "-night" : ""
        return ({ s: "weather-clear" + night, p: "weather-few-clouds" + night, c: "weather-clouds" + night, r: "weather-showers", w: "weather-snow" })[kind] ?? "weather-none-available"
    }
    function clock(at) { return String(at).slice(11, 13) + i18n("時") }
    function when(at) {
        const day = String(at).slice(0, 10), today = data_?.hours[0].at.slice(0, 10)
        return (day === today ? "" : i18n("明日") + " ") + clock(at)
    }
    function changeText() {
        const c = data_?.change
        return c ? i18n("%1ごろ %2", when(c.at), word(c.to)) : i18n("しばらく %1", word(data_?.hours[0].kind))
    }
    function weekday(date) {
        const d = new Date(Number(date.slice(0, 4)), Number(date.slice(5, 7)) - 1, Number(date.slice(8, 10)))
        return Qt.locale().dayName(d.getDay(), Locale.ShortFormat)
    }
    function adviceRows() {
        const a = data_?.advice
        if (!a) return []
        const day = a.laundry_day === "tomorrow" ? i18n("明日") + " " : ""
        return [
            { icon: "weather-showers", name: i18n("傘"), text: ({ yes: i18n("持つ"), maybe: i18n("折りたたみ"), no: i18n("いらない") })[a.umbrella], note: a.pop === null ? "" : a.pop + "%" },
            { icon: "applications-graphics", name: i18n("服装"), text: ({ heavy: i18n("厚手のコート"), coat: i18n("コート"), jacket: i18n("上着"), long: i18n("長そで"), short: i18n("半そで") })[a.wear], note: a.low === null ? "" : i18n("最低 %1°", a.low) },
            { icon: "weather-clear", name: i18n("洗濯"), text: ({ out: day + i18n("外に干せる"), maybe: day + i18n("短い時間なら外"), in: day + i18n("部屋干し") })[a.laundry], note: "" },
        ].filter(r => r.text)
    }

    toolTipSubText: data_ ? placeName + "\n" + data_.credit : ""

    fullRepresentation: Item {
        id: full
        Layout.preferredWidth: Kirigami.Units.gridUnit * 24
        Layout.preferredHeight: Kirigami.Units.gridUnit * 12
        readonly property bool isWide: width >= 330
        readonly property bool isHigh: height >= 180
        readonly property string mode: !isHigh && !isWide ? "change" : !isHigh || (isWide && height < 300) ? "flow" : !isWide ? "week" : width >= 600 ? "all" : "advice"

        PC.Label {
            anchors.centerIn: parent
            width: parent.width - 16
            visible: !root.data_
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            text: !root.placed ? (Plasmoid.configuration.useCurrent ? (root.lost ? i18n("現在地が分かりません。設定で地名を選ぶと、代わりに使います") : i18n("現在地を調べています")) : i18n("設定で場所を選んでください")) : root.problem || i18n("予報を読んでいます")
        }
        Loader {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing * 2
            anchors.bottomMargin: (foot.visible ? foot.implicitHeight : 0) + Kirigami.Units.smallSpacing
            active: !!root.data_
            sourceComponent: ({ change: changeView, flow: flowView, week: weekView, advice: adviceView, all: allView })[full.mode]
        }
        PC.Label {
            id: foot
            visible: !!root.data_ && (full.mode !== "change" || root.problem !== "")
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: Kirigami.Units.smallSpacing }
            horizontalAlignment: Text.AlignRight
            elide: Text.ElideRight
            font: Kirigami.Theme.smallFont
            opacity: 0.7
            color: root.problem ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
            text: root.problem || (root.placeName ? root.placeName + " ・ " : "") + (root.data_?.credit ?? "")
        }
    }

    Component {
        id: changeView
        RowLayout {
            Kirigami.Icon {
                source: root.icon(root.data_.change ? root.data_.change.to : root.data_.hours[0].kind, root.data_.change?.at ?? root.data_.hours[0].at)
                Layout.fillHeight: true
                Layout.preferredWidth: Math.min(height, parent.width * 0.4)
            }
            ColumnLayout {
                spacing: 0
                PC.Label {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    text: root.changeText()
                    font.weight: Font.DemiBold
                    font.pixelSize: 22; minimumPixelSize: 11; fontSizeMode: Text.Fit
                    wrapMode: Text.Wrap; verticalAlignment: Text.AlignVCenter
                }
                PC.Label { text: i18n("いま %1°", root.data_.hours[0].temp); opacity: 0.8 }
            }
        }
    }
    Component { id: flowView; FlowGraph { weather: root } }
    Component { id: weekView; WeekList { weather: root } }
    Component {
        id: adviceView
        ColumnLayout {
            spacing: Kirigami.Units.largeSpacing
            AdviceList { weather: root; Layout.fillWidth: true; Layout.fillHeight: true }
            FlowGraph { weather: root; Layout.fillWidth: true; Layout.preferredHeight: parent.height * 0.38; compact: true }
        }
    }
    Component {
        id: allView
        ColumnLayout {
            spacing: Kirigami.Units.largeSpacing
            PC.Label { text: root.changeText(); font.pixelSize: 24; font.weight: Font.DemiBold; elide: Text.ElideRight; Layout.fillWidth: true }
            FlowGraph { weather: root; Layout.fillWidth: true; Layout.preferredHeight: parent.height * 0.36 }
            RowLayout {
                spacing: Kirigami.Units.largeSpacing * 2
                AdviceList { weather: root; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1 }
                WeekList { weather: root; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1 }
            }
        }
    }
}
