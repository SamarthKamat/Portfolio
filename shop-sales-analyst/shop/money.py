"""Rupee formatting with Indian digit grouping."""


def inr(value) -> str:
    """1234567 -> ₹12,34,567"""
    n = int(round(abs(value)))
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while head:
            parts.insert(0, head[-2:])
            head = head[:-2]
        s = ",".join(parts) + "," + tail
    return ("-" if value < 0 and n else "") + "₹" + s


def inr_short(value) -> str:
    """1234567 -> ₹12.3L (K = thousand, L = lakh, Cr = crore)"""
    a = abs(value)
    sign = "-" if value < 0 and round(a) else ""
    for limit, size, unit in ((9_995_000, 1e7, "Cr"), (99_950, 1e5, "L"), (1_000, 1e3, "K")):
        if a >= limit:
            return f"{sign}₹{a / size:.1f}".removesuffix(".0") + unit
    return f"{sign}₹{a:.0f}"
