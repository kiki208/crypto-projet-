"""Reusable animation helpers for CryptVault Pro."""
from PySide6.QtCore import (
    QPropertyAnimation, QEasingCurve, QObject, Property,
    QParallelAnimationGroup, QSequentialAnimationGroup,
)
from PySide6.QtWidgets import QWidget, QGraphicsOpacityEffect


def fade_in(widget: QWidget, duration: int = 300) -> QPropertyAnimation:
    """Fade a widget from invisible to visible."""
    effect = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)
    anim = QPropertyAnimation(effect, b"opacity")
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    anim.start()
    return anim


def fade_out(widget: QWidget, duration: int = 300) -> QPropertyAnimation:
    """Fade a widget from visible to invisible."""
    effect = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)
    anim = QPropertyAnimation(effect, b"opacity")
    anim.setDuration(duration)
    anim.setStartValue(1.0)
    anim.setEndValue(0.0)
    anim.setEasingCurve(QEasingCurve.Type.InCubic)
    anim.start()
    return anim


def slide_width(widget: QWidget, start: int, end: int,
                duration: int = 300) -> QPropertyAnimation:
    """Animate a widget's maximum width (sidebar collapse/expand)."""
    anim = QPropertyAnimation(widget, b"maximumWidth")
    anim.setDuration(duration)
    anim.setStartValue(start)
    anim.setEndValue(end)
    anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
    anim.start()
    return anim


def slide_height(widget: QWidget, start: int, end: int,
                 duration: int = 300) -> QPropertyAnimation:
    """Animate a widget's maximum height (terminal collapse)."""
    anim = QPropertyAnimation(widget, b"maximumHeight")
    anim.setDuration(duration)
    anim.setStartValue(start)
    anim.setEndValue(end)
    anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
    anim.start()
    return anim
