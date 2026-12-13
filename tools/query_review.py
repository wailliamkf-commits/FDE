"""Review one market-aware GSC export offline. Input and JSON output stay private."""
from __future__ import annotations

import csv
from datetime import date
from fractions import Fraction
import io
from itertools import groupby
import json
import re
import sys
from urllib.parse import urlsplit

COLUMNS = ("date", "country", "device", "query", "page", "clicks", "impressions", "position")
LIMIT = 16 * 1024 * 1024


def review(raw: bytes) -> dict:
    """One property and one Web filter set, previously aggregated per date and key."""
    if len(raw) > LIMIT:
        raise ValueError("Input exceeds 16 MiB")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(next(reader, [])) != COLUMNS:
        raise ValueError("Expected " + ",".join(COLUMNS))
    by_page = {}
    days = set()
    seen = set()
    for number, row in enumerate(reader, 2):
        if number > 100001:
            raise ValueError("Input exceeds 100000 rows")
        try:
            day, country, device, query, page, c, i, p = row
            if any(not s or s.strip() != s or not s.isprintable() for s in row):
                raise ValueError
            if day != date.fromisoformat(day).isoformat():
                raise ValueError
            if not re.fullmatch("[a-z]{3}", country) or device not in {"DESKTOP", "MOBILE", "TABLET"}:
                raise ValueError
            url = urlsplit(page)
            if (url.scheme not in {"http", "https"} or not url.hostname or url.username is not None
                    or any(ch.isspace() for ch in page) or "\\" in page
                    or url.port == 0 or url.netloc.endswith(":")):
                raise ValueError
            if not re.fullmatch(r"[0-9]{1,12}", c) or not re.fullmatch(r"[0-9]{1,12}", i):
                raise ValueError
            if not re.fullmatch(r"[0-9]{1,8}(\.[0-9]{1,16})?", p):
                raise ValueError
            clicks, impressions, position = int(c), int(i), Fraction(p)
            if impressions < 1 or position < 1:
                raise ValueError
        except ValueError:
            raise ValueError(f"Invalid field at record {number}") from None
        key = country, device, query, page
        if (day, key) in seen:
            raise ValueError(f"Duplicate day and key at record {number}")
        seen.add((day, key))
        days.add(day)
        values = by_page.setdefault(key, [0, 0, Fraction(0), 0, 0])
        values[0] += clicks
        values[1] += impressions
        values[2] += position * impressions
        values[3] += 1
        values[4] += clicks > impressions

    if not seen:
        raise ValueError("No observations")
    groups = []
    for dimensions, keys in groupby(sorted(by_page), key=lambda key: key[:3]):
        country, device, query = dimensions
        pages = []
        for key in keys:
            clicks, impressions, weighted, day_count, day_anomalies = by_page[key]
            position = weighted / impressions
            pages.append(dict(page=key[-1], observed_days=day_count,
                              clicks=clicks, impressions=impressions,
                              ctr=round(clicks / impressions, 8),
                              review_click_totals=bool(day_anomalies),
                              position=round(float(position), 4),
                              review_zero_clicks_4_to_20=clicks == 0 and 4 <= position <= 20))
        groups.append(dict(country=country, device=device, query=query,
                           review_multiple_pages=len(pages) > 1,
                           pages=sorted(pages, key=lambda item: -item["impressions"])))
    return dict(rows=len(seen), observed_days=len(days), first_day=min(days), last_day=max(days),
                scope="observed_page_rows_only", groups=groups)


def main() -> int:
    try:
        print(json.dumps(review(sys.stdin.buffer.read(LIMIT + 1)), ensure_ascii=False))
        return 0
    except (UnicodeError, csv.Error, ValueError) as exc:
        message = str(exc) if type(exc) is ValueError else "Invalid CSV or encoding"
        print(json.dumps({"error": message}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
