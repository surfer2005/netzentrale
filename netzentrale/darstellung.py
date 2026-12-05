"""Darstellung hell/dunkel — die Netzentrale bestimmt sie selbst, statt dem Nachtmodus des Rechners ungefragt zu folgen.

Anlass (Peter 2026-12-05): Schaltet der Rechner in den Nachtmodus (dunkles Erscheinungsbild), wurde die Netzentrale dunkel und
liess sich nicht mehr richtig bedienen. Qt baut beim Wechsel alle Seiten neu auf; Bezüge im Stil (palette(window)) blieben dabei
auf dem alten Stand, und unter Windows zeichnet der klassische Stil (windowsvista) helle Bedienelemente auf dunkler Fläche.

Regel: Vorgabe ist „Hell“ — dann bleibt die Netzentrale hell, auch wenn der Rechner dunkel wird. Unter Ansicht → Darstellung lässt
sich „Dunkel“ oder „Wie das System“ wählen (gemerkt je Benutzer). Bei „Wie das System“ wird beim Wechsel der Stil neu angewandt,
und unter Windows kommt für Dunkel der Fusion-Stil (der kann dunkel), damit nichts unlesbar wird.
"""
from __future__ import annotations

from PySide6.QtCore import QObject, Qt, QTimer
from PySide6.QtWidgets import QApplication

MODI = {"hell": "Hell", "dunkel": "Dunkel", "system": "Wie das System"}
VORGABE = "hell"
SCHLUESSEL = "darstellung"


def _schema(modus: str):
    return {"hell": Qt.ColorScheme.Light, "dunkel": Qt.ColorScheme.Dark}.get(modus)


class Darstellung(QObject):
    def __init__(self, app: QApplication, stil: str, modus: str = VORGABE):
        super().__init__(app)
        self.app, self.stil = app, stil
        self.modus = modus if modus in MODI else VORGABE
        self._windows_stil = app.style().name() if app.style() else ""
        self._geplant = False
        hints = app.styleHints()
        if hasattr(hints, "colorSchemeChanged"):
            hints.colorSchemeChanged.connect(self._system_gewechselt)
        self.anwenden(self.modus)

    def ist_dunkel(self) -> bool:
        hints = self.app.styleHints()
        return hasattr(hints, "colorScheme") and hints.colorScheme() == Qt.ColorScheme.Dark

    def anwenden(self, modus: str):
        self.modus = modus if modus in MODI else VORGABE
        hints = self.app.styleHints()
        schema = _schema(self.modus)
        if hasattr(hints, "setColorScheme"):          # Qt ab 6.8: gilt für die ganze App, macOS und Windows
            if schema is None:
                hints.unsetColorScheme()
            else:
                hints.setColorScheme(schema)
        self._neu_zeichnen()

    def _system_gewechselt(self, *_):
        # Mehrere Meldungen beim Umschalten zu EINEM Neuaufbau zusammenfassen — und erst, wenn Qt selbst fertig ist.
        if self._geplant:
            return
        self._geplant = True
        QTimer.singleShot(0, self._neu_zeichnen)

    def _neu_zeichnen(self):
        self._geplant = False
        import sys
        if sys.platform.startswith("win"):
            # windowsvista kennt kein Dunkel (helle Knöpfe auf dunkler Fläche) → dann Fusion, sonst der gewohnte Stil
            ziel = "Fusion" if self.ist_dunkel() else (self._windows_stil or "windowsvista")
            if (self.app.style().name() or "").lower() != ziel.lower():
                self.app.setStyle(ziel)
        self.app.setStyleSheet(self.stil)   # palette(…)-Bezüge im Stil auf den neuen Stand bringen
