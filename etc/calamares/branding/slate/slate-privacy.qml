// Slate Setup: "Choose privacy settings for your device".
// The page itself is pages/Privacy.qml, made the first time this step comes on
// screen (components/LazyPage.qml says why).
import "components"

LazyPage {
    step: "privacy"
    source: "pages/Privacy.qml"
}
