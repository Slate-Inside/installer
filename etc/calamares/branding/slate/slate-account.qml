// Slate Setup: "Sign in with your Slate account" (hidden for now).
// The page itself is pages/Account.qml, made the first time this step comes on
// screen (components/LazyPage.qml says why).
import "components"

LazyPage {
    step: "account"
    source: "pages/Account.qml"
}
