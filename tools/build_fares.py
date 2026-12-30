#!/usr/bin/env python3
"""
build_fares.py — 由運輸署「公共運輸路線及車費」資料集抽出精簡車費/行車時間 JSON。

來源: https://static.data.gov.hk/td/routes-fares-geojson/JSON_BUS.json (約 77MB GeoJSON)
輸出: ../fares.json
格式: { "COMPANY|ROUTE|起點正規名|終點正規名": [fullFare, journeyTime], ... }
  - COMPANY 用運輸署 companyCode (KMB / CTB / KMB+CTB / LWB / LWB+CTB / LRTFeeder / NLB / DB / PI / XB)
  - 起終點名會正規化 (去「巴士總站/總站」尾、空白)，app 端用同一正規化查表，並會正反方向都試。
  - 每個 (company, route, routeSeq) 優先取 serviceMode=R + specialType=0 嗰行，冇先退而求其次。
  - 正反兩個方向都會出 key (運輸署 routeSeq 1/2 係兩個方向，locStart/locEnd 名不變，
    所以用 routeSeq 較細嗰組做 start->end、另一組做 end->start；若兩組車費唔同會各自入返對應方向)。
用法: python3 build_fares.py [JSON_BUS.json 路徑] [輸出路徑]
"""
import json, sys, re, collections

SRC = sys.argv[1] if len(sys.argv) > 1 else "JSON_BUS.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "fares.json"

def norm(name):
    s = str(name or "").strip()
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"(巴士總站|總站)$", "", s)
    return s

d = json.load(open(SRC, encoding="utf-8-sig"))
feats = d["features"]

# group: (co, route, routeSeq) -> best record
best = {}
for f in feats:
    p = f["properties"]
    key = (p["companyCode"], str(p["routeNameC"]).strip(), int(p["routeSeq"]))
    rank = (0 if p.get("serviceMode") == "R" else 1, int(p.get("specialType") or 0))
    cur = best.get(key)
    if cur is None or rank < cur[0]:
        best[key] = (rank, p)

out = {}
conflicts = 0
by_route = collections.defaultdict(list)
for (co, route, seq), (_, p) in best.items():
    by_route[(co, route)].append((seq, p))

for (co, route), seqs in by_route.items():
    seqs.sort(key=lambda x: x[0])
    for i, (seq, p) in enumerate(seqs):
        s, e = norm(p["locStartNameC"]), norm(p["locEndNameC"])
        fare, jt = p.get("fullFare"), p.get("journeyTime")
        # 第一個 seq 當 start->end，其餘當 end->start（運輸署方向定義）
        if i == 0:
            k = f"{co}|{route}|{s}|{e}"
        else:
            k = f"{co}|{route}|{e}|{s}"
        if k in out and out[k] != [fare, jt]:
            conflicts += 1
        out[k] = [fare, jt]
    # 保底：若只有一個方向記錄，反方向都補上（同價同時間，方便 app 查表）
    if len(seqs) == 1:
        p = seqs[0][1]
        s, e = norm(p["locStartNameC"]), norm(p["locEndNameC"])
        rk = f"{co}|{route}|{e}|{s}"
        out.setdefault(rk, [p.get("fullFare"), p.get("journeyTime")])

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))

print(f"entries={len(out)} conflicts={conflicts}")
for probe in ["LRTFeeder|506|屯門碼頭|兆麟", "KMB+CTB|103|竹園邨|蒲飛路", "NLB|1|梅窩碼頭|大澳", "KMB|1|竹園邨|尖沙咀碼頭"]:
    print(probe, "=>", out.get(probe))
