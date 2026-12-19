// The first sign-in window. Keeper handles the files and starts other apps.
import QtQuick
import QtQuick.Window
import QtQuick.Dialogs
import org.slate.setup

import "words.js" as W

Window {
    id: window

    required property var keeper
    property string recoveryKey: ""
    property bool recoveryPending: recoveryKey !== ""
    property string errorKey: ""

    visibility: Window.FullScreen
    color: Theme.backgroundTop
    title: W.t(Theme.language, recoveryPending ? "heading" : "welcomeHeading")

    function finish() {
        if (keeper.markWelcomeDone())
            close()
        else
            errorKey = "welcomeSaveError"
    }

    RecoveryKeyPage {
        id: page
        anchors.fill: parent
        visible: window.recoveryPending
        key: window.recoveryKey

        onSaveWanted: save.open()
        onFinished: {
            if (window.keeper.markSaved()) {
                window.recoveryPending = false
                window.recoveryKey = ""
                window.errorKey = ""
            } else {
                window.errorKey = "welcomeSaveError"
            }
        }
        onPostponed: window.close()
    }

    WelcomePage {
        anchors.fill: parent
        visible: !window.recoveryPending
        onFinished: window.finish()
        onStepChanged: window.errorKey = ""
        onAppWanted: (app, args) => {
            window.errorKey = window.keeper.openApp(app, args) ? "" : "welcomeOpenError"
        }
        onLinkWanted: url => {
            window.errorKey = Qt.openUrlExternally(url) ? "" : "welcomeOpenError"
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 22
        visible: window.errorKey !== ""
        color: Theme.textPrimary
        font: Theme.body
        text: W.t(Theme.language, window.errorKey)
    }

    FileDialog {
        id: save
        title: W.t(page.lang, "save")
        fileMode: FileDialog.SaveFile
        currentFolder: window.keeper.documentsFolder()
        selectedFile: window.keeper.documentsFolder() + "/" + window.keeper.suggestedName()
        nameFilters: [W.t(page.lang, "fileKind")]
        defaultSuffix: "txt"
        onAccepted: {
            const saved = window.keeper.saveCopy(selectedFile, page.key, W.t(page.lang, "why"))
            window.errorKey = saved ? "" : "copySaveError"
        }
    }
}
