"""Ağ işlerini worker thread'de çalıştıran yardımcı.

const.md: UI thread'i bloke edilmez. İndirme kendi olay sözleşmesine sahip
(bkz. `downloader.py`); link çözme ve thumbnail indirme gibi "bir sonuç üret
ve bitir" tipindeki işler için bu genel yardımcı kullanılır.
"""

from __future__ import annotations

import queue
import threading
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Ok:
    """İş başarıyla bitti."""

    value: Any


@dataclass(frozen=True)
class Err:
    """İş hata verdi."""

    message: str


Result = Ok | Err


def run(
    fn: Callable[..., Any],
    events: "queue.Queue[Result]",
    *args: Any,
) -> threading.Thread:
    """`fn(*args)` çağrısını worker thread'de yapar, sonucu kuyruğa yazar.

    Kuyruğa her hâlükârda tek bir `Ok` veya `Err` düşer; çağıran sonucu
    beklerken asılı kalmaz.
    """

    def body() -> None:
        try:
            events.put(Ok(fn(*args)))
        except Exception as exc:
            events.put(Err(str(exc)))

    thread = threading.Thread(
        target=body, name=f"daklink-{getattr(fn, '__name__', 'task')}", daemon=True
    )
    thread.start()
    return thread
