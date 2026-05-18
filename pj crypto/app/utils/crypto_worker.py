"""Background worker for heavy crypto operations — keeps UI responsive."""
from PySide6.QtCore import QThread, Signal
from typing import Callable, Any


class CryptoWorker(QThread):
    """Run a blocking function in a background thread and emit the result.

    Usage::

        worker = CryptoWorker(heavy_function, arg1, arg2, kwarg=val)
        worker.finished_with_result.connect(on_done)
        worker.error_occurred.connect(on_error)
        worker.start()
    """

    finished_with_result = Signal(object)
    error_occurred = Signal(str)

    def __init__(self, fn: Callable, *args, **kwargs):
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def run(self) -> None:
        try:
            result = self._fn(*self._args, **self._kwargs)
            self.finished_with_result.emit(result)
        except Exception as exc:
            self.error_occurred.emit(str(exc))
