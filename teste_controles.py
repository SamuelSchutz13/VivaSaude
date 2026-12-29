from unittest.mock import MagicMock, patch
import sys
import teste
qt = {k: MagicMock() for k in ("PySide6", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtSvg", "PySide6.QtWidgets")}
class Widget:
    setWindowTitle = setObjectName = resize = close = MagicMock()
    def findChildren(self, cls):
        return []
qt["PySide6.QtWidgets"].QWidget = Widget
with patch.dict(sys.modules, qt):
    import app
    app.QSettings.return_value.value.side_effect = lambda key, default, **kw: default
    app.QPushButton.side_effect = lambda text: MagicMock()
    w = app.Viva(teste.db)
    assert set(w.service_buttons) == {1, 2, 3}
    w.service_buttons[2].setText.assert_called_with("＋ Exames\n1 na fila")
    w.queue.addItem.assert_any_call("CAX01   ·   Senha anterior")
    assert w.theme is not w.audio
    w.theme.setText.assert_called_with("Modo escuro")
    w.audio.setText.assert_called_with("Som ligado")
    w.theme.setIcon.assert_called()
    w.audio.setIcon.assert_called()
    w.toggle_theme()
    w.settings.setValue.assert_called_with("escuro", True)
    app.QApplication.instance().setStyleSheet.assert_called_with(app.STYLE + app.DARK)
    w.theme.setIcon.assert_called()
    w.audio.setIcon.assert_called()
    w.toggle_theme()
    app.QApplication.instance().setStyleSheet.assert_called_with(app.STYLE)
    w.active = {1:("4321",1)}
    w.current.text.return_value = "4321"
    before = w.db.total_changes
    w.repeat_call()
    app.QApplication.beep.assert_called_once()
    w.toggle_sound()
    w.repeat_call()
    app.QApplication.beep.assert_called_once()
    assert before == w.db.total_changes
    print("OK")



