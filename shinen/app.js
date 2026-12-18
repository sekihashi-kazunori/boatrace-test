// 4ページ共通の処理。データは data/ の JSON を読むだけ(サーバー側の処理なし)
const SITE_NAME = "競艇AI予想「深淵」";   // サイト名(ここだけ変えればサイト全体の表示が変わる)
const WEEK = ["日", "月", "火", "水", "木", "金", "土"];

const qs = (k) => new URLSearchParams(location.search).get(k);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// 【2026-12-05】選手名から選手ページ(/senshu/登録番号.html)へ飛べるようにする(ユーザー決定「どこからも飛べるように」)。
//   名前 → 登録番号の表は data/racer_ids.json(tools/build_racer_pages.py が毎朝作る。同じ名前の選手が2人以上いる名前は入れない)
let RACER_IDS = {};
const normName = (s) => String(s || "").replace(/[\s\u3000]+/g, "");
async function loadRacerIds() {
  try { RACER_IDS = await getJSON("racer_ids.json"); } catch { RACER_IDS = {}; }
}
// inLink = すでにリンクの中に置く名前(リンクの入れ子にしないため、押したときに移る形にする)
function racerName(name, inLink = false) {
  const id = RACER_IDS[normName(name)];
  if (!id) return esc(name || "");
  return inLink ? `<span class="rlink" role="link" tabindex="0" data-senshu="${id}">${esc(name)}</span>`
    : `<a class="rlink" href="/senshu/${id}.html">${esc(name)}</a>`;
}
document.addEventListener("click", (e) => {
  const t = e.target.closest && e.target.closest("[data-senshu]");
  if (!t) return;
  e.preventDefault(); e.stopPropagation();
  location.href = `/senshu/${t.dataset.senshu}.html`;
}, true);

// 【2026-12-17】「あわせて読みたい」: 会場の特徴ページと読みもの(data/yomimono.json は site_seo.py が作る)。AdSense対策(ユーザー「全部進めて」)
let YOMIMONO = null;
async function loadYomimono() {
  try { YOMIMONO = await getJSON("yomimono.json"); } catch { YOMIMONO = null; }
}
function readMore(code, venue, seed = 0) {
  if (!YOMIMONO || !(YOMIMONO.articles || []).length) return "";
  const a = YOMIMONO.articles, rest = a.slice(2), k = rest.length ? seed % rest.length : 0;
  const pick = a.slice(0, 2).concat(rest.slice(k).concat(rest.slice(0, k)).slice(0, 2));
  const items = [];
  const roma = code && (YOMIMONO.venues || {})[code];
  if (roma) items.push(`<li><a href="/kyotei/${roma}.html">${esc(venue)}競艇の特徴とAI予想の成績</a><small class="muted">　コース別の1着率・決まり手・荒れやすさ</small></li>`);
  pick.forEach((x) => items.push(`<li><a href="/yomimono/${esc(x.slug)}.html">${esc(x.title)}</a></li>`));
  items.push(`<li><a href="/performance.html">AI予想の成績(的中率・回収率を外れも含めて公開)</a></li>`);
  return `<div class="card read-more"><h2 style="margin-top:0">あわせて読みたい</h2><ul>${items.join("")}</ul><p class="small" style="margin-bottom:0"><a href="/yomimono/index.html">読みものの一覧</a></p></div>`;
}

async function getJSON(name) {
  // 数分ごとに更新されるので、ブラウザに古い版を使わせない
  const r = await fetch(`data/${name}?t=${Math.floor(Date.now() / 60000)}`);
  if (!r.ok) throw new Error(name);
  return r.json();
}

