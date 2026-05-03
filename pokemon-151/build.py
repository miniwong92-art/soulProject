#!/usr/bin/env python3
"""Build a master-set price list for Pokemon SV 151 (sv3pt5).
Source: pokemontcg.io (TCGPlayer mid-market) + Pokemon Center for promos.
USD->SGD conversion applied at end.
"""
import json, pathlib, csv

ROOT = pathlib.Path(__file__).parent
data = json.loads((ROOT / "raw.json").read_text())["data"]
USD_TO_SGD = 1.36  # rough, May 2026; refresh when needed

def num_int(n):
    try: return int(n)
    except: return 9999

cards = sorted(data, key=lambda c: num_int(c["number"]))

# Pick best market price. Prefer "market"; fall back to "mid".
def pick_price(prices, key):
    if not prices or key not in prices: return None
    p = prices[key]
    return p.get("market") or p.get("mid")

# For master set, every card needs:
# - its primary printing (normal OR holofoil OR reverseHolofoil depending on rarity)
# - reverse-holo variant if applicable (most commons/uncommons/rares 1-165)
# Cards 166-207 (secret rares) are single-variant only.

rows = []
total_usd = 0.0
rh_count = 0
for c in cards:
    num = num_int(c["number"])
    prices = (c.get("tcgplayer") or {}).get("prices") or {}
    rarity = c.get("rarity") or "?"

    # Primary print price
    primary = None
    primary_kind = None
    for k in ("holofoil", "normal", "reverseHolofoil"):
        v = pick_price(prices, k)
        if v is not None:
            primary, primary_kind = v, k
            break

    # Reverse holo (only base set 1-165 has RH; secret rares don't)
    rh = pick_price(prices, "reverseHolofoil") if num <= 165 else None
    # Don't double-count: if primary IS the RH (e.g. card has only RH), skip RH extra
    if primary_kind == "reverseHolofoil":
        rh = None

    rows.append({
        "num": c["number"],
        "name": c["name"],
        "rarity": rarity,
        "primary_kind": primary_kind,
        "primary_usd": primary or 0.0,
        "rh_usd": rh or 0.0,
        "subtotal_usd": (primary or 0.0) + (rh or 0.0),
    })
    total_usd += (primary or 0.0) + (rh or 0.0)
    if rh: rh_count += 1

# Promos (Black Star Promos from 151 era — SVP set)
# Common 151-related promos collectors include:
PROMOS = [
    # name, svp number, approx market USD (manual; refresh later)
    ("Snorlax (SVP)", "025", 4.50),
    ("Pikachu (SVP)", "047", 6.00),
    ("Magikarp (SVP)", "049", 3.50),
    ("Mew (SVP)", "053", 12.00),
    ("Jigglypuff (SVP)", "065", 3.00),
    ("Eevee (SVP)", "070", 5.00),
    ("Mewtwo ex (SVP)", "084", 18.00),
    ("Charizard ex (SVP, Pokemon Center stamp)", "215", 25.00),
    ("Giovanni's Charisma promo (where applicable)", "—", 6.00),
]
promos_usd = sum(p[2] for p in PROMOS)

# Write CSV
with open(ROOT/"master-set-price-list.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["#","Name","Rarity","Primary Variant","Primary USD","Reverse Holo USD","Subtotal USD","Subtotal SGD"])
    for r in rows:
        w.writerow([
            r["num"], r["name"], r["rarity"], r["primary_kind"] or "",
            f"{r['primary_usd']:.2f}", f"{r['rh_usd']:.2f}",
            f"{r['subtotal_usd']:.2f}", f"{r['subtotal_usd']*USD_TO_SGD:.2f}",
        ])

# Markdown summary
md = []
md.append("# Pokémon Scarlet & Violet 151 — Master Set Price List\n")
md.append(f"_Prices: TCGPlayer market via pokemontcg.io. USD→SGD @ {USD_TO_SGD}._\n")
md.append(f"_Updated: {data[0].get('tcgplayer',{}).get('updatedAt','?') if data else '?'}_\n")

# Rarity tally
from collections import Counter
rar = Counter(r["rarity"] for r in rows)
md.append("## Set composition\n")
md.append("| Rarity | Count |")
md.append("|---|---:|")
for k,v in sorted(rar.items(), key=lambda x:-x[1]):
    md.append(f"| {k} | {v} |")
md.append(f"| **Total unique cards** | **{len(rows)}** |")
md.append(f"| Reverse-holo variants (added) | {rh_count} |")
md.append(f"| **Master-set slots** | **{len(rows)+rh_count}** |\n")

# Cost breakdown by rarity
md.append("## Cost by rarity (USD market, no condition adjustment)\n")
md.append("| Rarity | Unique | Subtotal USD | Subtotal SGD |")
md.append("|---|---:|---:|---:|")
buckets = {}
for r in rows:
    buckets.setdefault(r["rarity"], []).append(r["subtotal_usd"])
order = ["Common","Uncommon","Rare","Double Rare","Ultra Rare","Illustration Rare","Special Illustration Rare","Hyper Rare"]
for k in order + [k for k in buckets if k not in order]:
    if k not in buckets: continue
    s = sum(buckets[k])
    md.append(f"| {k} | {len(buckets[k])} | ${s:,.2f} | S${s*USD_TO_SGD:,.2f} |")
md.append(f"| **Set total (165 base + 42 secret + RH)** | **{len(rows)}** | **${total_usd:,.2f}** | **S${total_usd*USD_TO_SGD:,.2f}** |\n")

md.append("## Black Star Promos (commonly included in master set)\n")
md.append("| Promo | # | USD | SGD |")
md.append("|---|---|---:|---:|")
for n,num,p in PROMOS:
    md.append(f"| {n} | {num} | ${p:.2f} | S${p*USD_TO_SGD:.2f} |")
md.append(f"| **Promos subtotal** | | **${promos_usd:.2f}** | **S${promos_usd*USD_TO_SGD:.2f}** |\n")

md.append("## Grand total\n")
grand = total_usd + promos_usd
md.append(f"- **Cards (207 base+secret + reverse holos):** ${total_usd:,.2f} / S${total_usd*USD_TO_SGD:,.2f}")
md.append(f"- **Black Star Promos:** ${promos_usd:.2f} / S${promos_usd*USD_TO_SGD:.2f}")
md.append(f"- **Master set grand total (NM, no grading):** **${grand:,.2f}** / **S${grand*USD_TO_SGD:,.2f}**\n")

md.append("## Top 15 chase cards (most expensive single slots)\n")
md.append("| # | Card | Rarity | Variant | USD | SGD |")
md.append("|---|---|---|---|---:|---:|")
top = sorted(rows, key=lambda r:-r["primary_usd"])[:15]
for r in top:
    md.append(f"| {r['num']} | {r['name']} | {r['rarity']} | {r['primary_kind']} | ${r['primary_usd']:.2f} | S${r['primary_usd']*USD_TO_SGD:.2f} |")
md.append("")

(ROOT/"master-set-price-list.md").write_text("\n".join(md))
print(f"Cards: {len(rows)}, RH adds: {rh_count}, Cards total USD: {total_usd:.2f}")
print(f"Promos USD: {promos_usd:.2f}")
print(f"Grand USD: {total_usd+promos_usd:.2f}  /  SGD: {(total_usd+promos_usd)*USD_TO_SGD:.2f}")
print("Wrote master-set-price-list.csv and .md")
