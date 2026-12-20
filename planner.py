"""Allocate surplus lots against confirmed, dated demand."""
import argparse
import csv
from collections import defaultdict
from datetime import date, timedelta


def read(path, key, numbers, calendar):
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if None in row or not all(v and v.strip() for v in row.values()):
                raise ValueError(f"Malformed record in {path}")
            if row[key] in seen:
                raise ValueError(f"Duplicate {row[key]}")
            seen.add(row[key])
            for column in numbers:
                row[column] = int(row[column])
                if row[column] < 0:
                    raise ValueError(column)
            row[calendar] = date.fromisoformat(row[calendar])
            yield row


def plan(lots, orders, today, transit=1, buffer=1, freight=200):
    """Reserve home orders first. All prices are paise per unit."""
    if min(transit, buffer, freight) < 0:
        raise ValueError("Negative policy value")
    stock = sorted(lots, key=lambda x: (x['expiry'], x['lot']))
    queue = sorted(orders, key=lambda x: (x['due'], x['order']))
    if any(o['due'] < today for o in queue):
        raise ValueError("Resolve overdue orders before planning")
    left = {s['lot']: s['units'] for s in stock}
    need = {o['order']: o['units'] for o in queue}
    result = []
    for transfer in (False, True):
        for o in queue:
            for s in stock:
                if s['sku'] != o['sku'] or (s['site'] != o['site']) != transfer:
                    continue
                if o['due'] + timedelta(days=buffer) > s['expiry']:
                    continue
                if transfer and (today + timedelta(days=transit) > o['due']
                                 or s['cost'] <= freight):
                    continue
                qty = min(left[s['lot']], need[o['order']])
                if qty:
                    left[s['lot']] -= qty
                    need[o['order']] -= qty
                    result.append(('Move' if transfer else 'Local', s['lot'], o['order'],
                                   s['site'], o['site'], s['sku'], qty,
                                   qty * (s['cost'] - freight) if transfer else 0))
    for s in stock:
        if left[s['lot']]:
            status = 'Expired' if s['expiry'] < today else 'Unallocated'
            result.append((status, s['lot'], '', s['site'], '', s['sku'], left[s['lot']], 0))
    for o in queue:
        if need[o['order']]:
            result.append(('Short', '', o['order'], '', o['site'], o['sku'], need[o['order']], 0))
    return result


if __name__ == '__main__':
    from report import publish
    p = argparse.ArgumentParser()
    p.add_argument('lots')
    p.add_argument('orders')
    p.add_argument('--today', required=True, type=date.fromisoformat)
    for name, value in [('transit', 1), ('buffer', 1), ('freight', 200)]:
        p.add_argument('--' + name, type=int, default=value)
    a = p.parse_args()
    rows = plan(read(a.lots, 'lot', ['units', 'cost'], 'expiry'),
                read(a.orders, 'order', ['units'], 'due'), a.today,
                a.transit, a.buffer, a.freight)
    totals = defaultdict(int)
    for row in rows:
        totals[row[0]] += row[-2]
    publish('Stock transfer review', f'{a.today} / transit {a.transit}d / buffer {a.buffer}d / freight {a.freight} paise',
            ['Decision', 'Lot', 'Order', 'From', 'To', 'SKU', 'Units', 'Net paise'], rows,
            [('Move units', totals['Move']), ('Short units', totals['Short']),
             ('Net value proxy (INR)', f'{sum(r[-1] for r in rows)/100:,.2f}')])
