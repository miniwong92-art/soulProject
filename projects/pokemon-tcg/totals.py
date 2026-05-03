#!/usr/bin/env python3
"""Quick spending summary for Ivan's Pokémon TCG hobby ledger."""
import csv, pathlib

ROOT = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(ROOT / "spending-ledger.csv")))

def s(rs): return sum(float(r["total_sgd"]) for r in rs)

inv = [r for r in rows if r["bucket"] == "investment"]
hob = [r for r in rows if r["bucket"] == "hobby"]

print("=" * 60)
print("Pokémon TCG spending ledger — summary")
print("=" * 60)
print(f"Investment (resaleable, sealed): S${s(inv):,.2f}")
for r in inv:
    print(f"  · {r['qty']}x {r['item']} ({r['state']}) — S${float(r['total_sgd']):,.2f}")
print()
print(f"Hobby (ripped / binder / sunk): S${s(hob):,.2f}")
for r in hob:
    print(f"  · {r['qty']}x {r['item']} ({r['state']}) — S${float(r['total_sgd']):,.2f}")
print()
print(f"TOTAL DEPLOYED: S${s(rows):,.2f}")
print(f"  investment-grade: S${s(inv):,.2f}  ({s(inv)/s(rows)*100:.0f}%)")
print(f"  hobby spend:      S${s(hob):,.2f}  ({s(hob)/s(rows)*100:.0f}%)")
print()
# Self-imposed cap reminder
CAP_TOTAL = 4500  # 2.1k current + ~2k planned for 30th anniv pickups
print(f"Self-imposed soft cap (incl. planned 30th anniv): ~S${CAP_TOTAL:,}")
print(f"Headroom remaining: S${CAP_TOTAL - s(rows):,.2f}")