function fmtDate(d, withWeek = true) {
  const y = +d.slice(0, 4), m = +d.slice(4, 6), day = +d.slice(6, 8);
  const w = WEEK[new Date(y, m - 1, day).getDay()];
  return withWeek ? `${m}月${day}日(${w})` : `${m}/${day}`;
}
const pct = (x, digits = 1) => (x == null ? "-" : `${(x * 100).toFixed(digits)}%`);
const pctRaw = (x) => (x == null ? "-" : `${x.toFixed(1)}%`);
const f1 = (x) => (x == null ? "-" : Number(x).toFixed(1));   // 集計済みの%(例 32 → 32.0)
const yen = (n) => (n == null ? "-" : `${n.toLocaleString()}円`);
const num = (x, d = 2) => (x == null ? "-" : Number(x).toFixed(d));
const lane = (b) => `<span class="lane l${b}">${b}</span>`;
const combo = (c) => `<span class="combo">${c.split("-").map(lane).join("")}</span>`;
// フォーメーション「12-1345-2456」を艇の色で表示
const formation = (f) => `<span class="form">${f.split("-").map((g) => `<span class="combo">${[...g].map(lane).join("")}</span>`).join('<span class="sep">-</span>')}</span>`;
// 買い目の書き方(本線+押さえ)。2026-10-17 より前の記録は本線(form)だけ
const planLines = (pl) => (pl.lines && pl.lines.length ? pl.lines : [{ form: pl.form, n: pl.n }]);
function formText(pl) {
  const ls = planLines(pl);
  return `<span class="nw">本線 <b>${esc(ls[0].form)}</b></span>${ls.length > 1 ? `　押さえ ${ls.slice(1).map((l) => `<span class="nw">${esc(l.form)}</span>`).join("・")}` : ""}`;   // 【2026-11-15】買い目の途中で折り返さない
}
const planHit = (race, key) => (race.result ? (race.result.plans || {})[key] : null);
// 【2026-11-27】グレードのマーク(公式サイトと同じ形と色。SG・PG1はひし形、G1〜G3・一般は四角)
const GRADE_MARK = { SG: ["SG", "dia", "sg"], PG1: ["G1", "dia", "g1"], G1: ["G1", "sq", "g1"], G2: ["G2", "sq", "g2"], G3: ["G3", "sq", "g3"], "一般": ["一般", "sq", "ip"] };
// 11/27までの日は、グレードを読み違えて全部「一般」で記録しているので出さない(ユーザー決定 2026-11-28)
const GRADE_FROM = "20261128";
const grade = (g, d) => { if (d && String(d) < GRADE_FROM) return ""; const m = GRADE_MARK[g]; return m ? `<span class="gmark ${m[1]} ${m[2]}" title="${esc(g)}">${m[0]}</span>` : ""; };
// 【2026-11-28】会場の札(種類・時間帯)。marks = {time: morning|day|nighter|midnight, kinds: [lady, rookie, master]}。無い日は出さない
const SVG_ICON = {
  morning: '<path d="M3 17h18M7 17a5 5 0 0 1 10 0M12 5v3M5.6 9.6l1.8 1.8M18.4 9.6l-1.8 1.8M8 21h8"/>',
  day: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  nighter: '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
  midnight: '<path d="M17 15.5A7 7 0 1 1 8.5 5a5.5 5.5 0 0 0 8.5 10.5z"/><path d="M18 3l.7 1.6 1.6.7-1.6.7L18 7.6l-.7-1.6-1.6-.7 1.6-.7z"/>',
};
const TIME_NAME = { morning: "モーニング", day: "デイ", nighter: "ナイター", midnight: "ミッドナイト" };
const KIND_NAME = { lady: "女子", rookie: "ルーキー", master: "マスター" };
const raceMarks = (m) => {
  if (!m || !m.time) return "";
  const t = TIME_NAME[m.time] ? `<span class="rmark t-${m.time}"><svg viewBox="0 0 24 24" aria-hidden="true">${SVG_ICON[m.time]}</svg>${TIME_NAME[m.time]}</span>` : "";
  const k = (m.kinds || []).filter((x) => KIND_NAME[x]).map((x) => `<span class="rmark k-${x}">${KIND_NAME[x]}</span>`).join("");
  return `<div class="rmarks">${t}${k}</div>`;
};
const hhmm = (iso) => (iso ? iso.slice(11, 16) : "-");

function resultBadge(race) {
  if (raceStatus(race) === "pending") return `<span class="badge wait">予想前</span>`;
  if (raceStatus(race) === "canceled") return `<span class="badge miss">${isVoid(race) ? "不成立" : "中止"}</span>`;
  if (raceStatus(race) === "no_prediction") return `<span class="badge miss">予想なし</span>`;
  if (isSkipped(race)) return `<span class="badge miss">見送り</span>`;
  if (!race.result) return `<span class="badge wait">結果待ち</span>`;
  return raceHit(race) ? `<span class="badge hit">的中</span>` : `<span class="badge miss">不的中</span>`;
}

