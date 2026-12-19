// Slate Setup: "Is this the right country or region?".
// The page itself is pages/Region.qml, made the first time this step comes on
// screen (components/LazyPage.qml says why).
import "components"

LazyPage {
    step: "region"
    source: "pages/Region.qml"
}
