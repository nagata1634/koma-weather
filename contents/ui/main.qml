// SPDX-FileCopyrightText: 2026 nagata1634
// SPDX-License-Identifier: MIT
// 天気の駒。大きさごとに主役が 1 つ: 最小=次の変化 / 横長=今日の流れ / 縦長=一週間 / 大=いまの天気 / 最大=全部
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PC
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import "code/core.js" as Core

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
    property string hereName: "" // 現在地の地名（取れなければ「現在地」）
    readonly property string placeName: useHere ? (hereName || i18n("現在地")) : Plasmoid.configuration.placeName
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
    // 現在地の地名を引く（位置が変わったときだけ）
    onCurrentChanged: {
        root.hereName = ""
        if (!current) return
        const program = Qt.resolvedUrl("../bin/cli.py").toString().replace("file://", "")
        namer.connectSource("python3 -B '" + program.replace(/'/g, "'\\''") + "' where " + quoted(JSON.stringify(current)))
    }
    P5Support.DataSource {
        id: namer
        engine: "executable"
        onNewData: (source, result) => {
            disconnectSource(source)
            try { const d = JSON.parse(result.stdout); if (d.name) root.hereName = d.name } catch (e) {}
        }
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
    toolTipSubText: data_ ? placeName + "\n" + data_.credit : ""

    fullRepresentation: Item {
        id: full
        Layout.preferredWidth: Kirigami.Units.gridUnit * 24
        Layout.preferredHeight: Kirigami.Units.gridUnit * 12
        readonly property bool isWide: width >= 330
        readonly property bool isHigh: height >= 180
        // 大きさは 7 種（core/grid.js の sizeName）。最小=今の気温 / 小=今と次の変化 / 中=流れ / 大・最大=全部 / 横長=今と流れ / 縦長=週
        readonly property string size: Core.sizeName(width, height)
        readonly property string mode: ({ tiny: "tiny", small: "change", medium: "flow", large: "all", huge: "all", wide: "wide", tall: "week" })[size]

        ColumnLayout {
            anchors.centerIn: parent
            width: parent.width - 16
            visible: !root.data_
            PC.Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            text: !root.placed ? (Plasmoid.configuration.useCurrent ? (root.lost ? i18n("現在地が分かりません。設定で地名を選ぶと、代わりに使います") : i18n("現在地を調べています")) : i18n("設定で場所を選んでください")) : root.problem || i18n("予報を読んでいます")
            }
            PC.Button {
                Layout.alignment: Qt.AlignHCenter
                visible: !root.placed && !(Plasmoid.configuration.useCurrent && !root.lost)
                icon.name: "configure"
                text: i18n("設定を開く")
                onClicked: Plasmoid.internalAction("configure").trigger()
            }
        }
        // 右上に場所の名前（現在地なら地名）
        RowLayout {
            id: where
            visible: !!root.data_ && root.placeName !== "" && full.mode !== "change" && full.mode !== "tiny"
            anchors { right: parent.right; top: parent.top; margins: Kirigami.Units.smallSpacing * 2 }
            width: Math.min(implicitWidth, parent.width * 0.6)
            spacing: 2
            Kirigami.Icon { source: root.useHere ? "mark-location" : "go-home"; Layout.preferredWidth: Kirigami.Units.iconSizes.small; Layout.preferredHeight: Kirigami.Units.iconSizes.small }
            PC.Label { Layout.fillWidth: true; text: root.placeName; textFormat: Text.PlainText; elide: Text.ElideRight; font.weight: Font.DemiBold; color: Kirigami.Theme.highlightColor }
        }
        Loader {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing * 2
            anchors.topMargin: Kirigami.Units.smallSpacing * 2 + (where.visible ? where.implicitHeight + Kirigami.Units.smallSpacing : 0)
            anchors.bottomMargin: (foot.visible ? foot.implicitHeight : 0) + Kirigami.Units.smallSpacing
            active: !!root.data_
            sourceComponent: ({ tiny: tinyView, change: changeView, flow: flowView, week: weekView, now: nowView, all: allView, wide: wideView })[full.mode]
        }
        PC.Label {
            id: foot
            visible: !!root.data_ && ((full.mode !== "change" && full.mode !== "tiny") || root.problem !== "")
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: Kirigami.Units.smallSpacing }
            horizontalAlignment: Text.AlignRight
            elide: Text.ElideRight
            font: Kirigami.Theme.smallFont
            opacity: 0.7
            color: root.problem ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
            text: root.problem || (root.placeName && !where.visible ? root.placeName + " ・ " : "") + (root.data_?.credit ?? "")
        }
    }

    // 最小: 絵と今の気温だけ
    Component {
        id: tinyView
        ColumnLayout {
            spacing: 0
            Kirigami.Icon { source: root.icon(root.data_.hours[0].kind, root.data_.hours[0].at); Layout.fillWidth: true; Layout.fillHeight: true }
            PC.Label { Layout.alignment: Qt.AlignHCenter; text: root.data_.hours[0].temp + "°"; font.pixelSize: 22; font.weight: Font.DemiBold }
        }
    }
    // 小: 今の天気と気温を大きく、その下に次の変化
    Component {
        id: changeView
        ColumnLayout {
            spacing: 0
            RowLayout {
                Layout.fillWidth: true; Layout.fillHeight: true
                Kirigami.Icon { source: root.icon(root.data_.hours[0].kind, root.data_.hours[0].at); Layout.fillHeight: true; Layout.preferredWidth: Kirigami.Units.iconSizes.huge; Layout.maximumHeight: Kirigami.Units.iconSizes.huge }
                PC.Label { Layout.fillWidth: true; text: root.data_.hours[0].temp + "°"; font.pixelSize: 40; minimumPixelSize: 18; fontSizeMode: Text.HorizontalFit; font.weight: Font.DemiBold }
            }
            PC.Label {
                Layout.fillWidth: true
                text: root.changeText()
                wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight
                font.weight: Font.DemiBold
            }
        }
    }
    Component { id: flowView; FlowGraph { weather: root } }
    // 横長: 左に今の天気、右に時間ごとの流れ
    Component {
        id: wideView
        RowLayout {
            spacing: Kirigami.Units.largeSpacing * 2
            NowView { weather: root; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1 }
            FlowGraph { weather: root; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 2 }
        }
    }
    Component { id: weekView; WeekList { weather: root } }
    Component {
        id: nowView
        ColumnLayout {
            spacing: Kirigami.Units.largeSpacing
            NowView { weather: root; Layout.fillWidth: true; Layout.fillHeight: true }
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
                NowView { weather: root; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1 }
                WeekList { weather: root; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1 }
            }
        }
    }
}
