import sys
from fila import ROOT, SERVICOS, nome_servico, iniciar, executar, sqlite3

sys.path.insert(0, str(ROOT / ".qt"))
from PySide6.QtCore import Qt, QTimer, QTime, QLockFile, QSettings, QSize, QByteArray
from PySide6.QtGui import QIcon, QPixmap, QShortcut, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QHBoxLayout, QVBoxLayout,
    QFrame, QListWidget, QMessageBox
)

STYLE = """
QWidget {font: 15px "Segoe UI"; color:#182650}
QWidget#home {background:#f2f6fb}
QFrame#card,QListWidget {background:white;border-radius:16px;border:1px solid #dfe7f2}
QFrame#banner,QWidget#display {background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #142952,stop:1 #3535a2);border-radius:18px}
QLabel {background:transparent;border:none}
QPushButton {background:#3838ad;color:white;font-weight:600;border:none;border-radius:10px;padding:12px}
QPushButton:hover {background:#5051d0}
QPushButton:pressed {background:#191966}
QPushButton:disabled {background:#edf1f8;color:#697897}
QPushButton#issue {background:#d5f6f2;color:#006963;text-align:center;padding:9px 7px}
QPushButton#issue:hover {background:#a6eee6}
QPushButton#finish {background:#007972}
QPushButton#finish:hover {background:#00978e}
QListWidget {padding:8px;outline:none}
QListWidget::item {padding:10px;border-bottom:1px solid #eef2fa}
QListWidget::item:selected {background:#e3ebff;color:#253974}
QPushButton:focus {outline:2px solid #08a99f}
QPushButton#secondary {background:#e3e9fc;color:#293a89}
QPushButton#secondary:hover {background:#ced8fc}
QPushButton#repeat {background:#bff7ef;color:#054d50}
QPushButton#repeat:hover {background:#94ede2}
"""

DARK = """
QWidget#home,QMessageBox {background:#0c1324}
QWidget {color:#edf2ff}
QFrame#card,QListWidget {background:#162238;border:1px solid #30415c}
QFrame#banner,QWidget#display {background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #101f38,stop:1 #272653)}
QPushButton {background:#564dcc}
QPushButton:hover {background:#675be3}
QPushButton:disabled {background:#24324a;color:#adbbd3}
QPushButton#issue {background:#103e44;color:#92f4e4}
QPushButton#issue:hover {background:#16555c}
QPushButton#secondary {background:#263655;color:#d2dcff}
QPushButton#secondary:hover {background:#334773}
QPushButton#finish {background:#11524f;color:#bcfff1}
QPushButton#finish:hover {background:#196760}
QPushButton#repeat {background:#273f59;color:#affff3;border:1px solid #528e9e}
QPushButton#repeat:hover {background:#345771}
QPushButton#issue {border:1px solid #21706c}
QListWidget::item:hover {background:#273857}
QToolTip {background:#20304c;color:#f1f5ff;border:1px solid #486189;padding:6px}
QListWidget::item {border-bottom:1px solid #2c3b55}
QListWidget::item:selected {background:#34487e;color:white}
QScrollBar:vertical {background:#162238;width:12px}
QScrollBar::handle:vertical {background:#60749b;border-radius:5px;min-height:24px}
"""

NIGHT_COLORS = {"#192950":"#eff4ff", "#262787":"#b2bcff", "#52658a":"#c0cde6",
                "#54668a":"#aabedb", "#00716b":"#73e3d1"}


def paint_label(widget, dark):
    size, color, weight = widget.style_spec
    if dark:
        color = NIGHT_COLORS.get(color, color)
    widget.setStyleSheet(f"font-size:{size}px;color:{color};font-weight:{weight}")


HELP = """F11 alterna a tela cheia. Esc fecha o painel.
"""


def box(parent, horizontal=False, margin=0, gap=12):
    layout = (QHBoxLayout if horizontal else QVBoxLayout)(parent)
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(gap)
    return layout


def label(layout, text="", size=15, color="#192950", weight=600):
    widget = QLabel(text)
    widget.style_spec = (size, color, weight)
    paint_label(widget, False)
    layout.addWidget(widget)
    return widget


def button(layout, text, action, kind=""):
    widget = QPushButton(text)
    widget.setObjectName(kind)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.clicked.connect(action)
    layout.addWidget(widget)
    return widget