function header(active) {
  // [リンク先, 表示名, スマホでの短い表示名, キー]
  const nav = [["index.html", "今日の予想", "予想", "home"], ["performance.html", "成績", "成績", "perf"],
               ["venues.html", "会場データ", "会場", "venues"], ["about.html", "このサイトについて", "説明", "about"],
               ["guide.html", "はじめての方へ", "初めて", "guide"]];   // 【2026-11-17】はじめての方向けのページ(ユーザー指示)
  document.getElementById("header").innerHTML = `
    <header class="site-header"><div class="wrap">
      <a class="brand" href="index.html">${SITE_NAME}<small>直前予想</small></a>
      <nav class="nav">${nav.map(([h, t, s, k]) => `<a href="${h}" class="${k === active ? "on" : ""}"><span class="l">${t}</span><span class="s">${s}</span></a>`).join("")}</nav>
    </div></header>`;
  document.getElementById("footer").innerHTML = `
    <footer class="site-footer"><div class="wrap">
      <p>予想はAIが締切の十数分前に、展示航走などの直前情報を反映して出したものです。公開した予想は後から変更しません(公開時刻を表示しています)。</p>
      <p>的中率・回収率は過去の結果で、今後の結果を保証するものではありません。舟券の購入は20歳以上の方が、ご自身の判断と責任で行ってください。</p>
      <p>選手・レースの情報は公開情報をもとにしています。</p>
      <p class="footer-links"><a href="/kyotei/index.html">競艇場別の予想</a><a href="yoso/index.html">日付別の予想一覧</a><a href="about.html">このサイトの考え方</a><a href="faq.html">よくある質問・用語</a><a href="performance.html">成績</a><a href="venues.html">会場データ</a><a href="/yomimono/index.html">読みもの</a><a href="legal.html">利用規約・プライバシー</a><a href="contact.html">運営者情報・お問い合わせ</a></p>
      <p>© ${new Date().getFullYear()} ${SITE_NAME}</p>
    </div></footer>`;
  document.title = document.title ? `${document.title} | ${SITE_NAME}` : SITE_NAME;
}

// 買い目の3タイプ(site_recorder.PLANS と同じ)。表示中のタイプは URL の t= で持ち回る
const PLAN_TYPES = [
  ["hit", "的中特化型", "当たる確率を最優先。AIの確率が高い順に15点"],
  ["narrow", "絞り込み型", "AIの自信が高いレースだけ。確率が高い順に6点で勝負"],
  ["shot", "一撃重視型", "本命の1着確率55%以下の荒れそうなレースだけ。1号艇は3着だけ・2点まで、万舟になる組を確率順に10点"],
];
const T = PLAN_TYPES.some(([k]) => k === qs("t")) ? qs("t") : "hit";
const T_NAME = PLAN_TYPES.find(([k]) => k === T)[1];
const tq = (key = T) => (key === "hit" ? "" : `&t=${key}`);   // リンクに付ける
// 今のページのまま、表示するタイプだけ変えたリンク
const sameWithType = (key) => {
  const q = new URLSearchParams(location.search);
  if (key === "hit") q.delete("t"); else q.set("t", key);
  return `${location.pathname.split("/").pop() || "index.html"}?${q}`;
};
const planOf = (r, key = T) => (r.plans || []).find((p) => p.key === key);
// 表示中のタイプでの的中。3タイプが無い日(サイト開始前の確認用)はAI確率上位10点で判定
// 【2026-10-21】予想をしなかったレース("no_prediction")・中止のレース("canceled")。成績には数えない
// 【2026-10-26】"pending" = 朝に並べただけで、まだ予想を出していないレース(予想前)
const raceStatus = (r) => (r.status === "canceled" || (r.result && r.result.canceled) ? "canceled"
  : r.status === "no_prediction" ? "no_prediction" : r.status === "pending" ? "pending" : null);
