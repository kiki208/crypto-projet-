"""Custom QStackedWidget with smooth fade transitions."""
from PySide6.QtWidgets import QStackedWidget, QWidget
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, Qt
from PySide6.QtGui import QPainter, QPixmap

class FadeStackedWidget(QStackedWidget):
    """Stacked widget that fades between pages instead of instantly snapping."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._fade_alpha = 0
        self._is_animating = False
        self._next_index = 0
        self._pixmap_current = QPixmap()
        self._pixmap_next = QPixmap()

        self.fade_duration = 200
        self.fade_animation = QPropertyAnimation(self, b"fade_alpha")
        self.fade_animation.setDuration(self.fade_duration)
        self.fade_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_animation.valueChanged.connect(self.update)
        self.fade_animation.finished.connect(self._on_fade_finished)

    def get_fade_alpha(self) -> int:
        return self._fade_alpha

    def set_fade_alpha(self, alpha: int) -> None:
        self._fade_alpha = alpha
        self.update()

    # Qt property for animation
    from PySide6.QtCore import Property
    fade_alpha = Property(int, get_fade_alpha, set_fade_alpha)

    def setCurrentIndex(self, index: int) -> None:
        if index == self.currentIndex() or self._is_animating:
            return

        self._next_index = index
        self._is_animating = True

        # Grab current widget as pixmap
        current_widget = self.currentWidget()
        if current_widget:
            self._pixmap_current = current_widget.grab()
        else:
            self._pixmap_current = QPixmap(self.size())
            self._pixmap_current.fill(Qt.transparent)

        # We must change index to grab next widget properly
        super().setCurrentIndex(index)
        next_widget = self.widget(index)
        
        # Ensure layout updates before grabbing
        next_widget.setGeometry(0, 0, self.width(), self.height())
        self._pixmap_next = next_widget.grab()

        # Hide actual widgets during animation
        current_widget.hide()
        next_widget.hide()

        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(255)
        self.fade_animation.start()

    def setCurrentWidget(self, widget: QWidget) -> None:
        index = self.indexOf(widget)
        if index >= 0:
            self.setCurrentIndex(index)

    def _on_fade_finished(self) -> None:
        self._is_animating = False
        if self.currentWidget():
            self.currentWidget().show()

    def paintEvent(self, event) -> None:
        if not self._is_animating:
            super().paintEvent(event)
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Draw current (fading out)
        painter.setOpacity(1.0 - (self._fade_alpha / 255.0))
        painter.drawPixmap(0, 0, self._pixmap_current)

        # Draw next (fading in)
        painter.setOpacity(self._fade_alpha / 255.0)
        painter.drawPixmap(0, 0, self._pixmap_next)
        
        painter.end()
