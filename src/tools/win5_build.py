# WIN5 紙上の買い目を単勝オッズから組む(2026-11-29 ご主人様「WIN5を紙面で検証してみよう！」「自動で組んで！」)
# 使い方: python3 src/tools/win5_build.py keiba_paper/odds/YYYY-MM-DD_win5_odds.json keiba_paper/YYYY-MM-DD_win5.csv
# odds json: {"legs":[{"name":"中山10R 北総S","race_id":"...","odds":{"馬番":単勝オッズ,...}}, ...]}
# 勝つ確率の目安 = 0.8÷単勝オッズ。teppan=greedy64点 / yume=4〜8番人気から(1人気2.0倍未満は1頭)36点以内 / shitsuji=greedy100点
import json, math, sys, itertools

def greedy(legs, maxpts, single_if_short=False):
    k = [1] * 5
    p = [0.8 / l["sorted"][0][1] for l in legs]
    fixed = [single_if_short and l["sorted"][0][1] < 2.0 for l in legs]
    while True:
        best = None
        for i, l in enumerate(legs):
            if fixed[i] or k[i] >= len(l["sorted"]): continue
            nk = k[:]; nk[i] += 1
            if math.prod(nk) > maxpts: continue
            gain = (p[i] + 0.8 / l["sorted"][k[i]][1]) / p[i]
            sc = math.log(gain) / math.log(nk[i] / k[i])
            if best is None or sc > best[0]: best = (sc, i)
        if not best: return k
        i = best[1]; p[i] += 0.8 / legs[i]["sorted"][k[i]][1]; k[i] += 1

def yume(legs, maxpts=36):
    # 1番人気2.0倍未満 → 1番人気1頭。ほかは4〜8番人気から確率の高い順に2頭から始め、36点以内で増やす
    picks = []
    for l in legs:
        if l["sorted"][0][1] < 2.0: picks.append([l["sorted"][0]])
        else: picks.append(list(l["sorted"][3:5]))
    while True:
        best = None
        for i, l in enumerate(legs):
            if l["sorted"][0][1] < 2.0 or len(picks[i]) >= 4: continue
            pool = l["sorted"][3:8]
            if len(picks[i]) >= len(pool): continue
            n = math.prod(len(x) for x in picks) // len(picks[i]) * (len(picks[i]) + 1)
            if n > maxpts: continue
            cand = pool[len(picks[i])]
            sc = (0.8 / cand[1]) / sum(0.8 / o for _, o in picks[i])
            if best is None or sc > best[0]: best = (sc, i, cand)
        if not best: return picks
        picks[best[1]].append(best[2])

def hitprob(picks):
    return math.prod(sum(0.8 / o for _, o in x) for x in picks)

def main(src, dst):
    d = json.load(open(src))
    legs = d["legs"]
    for l in legs:
        l["sorted"] = sorted(((int(h), float(o)) for h, o in l["odds"].items()), key=lambda t: t[1])
    plans = {}
    for name, mx in (("teppan", 64), ("shitsuji", 100)):
        k = greedy(legs, mx, single_if_short=True)
        plans[name] = [l["sorted"][:kk] for l, kk in zip(legs, k)]
    plans["yume"] = yume(legs)
    rows = []
    for name in ("teppan", "yume", "shitsuji"):
        pk = plans[name]
        for combo in itertools.product(*[[h for h, _ in x] for x in pk]):
            rows.append(f"{name},{'-'.join(map(str, combo))},100")
        print(name, "点数", math.prod(len(x) for x in pk), "頭", [[h for h, _ in x] for x in pk],
              "当たる確率の目安 %.2f%%" % (hitprob(pk) * 100))
    hdr = "plan,combination(" + "-".join(l["name"].split()[0] for l in legs) + "),amount"
    open(dst, "w").write(hdr + "\n" + "\n".join(rows) + "\n")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
