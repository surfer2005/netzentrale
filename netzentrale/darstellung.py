"""Darstellung hell / automatisch / dunkel — wie in der KAI-KI-App: drei Knöpfe unten in der Seitenleiste.

Anlass (Peter 2026-12-05): Schaltete der Rechner in den Nachtmodus (dunkles Erscheinungsbild), wurde die Netzentrale dunkel und
liess sich nicht mehr richtig bedienen — sie folgte dem System nur halb (eigener Stil mit palette()-Bezügen, unter Windows helle
Knöpfe auf dunkler Fläche). Jetzt zeichnet die Netzentrale beide Modi selbst: Fusion-Stil, eine vollständige Farbpalette je Modus
und EIN gemeinsames Stylesheet. „Automatisch“ folgt dem System und zeichnet beim Wechsel alles neu. Gemerkt je Benutzer.
"""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QObject, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QIcon, QPainter, QPalette, QPixmap

MODI = ("hell", "system", "dunkel")
NAME = {"hell": "Hell", "system": "Automatisch (wie das System)", "dunkel": "Dunkel"}
VORGABE = "system"
SCHLUESSEL = "darstellung"

FARBEN = {
    "hell": {
        "bg": "#F4F5F7", "leiste": "#ECEEF2", "flaeche": "#FFFFFF", "flaeche2": "#F0F2F5", "flaeche3": "#E2E6EC",
        "linie": "#D9DDE3", "linie_stark": "#BCC3CD", "text": "#1B2330", "leise": "#5A6472", "blass": "#8C95A1",
        "akzent": "#1F3F7A", "akzent_text": "#FFFFFF", "akzent_weich": "#DCE5F3",
        "banner_bg": "#ECEFF3", "banner_text": "#333A45", "banner_gruen_bg": "#E3F1E6", "banner_gruen_text": "#1D4D2A",
    },
    "dunkel": {
        "bg": "#14171C", "leiste": "#101317", "flaeche": "#1B1F26", "flaeche2": "#232832", "flaeche3": "#2D3440",
        "linie": "#2C323C", "linie_stark": "#3C4450", "text": "#E7EAEF", "leise": "#A7AFBA", "blass": "#6F7782",
        "akzent": "#7AA2E0", "akzent_text": "#0E1622", "akzent_weich": "#24344F",
        "banner_bg": "#232832", "banner_text": "#D5DAE1", "banner_gruen_bg": "#1C3324", "banner_gruen_text": "#A9DDB4",
    },
}

SYMBOLE = {
    "hell": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "system": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M12 4v13"/><path d="M8 21h8"/>',
    "dunkel": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
}


def system_dunkel() -> bool:
    try:
        return QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
    except Exception:  # noqa: BLE001 — ältere Qt-Fassung: hell
        return False


def symbol(modus: str, farbe: str, groesse: int = 16) -> QIcon:
    try:
        from PySide6.QtSvg import QSvgRenderer
    except ImportError:
        return QIcon()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{farbe}" stroke-width="1.7" '
           f'stroke-linecap="round" stroke-linejoin="round">{SYMBOLE[modus]}</svg>')
    r = QSvgRenderer(QByteArray(svg.encode()))
    pm = QPixmap(QSize(groesse * 2, groesse * 2)); pm.fill(Qt.transparent)
    p = QPainter(pm); r.render(p); p.end()
    pm.setDevicePixelRatio(2)
    return QIcon(pm)


def stylesheet(n: str) -> str:
    c = FARBEN[n]
    return f"""
    QWidget#seitenleiste {{ background: {c['leiste']}; border-right: 1px solid {c['linie']}; }}
    QListWidget#nav {{ border: none; background: transparent; font-size: 13px; padding-top: 6px; outline: none; }}
    QListWidget#nav::item {{ padding: 4px 12px; border-radius: 6px; margin: 1px 6px; color: {c['text']}; }}
    QListWidget#nav::item:disabled {{ color: {c['blass']}; }}
    QListWidget#nav::item:hover:!selected {{ background: {c['flaeche2']}; }}
    QListWidget#nav::item:selected {{ background: {c['akzent']}; color: {c['akzent_text']}; }}
    QTreeWidget, QTableWidget {{ font-size: 13px; }}
    QLabel#banner {{ padding: 6px 10px; border-radius: 6px; background: {c['banner_bg']}; color: {c['banner_text']}; }}
    QLabel#banner[art="vpn"] {{ background: {c['banner_gruen_bg']}; color: {c['banner_gruen_text']}; }}
    QWidget#modusleiste {{ background: {c['flaeche2']}; border: 1px solid {c['linie']}; border-radius: 14px; }}
    QToolButton[modus] {{ border: none; border-radius: 11px; padding: 3px; background: transparent; }}
    QToolButton[modus]:hover {{ background: {c['flaeche3']}; }}
    QToolButton[modus][an="true"] {{ background: {c['flaeche']}; border: 1px solid {c['linie_stark']}; }}
    """


