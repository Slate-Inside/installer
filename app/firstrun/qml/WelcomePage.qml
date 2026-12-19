import QtQuick
import org.slate.setup

import "words.js" as W

SetupFrame {
    id: page
    objectName: "welcomePage"

    property int step: 0
    readonly property var steps: [
        { name: "welcome", picture: "desktop" },
        { name: "drivers", picture: "disk", route: "update/drivers" },
        { name: "updates", picture: "install", route: "update" },
        { name: "apps", picture: "apps", app: "slate-store" },
        { name: "account", picture: "account", route: "accounts/slate-account" },
        { name: "look", picture: "look", route: "personalization/themes" },
        { name: "help", picture: "done" }
    ]
    readonly property var current: steps[step]
    readonly property bool last: step === steps.length - 1

    signal appWanted(string app, var args)
    signal linkWanted(url url)
    signal finished()

    illustration: current.picture

    Column {
        width: page.pagePane.width
        spacing: 16

        Text {
            objectName: "welcomeTitle"
            width: parent.width
            wrapMode: Text.WordWrap
            color: Theme.textPrimary
            font: Theme.titleFor(page.width)
            text: W.t(Theme.language, page.current.name + "Heading")
        }

        Text {
            width: parent.width
            wrapMode: Text.WordWrap
            color: Theme.textSecondary
            font: Theme.body
            lineHeight: 1.35
            text: W.t(Theme.language, page.current.name + "Body")
        }

        SubtleButton {
            objectName: "openButton"
            visible: !!(page.current.route || page.current.app)
            text: W.t(Theme.language, page.current.app ? "openStore" : "openSettings")
            onClicked: page.appWanted(page.current.app || "slate-settings",
                                      page.current.route ? [page.current.route] : [])
        }

        Repeater {
            model: page.last ? [
                { label: "helpDiscord", url: "https://www.slateos.invalid/discord" },
                { label: "helpWebsite", url: "https://slateos.invalid" },
                { label: "helpHandbook", url: "https://github.com/Slate-Inside/handbook" }
            ] : []

            LinkButton {
                text: W.t(Theme.language, modelData.label)
                onClicked: page.linkWanted(modelData.url)
            }
        }
    }

    Flow {
        anchors { left: page.pagePane.left; right: page.pagePane.right; bottom: page.pagePane.bottom }
        spacing: 8

        SubtleButton {
            objectName: "backButton"
            visible: page.step > 0
            text: W.t(Theme.language, "welcomeBack")
            onClicked: page.step--
        }
        SubtleButton {
            objectName: "skipAllButton"
            text: W.t(Theme.language, "welcomeSkipAll")
            onClicked: page.finished()
        }
        SubtleButton {
            objectName: "skipButton"
            visible: !page.last
            text: W.t(Theme.language, "welcomeSkip")
            onClicked: page.step++
        }
        PrimaryButton {
            objectName: "nextButton"
            text: W.t(Theme.language, page.last ? "welcomeFinish" : "welcomeNext")
            onClicked: {
                if (page.last)
                    page.finished()
                else
                    page.step++
            }
        }
    }
}