// 【2026-11-01】3連単の不成立(ゴールできたのが2艇以下など)。全額返還なので、中止と同じく成績には数えない
// 【2026-12-16】PC停止日の「後から計算した参考の予想」(day.reference に説明文、各レースに reference: true)。成績には数えない
const refNote = (day) => (day && day.reference ? `<div class="card skip-note">${esc(day.reference)}</div>` : "");
const isVoid = (r) => !!(r.result && r.result.not_established);
const statusText = (r) => (raceStatus(r) === "canceled" ? (isVoid(r) ? "3連単が不成立になり、全額返還になりました。成績には数えません。"
    : (r.reason || "このレースは中止になりました。"))
  : raceStatus(r) === "pending" ? (r.reason || "予想は締切の十数分前に公開します。")
  : (r.reason || "このレースは予想をしていません。"));
// 【2026-10-26】フライングなどの返還(返還艇を含む買い目は、買った金額が戻る)
const refundText = (r) => (r.result && (r.result.refund || []).length ? `返還 ${r.result.refund.join("・")}号艇` : "");
const refundOf = (r, key = T) => ((r.result && r.result.refunds) || {})[key] || 0;

// 【2026-10-26】締切5分前を切った締切時刻を目立たせる。data-dl="YYYYMMDD HH:MM" を付けた所が対象
const SOON_MIN = 5;
const dlAttr = (date, deadline) => (deadline ? `data-dl="${date} ${esc(deadline)}"` : "");
function markSoon() {
  const now = Date.now();
  for (const el of document.querySelectorAll("[data-dl]")) {
    const [d, t] = el.dataset.dl.split(" ");
    const dl = new Date(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8), ...t.split(":").map(Number)).getTime();
    el.classList.toggle("soon", dl - now <= SOON_MIN * 60000 && dl > now);
  }
}
setInterval(markSoon, 15000);
// 【2026-10-17】絞り込み型・一撃重視型は、条件に入らないレースを「見送り」(skip)にしている
const isSkipped = (r, key = T) => { const pl = planOf(r, key); return !!(pl && pl.skip); };
// 表示中のタイプでの的中。見送りは null(的中にも不的中にも数えない)
const raceHit = (r) => (!r.result || raceStatus(r) || isSkipped(r) ? null : planOf(r) ? !!(r.result.plans || {})[T] : !!r.result.hit_rank);

// トップの冒頭に出す、このサイトのAIの説明。タイプを押すと、サイトの数字がそのタイプに切り替わる
function brandIntro(date) {
  return `<div class="brand-intro card">
    <div class="bi-copy">当たった日も、外れた日も、<br>全部見せるAI予想。</div>
    <p class="bi-lead">展示航走まで見てから、AIが全レースを予想。予想は締切前に公開して、後から変えません。結果と回収率もすべて載せます。</p>
    <div class="bi-types">${PLAN_TYPES.map(([k, n, d]) => `<a class="bi-type ${k === T ? "on" : ""}" href="index.html?d=${date}${tq(k)}"><b>${n}</b><span>${d}</span></a>`).join("")}</div>
  </div>`;
}

// 会場・レースページ用のタイプ切り替え。href(key) でリンク先を作る
function typeTabs(href) {
  return `<div class="type-tabs">${PLAN_TYPES.map(([k, n]) => `<a href="${href(k)}" class="${k === T ? "on" : ""}">${n}</a>`).join("")}</div>`;
}

// 予想のある全日付の一覧(新しい順)。スマホでは折りたたみ、広い画面では横に常に表示
function dateList(days, current) {
  const fmt = (d) => `${d.slice(0, 4)}/${+d.slice(4, 6)}/${+d.slice(6, 8)} (${WEEK[new Date(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8)).getDay()]})`;
  return `<details class="datelist"><summary>日付<span class="muted">${fmt(current)}</span></summary>
    <ul>${days.map((d) => `<li><a href="index.html?d=${d.date}${tq()}" class="${d.date === current ? "on" : ""}"><span>${fmt(d.date)}</span><span class="muted">${d.races}R</span></a></li>`).join("")}</ul>
  </details>`;
}

// その日(または会場)の成績を、3タイプそれぞれで集計する
function dayStats(races) {
  races = races.filter((r) => !raceStatus(r));   // 予想なし・中止は数えない
  const done = races.filter((r) => r.result);
  const out = { races: races.length, done: done.length, honmei: 0, typed: false, plans: {} };
  for (const [k] of PLAN_TYPES) out.plans[k] = { n: 0, hits: 0, cost: 0, ret: 0, pts: 0 };
  for (const r of done) {
    out.honmei += r.result.honmei_win ? 1 : 0;
    for (const [k] of PLAN_TYPES) {
      const pl = planOf(r, k);
      if (!pl) continue;
      out.typed = true;
      if (pl.skip) continue;   // 見送りは数えない
      const a = out.plans[k];
      a.n += 1; a.pts += pl.n; a.cost += 100 * pl.n;
      if ((r.result.plans || {})[k]) { a.hits += 1; a.ret += r.result.payout; }
      a.ret += 100 * refundOf(r, k);   // 返還分
    }
  }
  return out;
}

