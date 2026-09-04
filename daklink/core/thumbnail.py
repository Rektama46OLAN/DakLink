"""Video önizleme görselini indirir.

Ağ işi olduğu için UI thread'inden çağrılmaz; `tasks.run` ile sarılır.
Görseli çözmek Pillow'un işi ve o UI katmanına ait — burada yalnızca ham
baytlar döner, böylece bu modül de Tk/PIL bilmez.
"""

from __future__ import annotations

import urllib.request

from daklink.core import net

TIMEOUT = 10
MAX_BYTES = 8 * 1024 * 1024


def fetch(url: str) -> bytes:
    """Görseli indirip baytlarını döndürür."""
    net.setup()
    request = urllib.request.Request(url, headers={"User-Agent": "DakLink"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read(MAX_BYTES)
