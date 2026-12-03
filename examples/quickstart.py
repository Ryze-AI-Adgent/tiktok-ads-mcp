from datetime import date, timedelta
from argparse import ArgumentParser
import csv
from pathlib import Path


def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path.name}: missing columns or duplicate headers")
        missing = sorted(set(required) - set(reader.fieldnames))
        if missing:
            raise ValueError(f"{path.name}: missing columns: {', '.join(missing)}")
        rows = list(reader)
        if not rows:
            raise ValueError(f"{path.name}: no data rows")
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f"{path.name}: rows must have the same columns as the header")
        return rows


def count(value):
    number = int(value)
    if number < 0:
        raise ValueError("counts must be nonnegative")
    return number


BROWSER = "Browser events (Pixel)"
SERVER = "Server events (Events API)"
TOTAL = "Total events received"


def daily(rows):
    by_day = {}
    for row in rows:
        day = date.fromisoformat(row["Date"])
        if day in by_day:
            raise ValueError(f"{day}: duplicate daily row")
        by_day[day] = row
    return by_day


def window(days, events, orders):
    matched = browser = server = total_orders = incomplete = 0
    for day in days:
        event_row = events.get(day, {})
        order_row = orders.get(day, {})
        cells = [event_row.get(key, "").strip() for key in (BROWSER, SERVER, TOTAL)]
        order_count = order_row.get("Orders", "").strip()
        if not all(cells) or not order_count:
            incomplete += 1
            continue
        browser_count, server_count, receipts = map(count, cells)
        if browser_count + server_count != receipts:
            raise ValueError(f"{day}: browser and server counts do not match raw total receipts")
        matched += 1
        browser += browser_count
        server += server_count
        total_orders += count(order_count)
    ratio = f"{(browser + server) / total_orders:.2f}" if total_orders else "n/a"
    return (
        f"{days[0]} to {days[-1]} | {matched} matched days | {browser} browser | "
        f"{server} server | {total_orders} orders | {ratio} receipts/order | {incomplete} incomplete"
    )


def compare(events_path, orders_path, split):
    event_rows = read_rows(events_path, ("Date", "Event", BROWSER, SERVER, TOTAL))
    events = daily(row for row in event_rows if row["Event"].strip().casefold() == "purchase")
    if not events:
        raise ValueError("no Purchase rows in events export")
    orders = daily(read_rows(orders_path, ("Date", "Orders")))
    first, last = min(events.keys() | orders.keys()), max(events.keys() | orders.keys())
    if not first < split <= last:
        raise ValueError("split must create two nonempty periods within the input dates")
    days = [first + timedelta(days=index) for index in range((last - first).days + 1)]
    return [
        window([day for day in days if day < split], events, orders),
        window([day for day in days if day >= split], events, orders),
        "Use Test Events to verify event IDs and deduplication; compare Ads Manager attribution separately.",
    ]


if __name__ == "__main__":
    parser = ArgumentParser(description="Reconcile daily TikTok browser/server purchase receipts with shop orders.")
    parser.add_argument("events", type=Path)
    parser.add_argument("orders", type=Path)
    parser.add_argument("--split", required=True, type=date.fromisoformat, help="first day of the second window")
    args = parser.parse_args()
    try:
        print("\n".join(compare(args.events, args.orders, args.split)))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"{error}\n")