// 3タイプの成績を1行ずつ並べる。表示中のタイプの行を目立たせる
function planRows(s, label) {
  const p = (a, b) => (b ? `${((100 * a) / b).toFixed(1)}%` : "-");
  if (!s.typed) {
    return comingSoon(label, s.done ? "この日は3タイプ導入前のため、成績は出していません。" : "最初のレースの結果が出しだい、ここに成績が出ます。");
  }
  return `<div class="card plan-rows">
    <div class="pr-title">${label}<span class="muted"> · 結果が出た${s.done}R</span></div>
    ${PLAN_TYPES.map(([k, n]) => {
      const a = s.plans[k];
      return `<div class="pr-row ${k === T ? "on" : ""}">
        <span class="pr-name">${n}</span><span class="muted small">${k === "hit" ? "" : `参戦${a.n}R・`}平均${a.n ? (a.pts / a.n).toFixed(1) : "-"}点</span>
        <span class="pr-num"><small>的中率</small>${p(a.hits, a.n)}</span>
        <span class="pr-num"><small>回収率</small>${p(a.ret, a.cost)}</span>
      </div>`;
    }).join("")}
    <p class="muted small">回収率は、各タイプの買い目を1点100円で買ったとした場合です(フライングなどで返還になった買い目は100円が戻った扱い)。絞り込み型・一撃重視型は、買ったレース(参戦)だけで数えています。3連単は売上の約25%が差し引かれて払い戻されるため、100%を下回るのが普通です。</p>
  </div>`;
}

// まだ数字を出せない所に出す「近日公開」の枠
function comingSoon(title, body) {
  return `<div class="card coming-soon"><div class="cs-title">${title}<span class="cs-badge">近日公開</span></div><p class="muted small">${body}</p></div>`;
}

// 1レース分の買い目を、確率の高い順に縦に並べる。最初の show 点だけ見せて、残りは開いて見る
function ticketList(r, show = 5) {
  if (raceStatus(r)) return `<div class="tickets-v"><div class="skip-note">${esc(statusText(r))}</div></div>`;
  if (isSkipped(r)) {
    // 条件に入らないレースは、的中特化型の買い目を見てもらう
    const hitPlan = planOf(r, "hit");
    const why = T === "narrow" ? "AIの自信が条件に届かない" : "本命の1着確率が高い";
    return `<div class="tickets-v"><div class="skip-note">${esc(T_NAME)}は見送り(${why}レース)。<a href="${sameWithType("hit")}">的中特化型</a>の買い目を見てください。</div>
      ${hitPlan ? ticketListOf(r, hitPlan, show) : ""}</div>`;
  }
  return ticketListOf(r, planOf(r), show);
}

function ticketListOf(r, pl, show) {
  const items = pl ? pl.tickets.map((c, i) => [c, (pl.tp || [])[i]]) : (r.top || []).map((t) => [t.c, t.p]);
  const order = r.result ? r.result.order : null;
  const row = ([c, p], i) => `<li class="${c === order ? "hit" : ""}"><span class="rank">${i + 1}</span>${combo(c)}<span class="muted small">${p == null ? "" : pct(p)}</span></li>`;
  const head = pl ? `${esc(pl.name)}(${pl.n}点)　${formText(pl)}` : `AI確率上位 ${items.length}点`;
  return `<div class="tickets-v">
    <div class="tv-head">${head}</div>
    <ol>${items.slice(0, show).map(row).join("")}</ol>
    ${items.length > show ? `<details><summary>残り${items.length - show}点を見る</summary><ol start="${show + 1}">${items.slice(show).map((x, i) => row(x, i + show)).join("")}</ol></details>` : ""}
  </div>`;
}

function fail(el, msg) {
  el.innerHTML = `<div class="empty">${esc(msg)}</div>`;
}