def set_icon(control, name, dark, hint):
    speaker = '<path d="M3 9h4l5-4v14l-5-4H3z"/>'
    shapes = {
        "moon": '<path d="M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
        "sound": speaker + '<path d="M15 9q3 3 0 6m3-9q6 6 0 12"/>',
        "mute": speaker + '<path d="M16 10l5 5m0-5-5 5"/>',
    }
    color = "#99f6e4" if dark else "#303c99"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
           f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
           f'stroke-linejoin="round">{shapes[name]}</svg>')
    pixmap = QPixmap(44, 44)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    try:
        QSvgRenderer(QByteArray(svg.encode("utf-8"))).render(painter)
    finally:
        painter.end()
    control.setIcon(QIcon(pixmap))
    control.setIconSize(QSize(21, 21))
    control.setToolTip(hint)
    control.setAccessibleName(hint)


class Viva(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.settings = QSettings(str(ROOT / "preferencias.ini"), QSettings.Format.IniFormat)
        self.dark = self.settings.value("escuro", False, type=bool)
        self.sound = self.settings.value("som", True, type=bool)
        self.setWindowTitle("Viva Saúde  •  Central de atendimento")
        self.setObjectName("home")
        self.resize(1120, 740)
        main = box(self, margin=24, gap=14)
        head = box(None, True)
        main.addLayout(head)
        logo = label(head)
        logo.setPixmap(QPixmap(str(ROOT / "logo.png")).scaledToWidth(
            52, Qt.TransformationMode.SmoothTransformation))
        label(head, "Viva Saúde", 26, "#262787", 700)
        head.addStretch()
        self.clock = label(head, "", 18)
        self.theme = button(head, "", self.toggle_theme, "secondary")
        self.audio = button(head, "", self.toggle_sound, "secondary")
        panel = button(head, "Painel de espera  ↗", self.open_display)
        panel.setToolTip(HELP)

        self.display = QWidget()
        self.display.setObjectName("display")
        self.display.setWindowTitle("Viva Saúde  •  Painel de espera")
        self.display.resize(920, 560)
        tv = box(self.display, margin=40)
        tv.addStretch()
        for text, size, color in [("VIVA SAÚDE    /    CHAMADA", 24, "#69efe3"),
                                  ("", 98, "white"), ("", 46, "#69efe3"),
                                  ("", 22, "white")]:
            item = label(tv, text, size, color)
            item.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ticket, self.destination, self.others = [
            tv.itemAt(i).widget() for i in (2, 3, 4)]
        tv.addStretch()
        QShortcut("Esc", self.display, activated=self.display.close)
        QShortcut("F11", self.display, activated=self.toggle_screen)

        banner = QFrame()
        banner.setObjectName("banner")
        main.addWidget(banner)
        row = box(banner, True, 20)
        info = box(None, gap=4)
        row.addLayout(info)
        label(info, "CHAMADA ATUAL", 12, "#78f2e3")
        self.current = label(info, "", 29, "white")
        row.addStretch()
        self.count = label(row, "", 16, "white")
        self.repeat = button(row, "Repetir chamada", self.repeat_call, "repeat")

        body = box(None, True, gap=20)
        main.addLayout(body, 1)
        left, right = box(None), box(None)
        body.addLayout(left, 5)
        body.addLayout(right, 2)
        label(left, "Emitir senha", 20)
        services = box(None, True)
        left.addLayout(services)
        self.service_buttons = {}
        for n, service in enumerate(SERVICOS, 1):
            self.service_buttons[n] = button(services, "＋ " + service,
                   lambda checked=False, i=n: self.run("emitir", i), "issue")
        self.message = label(left, "Escolha o serviço para gerar uma senha.", 14, "#00716b")
        header = box(None, True)
        left.addLayout(header)
        label(header, "Guichês", 20)
        header.addStretch()
        self.call_next = button(header, "Chamar próxima senha", lambda: self.run("chamar", None))
        self.desks = {}
        for g in range(1, 4):
            card = QFrame()
            card.setObjectName("card")
            left.addWidget(card, 1)
            line = box(card, True, 14)
            label(line, f"Guichê {g:02}", 17)
            state = label(line, "", 15, "#52658a")
            line.addStretch()
            control = button(line, "", lambda checked=False, i=g: self.act(i))
            control.setMinimumWidth(155)
            self.desks[g] = state, control
        label(right, "Fila de espera", 20)
        self.upcoming = label(right, "", 15, "#00716b")
        self.queue = QListWidget()
        right.addWidget(self.queue, 1)
        label(right, "Ordem de chegada", 13, "#54668a")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(1000)
        self.apply_theme()
        self.tick()
        self.refresh()

    def apply_theme(self):
        QApplication.instance().setStyleSheet(STYLE + (DARK if self.dark else ""))
        for window in (self, self.display):
            for item in window.findChildren(QLabel):
                if hasattr(item, "style_spec"):
                    paint_label(item, self.dark)
        self.theme.setText("Modo claro" if self.dark else "Modo escuro")

        set_icon(self.theme, "sun" if self.dark else "moon", self.dark, self.theme.text())
        self.update_sound()

    def toggle_theme(self):
        self.dark = not self.dark
        self.settings.setValue("escuro", self.dark)
        self.apply_theme()

    def update_sound(self):
        self.audio.setText("Som ligado" if self.sound else "Som desligado")

        set_icon(self.audio, "sound" if self.sound else "mute", self.dark,
                 "Silenciar chamadas" if self.sound else "Ativar som das chamadas")

    def toggle_sound(self):
        self.sound = not self.sound
        self.settings.setValue("som", self.sound)
        self.update_sound()

    def announce(self):
        if self.sound:
            QApplication.beep()
        self.ticket.setStyleSheet("font-size:98px;font-weight:700;color:#69efe3")
        QTimer.singleShot(850, self.restore_ticket)

    def restore_ticket(self):
        paint_label(self.ticket, self.dark)

    def repeat_call(self):
        if self.active:
            self.announce()
            self.message.setText("Chamada repetida  •  " + self.current.text())

    def tick(self):
        self.clock.setText(QTime.currentTime().toString("HH:mm:ss") + "   ")

    def open_display(self):
        self.display.showNormal()
        self.display.raise_()
        self.display.activateWindow()

    def toggle_screen(self):
        if self.display.isFullScreen():
            self.display.showNormal()
        else:
            self.display.showFullScreen()

    def closeEvent(self, event):
        self.display.close()
        event.accept()

    def act(self, g):
        self.run("finalizar", g)

    def run(self, action, n):
        try:
            message = executar(self.db, action, n)
            self.refresh()
            if action == "chamar" and not message:
                self.announce()
                message = self.current.text()
            self.message.setText(message or f"Atendimento encerrado no guichê {n:02}.")
        except sqlite3.Error as err:
            QMessageBox.warning(self, "Erro na fila", str(err))

    def refresh(self):
        waiting = self.db.execute("SELECT codigo,setor FROM fila WHERE estado='espera' ORDER BY id").fetchall()
        self.active = {g: (i, s) for i, s, g in self.db.execute(
            "SELECT codigo,setor,guiche FROM fila WHERE estado='ativo' ORDER BY chamada DESC")}
        self.count.setText(f"{len(waiting)} na fila    •    {len(self.active)} em atendimento")
        self.call_next.setEnabled(bool(waiting) and len(self.active) < 3)
        self.call_next.setText("Guichês ocupados" if len(self.active) == 3 else "Chamar próxima senha")
        self.repeat.setVisible(bool(self.active))
        self.upcoming.setText(f"Próxima senha  •  {waiting[0][0]}" if waiting else "Sem senhas aguardando")
        for n, control in self.service_buttons.items():
            total = sum(1 for _, setor in waiting if setor == n)
            control.setText(f"＋ {nome_servico(n)}\n{total} na fila")
            control.setToolTip(f"Emitir senha para {nome_servico(n)}")
        self.queue.clear()
        for i, s in waiting:
            self.queue.addItem(f"{i}   ·   {nome_servico(s)}")
        if not waiting:
            self.queue.addItem("Aguardando emissão")
        calls = [f"{i}  →  Guichê {g:02}" for g, (i, _) in self.active.items()]
        self.current.setText(calls[0] if calls else "Aguarde a chamada")
        self.ticket.setText(next(iter(self.active.values()))[0] if calls else "Aguarde")
        self.destination.setText(f"Guichê {next(iter(self.active)):02}" if calls else "")
        self.others.setText("Em atendimento\n" + "       ".join(calls[1:]) if len(calls) > 1 else "")
        for g, (state, control) in self.desks.items():
            busy = g in self.active
            if busy:
                i, s = self.active[g]
                state.setText(f"{i}  ·  {nome_servico(s)}")
            else:
                state.setText("Disponível")
            control.setText("Finalizar" if busy else "Livre")
            control.setVisible(busy)
            control.setObjectName("finish" if busy else "")
            control.style().unpolish(control)
            control.style().polish(control)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    app.setWindowIcon(QIcon(str(ROOT / "logo.png")))
    lock = QLockFile(str(ROOT / "viva.lock"))
    if not lock.tryLock(0):
        QMessageBox.information(None, "Viva Saúde", "A central já está aberta ou a pasta está bloqueada.")
        sys.exit()
    db = sqlite3.connect(ROOT / "fila.db")
    iniciar(db)
    window = Viva(db)
    window.show()
    app.exec()
    db.close()
    lock.unlock()





