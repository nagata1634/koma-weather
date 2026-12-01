// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import org.kde.plasma.plasma5support as P5Support

KCM.SimpleKCM {
    id: page
    property alias cfg_useCurrent: useCurrent.checked
    property string cfg_placeName
    property string cfg_lat
    property string cfg_lon
    property string cfg_country
    property string cfg_tz
    property alias cfg_jma: jma.text
    property var found: []
    property string note: ""

    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (source, result) => {
            disconnectSource(source)
            try {
                const d = JSON.parse(result.stdout)
                page.found = d.places ?? []
                page.note = d.error ? i18n("探せませんでした") : page.found.length ? "" : i18n("見つかりません")
            } catch (e) { page.note = i18n("探せませんでした") }
        }
    }
    function search() {
        if (!name.text.trim()) return
        const program = Qt.resolvedUrl("../bin/cli.py").toString().replace("file://", "")
        const text = "'" + encodeURIComponent(name.text.trim()).replace(/'/g, "%27") + "'"
        runner.connectSource("python3 -B '" + program.replace(/'/g, "'\\''") + "' search " + text)
    }
    Kirigami.FormLayout {
        QQC2.CheckBox { id: useCurrent; text: i18n("現在地を使う（システムの位置情報。取れないときは下の場所）") }
        QQC2.Label { Kirigami.FormData.label: i18n("いまの場所:"); text: page.cfg_placeName || i18n("まだ選んでいません") }
        RowLayout {
            Kirigami.FormData.label: i18n("地名で探す:")
            QQC2.TextField { id: name; onAccepted: page.search() }
            QQC2.Button { text: i18n("探す"); onClicked: page.search() }
        }
        QQC2.Label { visible: page.note !== ""; text: page.note }
        Repeater {
            model: page.found
            QQC2.Button {
                required property var modelData
                text: [modelData.name, modelData.admin, modelData.country].filter(x => x).join("、")
                onClicked: {
                    page.cfg_placeName = modelData.name
                    page.cfg_lat = String(modelData.lat)
                    page.cfg_lon = String(modelData.lon)
                    page.cfg_country = modelData.country ?? ""
                    page.cfg_tz = modelData.tz ?? ""
                    page.found = []
                }
            }
        }
        QQC2.TextField { id: jma; Kirigami.FormData.label: i18n("気象庁の区域番号（日本・任意）:"); placeholderText: "130010" }
        QQC2.Label { text: i18n("位置は約 1km に丸めて、天気の取得元へ送ります。"); wrapMode: Text.Wrap; Layout.maximumWidth: 360 }
    }
}