def palette(n: str) -> QPalette:
    c = FARBEN[n]
    p = QPalette()
    for rolle, wert in ((QPalette.Window, c["bg"]), (QPalette.WindowText, c["text"]), (QPalette.Base, c["flaeche"]),
                        (QPalette.AlternateBase, c["flaeche2"]), (QPalette.Text, c["text"]), (QPalette.Button, c["flaeche2"]),
                        (QPalette.ButtonText, c["text"]), (QPalette.Highlight, c["akzent"]), (QPalette.HighlightedText, c["akzent_text"]),
                        (QPalette.PlaceholderText, c["blass"]), (QPalette.ToolTipBase, c["flaeche"]), (QPalette.ToolTipText, c["text"]),
                        (QPalette.Mid, c["linie_stark"]), (QPalette.Midlight, c["flaeche2"]), (QPalette.Light, c["flaeche"]),
                        (QPalette.Dark, c["linie_stark"]), (QPalette.Shadow, c["linie_stark"]), (QPalette.Link, c["akzent"]),
                        (QPalette.BrightText, "#c94040")):
        p.setColor(rolle, QColor(wert))
    for rolle in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        p.setColor(QPalette.Disabled, rolle, QColor(c["blass"]))
    return p


class Darstellung(QObject):
    """Hält den gewählten Modus, wendet ihn an und folgt im Modus „Automatisch“ dem System."""

    def __init__(self, app, zusatz_stil: str = "", modus: str = VORGABE):
        super().__init__(app)
        self.app, self.zusatz = app, zusatz_stil
        self.modus, self.name = VORGABE, "hell"
        self.geaendert = []            # Rückrufe nach jedem Anwenden (z. B. Symbole der Knöpfe neu färben)
        self._geplant = False
        try:
            app.styleHints().colorSchemeChanged.connect(self._system_gewechselt)
        except Exception:  # noqa: BLE001 — Qt < 6.5
            pass
        self.anwenden(modus)

    def anwenden(self, modus: str) -> str:
        self.modus = modus if modus in MODI else VORGABE
        hints = self.app.styleHints()
        try:                                       # eigene Vorgabe lösen, sonst liest „Automatisch“ nur sich selbst
            hints.unsetColorScheme()
        except Exception:  # noqa: BLE001 — Qt < 6.8
            pass
        self.name = self.modus if self.modus != "system" else ("dunkel" if system_dunkel() else "hell")
        if (self.app.style().objectName() or "").lower() != "fusion":
            self.app.setStyle("Fusion")             # zeichnet beide Modi vollständig nach der Palette, auf Mac und Windows gleich
        if self.modus != "system":
            try:                                   # Qt 6.8: auch Menüs und Systemdialoge passend
                hints.setColorScheme(Qt.ColorScheme.Dark if self.name == "dunkel" else Qt.ColorScheme.Light)
            except Exception:  # noqa: BLE001
                pass
        self.app.setPalette(palette(self.name))
        self.app.setStyleSheet(stylesheet(self.name) + self.zusatz)
        for f in list(self.geaendert):
            f()
        return self.name

    def farbe(self, schluessel: str) -> str:
        return FARBEN[self.name][schluessel]

    def _system_gewechselt(self, *_):
        if self.modus != "system" or self._geplant:
            return
        self._geplant = True                       # mehrere Meldungen beim Umschalten → EIN Neuzeichnen, wenn Qt fertig ist
        QTimer.singleShot(0, self._neu)

    def _neu(self):
        self._geplant = False
        if self.modus == "system":
            self.anwenden("system")
