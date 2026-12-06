// 발표 v20(304차): 핵심 개념 → 질문과 기여 → 연구 설계 → 실험 결과 → 결론. 부록 없음.
// 장마다 짧은 제목 + 필요할 때만 리드, 그림이나 표를 중심에 두고 남는 자리는 설명으로 채움.
// 실행: node gen/deck/deck_v20.js (05_논문작성에서)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "김승민";
pres.title = "석사학위논문 심사 발표";
const F = "Malgun Gothic";
const C = { navy: "1D3461", blue: "2F62B0", light: "DDE6F1", panel: "F1F2F4", green: "2E7D4F", greenL: "EAF5E1", red: "C0392B", gray: "6B7280", line: "C9CED6", text: "222222" };
const NAV = ["핵심 개념", "질문과 기여", "연구 설계", "실험 결과", "결론"];
const TOTAL = 20;
const OUT = "발표/석사학위논문_심사발표_v20.8_설계까지.pptx";
// 참고문헌 번호(원고 cite.py 순서, 304차 기준)
const R = { rahimikia: 4, noguer: 5, basel: 6, sun: 7, romano: 8, gibbs: 9, woo: 3, adler: 18, decker: 19, michael: 20, lakens: 29 };

function aspect(path) { const b = fs.readFileSync(path); return b.readUInt32BE(16) / b.readUInt32BE(20); }
function fit(s, path, x, y, w, h) {
  const a = aspect(path); let W = w, H = w / a; if (H > h) { H = h; W = h * a; }
  s.addImage({ path, x: x + (w - W) / 2, y: y + (h - H) / 2, w: W, h: H });
}
const slides = [];
const S = () => { const s = pres.addSlide(); slides.push(s); return s; };
// 머리: 위에 진행 표시, 아래에 제목(주장 한 문장, 두 줄까지)
function head(s, title, nav) { let lead = null; if (Array.isArray(title)) { lead = title[1]; title = title[0]; }
  s.background = { color: "FFFFFF" };
  NAV.forEach((t, i) => { const on = t === nav;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.75 + i * 1.03, y: 0.18, w: 0.98, h: 0.3, rectRadius: 0.07, fill: { color: on ? C.navy : "F3F4F6" }, line: { color: on ? C.navy : "E5E7EB", width: 0.5 } });
    s.addText(t, { x: 7.75 + i * 1.03, y: 0.18, w: 0.98, h: 0.3, fontFace: F, fontSize: 9, bold: on, color: on ? "FFFFFF" : "9CA3AF", align: "center", valign: "middle", margin: 0, isTextBox: true }); });
  s.addText(title, { x: 0.45, y: lead ? 0.5 : 0.62, w: 7.2, h: lead ? 0.48 : 0.75, fontFace: F, fontSize: 22, bold: true, color: C.navy, valign: "middle", margin: 0, isTextBox: true });
  if (lead) s.addText(para(lead, 12.43, 14.5, {}, true), { x: 0.45, y: 0.99, w: 12.43, h: 0.52, fontFace: F, fontSize: 14.5, color: C.text, valign: "middle", margin: 0, isTextBox: true });
  s.addShape(pres.shapes.LINE, { x: 0.45, y: 1.52, w: 12.43, h: 0, line: { color: C.navy, width: 1.5 } });
}
function foot(s, n, src, links) {
  s.addShape(pres.shapes.LINE, { x: 0.45, y: 6.98, w: 12.43, h: 0, line: { color: C.line, width: 0.75 } });
  const runs = [{ text: "원고: " + src, options: { color: C.gray } }];
  (links || []).forEach(([label, target]) => { runs.push({ text: "   |   자세히 → ", options: { color: C.gray } }); runs.push({ text: label, options: { color: C.blue, hyperlink: { slide: target } } }); });
  s.addText(runs, { x: 0.45, y: 7.02, w: 11.0, h: 0.32, fontFace: F, fontSize: 9.5, margin: 0, valign: "middle", isTextBox: true });
  n = n ? slides.length : 0;
  s.addText(n ? `${n} / ${TOTAL}` : "부록", { x: 11.6, y: 7.02, w: 1.28, h: 0.32, fontFace: F, fontSize: 9.5, color: C.gray, align: "right", margin: 0, isTextBox: true });
}
// 옆 글: 끝맺은 문장 세 줄까지. ans가 있으면 아래 남색 상자(RQ마다 마지막 장에만)
// ---- 어색한 줄바꿈 막기: 한 줄에 다 안 들어가는 문장은 줄 길이가 고르게 되는 띄어쓰기 자리에서 미리 끊는다(소프트 줄바꿈) ----
function emw(ch) { const c = ch.codePointAt(0);
  if (c >= 0xAC00 && c <= 0xD7A3) return 1.0; if (ch === " ") return 0.28; if (/[0-9]/.test(ch)) return 0.56;
  if (/[A-Z]/.test(ch)) return 0.66; if (/[a-z]/.test(ch)) return 0.54; if (/[.,:;()'"·\-]/.test(ch)) return 0.34; return 0.7; }
function tw(t, bold) { let w = 0; for (const ch of t) w += emw(ch); return w * (bold ? 1.04 : 1); }
function splitBalanced(text, widthIn, pt, bold) {
  const cap = widthIn * 72 / pt * 0.9; if (tw(text, bold) <= cap) return [text];
  const tok = text.split(" "), n = tok.length, wt = tok.map(t => tw(t, bold)), sp = 0.28;
  const L = Math.ceil(tw(text, bold) / cap), target = tw(text, bold) / L;
  const lw = (i, j) => { let w = 0; for (let k = i; k < j; k++) w += wt[k] + (k > i ? sp : 0); return w; };
  const best = Array(n + 1).fill(Infinity), prev = Array(n + 1).fill(-1); best[0] = 0;
  for (let j = 1; j <= n; j++) for (let i = 0; i < j; i++) { const w = lw(i, j); if (w > cap && j - i > 1) continue;
    const c = best[i] + (w - target) ** 2 + (j === n && j - i === 1 ? 50 : 0); if (c < best[j]) { best[j] = c; prev[j] = i; } }
  const cuts = []; let j = n; while (j > 0) { cuts.unshift([prev[j], j]); j = prev[j]; }
  return cuts.map(([a, b]) => tok.slice(a, b).join(" "));
}
// 한 문단의 runs: 첫 조각에 opts, 다음 조각은 소프트 줄바꿈으로 이어 붙임
function para(text, widthIn, pt, opts, last, bold) {
  // 끊을 자리에 ⏎ 표시를 넣어 한 run으로 두고, 빌드 뒤 korean_wrap.py가 <a:br/>(소프트 줄바꿈)으로 바꾼다
  const segs = []; String(text).split("\n").forEach(line => segs.push(...splitBalanced(line, widthIn, pt, bold)));
  const o = Object.assign({}, opts); if (!last) o.breakLine = true; else delete o.breakLine;
  return [{ text: segs.join("⏎"), options: o }];
}
function side(s, x, y, w, h, lines, ans, fs) { fs = fs || 15;
  const runs = lines.flatMap((t, i) => para(t, w - 0.25, fs, { bullet: { indent: 16 }, paraSpaceAfter: 14 }, i === lines.length - 1));
  s.addText(runs, { x, y, w, h: h - (ans ? 1.35 : 0), fontFace: F, fontSize: fs, color: C.text, valign: "top", margin: 0, isTextBox: true });
  if (ans) { s.addShape(pres.shapes.RECTANGLE, { x, y: y + h - 1.2, w, h: 1.2, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(para(ans, w - 0.3, 13.5, {}, true, true), { x: x + 0.15, y: y + h - 1.2, w: w - 0.3, h: 1.2, fontFace: F, fontSize: 13.5, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true }); }
}
function table(s, rows, opt) {
  const fsz = opt.fontSize || 13, cw = (ci) => (opt.colW ? opt.colW[ci] : opt.w / rows[0].length) - 0.2;
  const cell = (t, ci, bold) => (String(t).length ? para(t, cw(ci), fsz, {}, true, bold) : t);
  const hdr = rows[0].map((t, ci) => ({ text: cell(t, ci, true), options: { bold: true, color: "FFFFFF", fill: { color: C.navy }, align: "center", valign: "middle" } }));
  const body = rows.slice(1).map((r, ri) => r.map((t, ci) => (typeof t === "object" ? Object.assign({ options: { valign: "middle" } }, t)
    : { text: cell(t, ci, ci === 0 && opt.boldFirst), options: { valign: "middle", align: opt.center && opt.center.includes(ci) ? "center" : "left", fill: { color: ri % 2 ? "F7F8FA" : "FFFFFF" }, bold: ci === 0 && opt.boldFirst } })));
  const o = Object.assign({ fontFace: F, fontSize: 13, color: C.text, border: { type: "solid", pt: 0.5, color: C.line }, margin: [4, 6, 4, 6] }, opt); delete o.center; delete o.boldFirst;
  s.addTable([hdr, ...body], o);
}
function stat(s, x, y, w, h, num, label) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  s.addText([{ text: num, options: { bold: true, color: C.navy, fontSize: 26, breakLine: true } }, { text: label, options: { color: C.text, fontSize: 12.5 } }], { x: x + 0.1, y, w: w - 0.2, h, fontFace: F, align: "center", valign: "middle", margin: 0, isTextBox: true });
}
function card(s, x, y, w, h, title, body, fs) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  s.addText([{ text: title, options: { bold: true, color: C.navy, fontSize: (fs || 15) + 1, breakLine: true, paraSpaceAfter: 8 } }, ...para(body, w - 0.44, fs || 15, { color: C.text, fontSize: fs || 15 }, true)],
    { x: x + 0.22, y: y + 0.15, w: w - 0.44, h: h - 0.3, fontFace: F, valign: "top", margin: 0, isTextBox: true });
}
// 제목 + 불릿 상자
function bcard(s, x, y, w, h, title, items, fs) { fs = fs || 13;
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  const runs = [{ text: title, options: { bold: true, color: C.navy, fontSize: fs + 1.5, breakLine: true, paraSpaceAfter: 6 } }];
  items.forEach((t, i) => runs.push(...para(t, w - 0.6, fs, { bullet: { indent: 13 }, paraSpaceAfter: 5 }, i === items.length - 1)));
  s.addText(runs, { x: x + 0.2, y: y + 0.13, w: w - 0.4, h: h - 0.26, fontFace: F, fontSize: fs, color: C.text, valign: "top", margin: 0, isTextBox: true });
}
// 이름표 칸: 위에 남색 이름표, 아래 불릿
function lbox(s, x, y, w, h, label, items, fs, col) { fs = fs || 12.5; col = col || C.navy;
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: "FFFFFF" }, line: { color: col, width: 1.25 } });
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.42, fill: { color: col }, line: { color: col } });
  s.addText(label, { x: x + 0.15, y, w: w - 0.3, h: 0.42, fontFace: F, fontSize: fs + 0.5, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
  const runs = items.flatMap((t, i) => para(t, w - 0.55, fs, { bullet: { indent: 13 }, paraSpaceAfter: 5 }, i === items.length - 1));
  s.addText(runs, { x: x + 0.18, y: y + 0.52, w: w - 0.36, h: h - 0.62, fontFace: F, fontSize: fs, color: C.text, valign: "top", margin: 0, isTextBox: true });
}
function band(s, y, text) {
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y, w: 12.43, h: 0.62, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText(para(text, 12.0, 15, {}, true, true), { x: 0.65, y, w: 12.0, h: 0.62, fontFace: F, fontSize: 15, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
}
function eq(str) { const out = []; const re = /([_^])\{([^}]*)\}|([_^])(\S)/g; let last = 0, m;
  while ((m = re.exec(str))) { if (m.index > last) out.push({ text: str.slice(last, m.index) });
    const kind = m[1] || m[3], t = m[2] !== undefined ? m[2] : m[4]; out.push({ text: t, options: kind === "_" ? { subscript: true } : { superscript: true } }); last = re.lastIndex; }
  if (last < str.length) out.push({ text: str.slice(last) }); return out; }
// 결과 장: 왼쪽 그림(크게), 오른쪽 세 줄, 필요하면 답 상자
function result(n, title, nav, fig, lines, ans, src, notes, links) {
  const s = S(); head(s, title, nav);
  fit(s, fig, 0.45, 1.7, 8.1, 5.15);
  side(s, 8.85, 1.85, 4.03, 4.95, lines, ans);
  foot(s, n, src, links); if (notes) s.addNotes(notes); return s;
}
const P = { B1: 29, B2: 30, B3: 31, B4: 32, B5: 33 };


// 1 표지
{ const s = S(); s.background = { color: "FFFFFF" };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.28, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("석사학위논문 심사 발표  ·  한양대학교 인공지능융합대학원", { x: 1.0, y: 1.5, w: 11, h: 0.4, fontFace: F, fontSize: 14, color: C.gray, margin: 0, isTextBox: true });
  s.addText("사전학습 시계열 모델의 금융 수익률 예측구간:\n캘리브레이션 오차의 원인 진단과 적응형 콘포멀 예측", { x: 1.0, y: 2.1, w: 11.3, h: 1.6, fontFace: F, fontSize: 32, bold: true, color: C.navy, margin: 0, valign: "top", isTextBox: true });
  s.addShape(pres.shapes.LINE, { x: 1.0, y: 4.1, w: 2.2, h: 0, line: { color: C.navy, width: 2 } });
  s.addText("발표자: 김승민   |   지도교수: 노영균", { x: 1.0, y: 4.4, w: 8, h: 0.4, fontFace: F, fontSize: 16, bold: true, color: C.text, margin: 0, isTextBox: true });
  s.addText("2026년 12월", { x: 1.0, y: 4.85, w: 8, h: 0.35, fontFace: F, fontSize: 13, color: C.gray, margin: 0, isTextBox: true }); }

// 2 목차
{ const s = S(); head(s, "목차", null);
  [["01", "핵심 개념", "TSFM의 예측구간과 캘리브레이션 오차, 금융 특성", "3~4쪽"],
   ["02", "연구 질문과 기여", "연구 질문과 가설, 새로운 점과 기여", "5~6쪽"],
   ["03", "연구 설계", "실험 개요, 합성 데이터, 예측 방법, 보정과 평가 단위, 평가 지표와 가설 판정", "7~12쪽"],
   ["04", "실험 결과", "RQ1 캘리브레이션 평가, RQ2 오차의 요인, RQ3 보정의 효과", "13~16쪽"],
   ["05", "결론", "결론, 선행연구와의 관계, 한계와 향후 연구", "17~19쪽"]].forEach(([no, t, d, pg], i) => { const y = 1.8 + i * 0.98;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y, w: 0.75, h: 0.78, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(no, { x: 0.8, y, w: 0.75, h: 0.78, fontFace: F, fontSize: 19, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addShape(pres.shapes.RECTANGLE, { x: 1.65, y, w: 10.85, h: 0.78, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, fontSize: 17, color: C.navy, breakLine: true } }, { text: d, options: { fontSize: 12.5, color: C.gray } }], { x: 1.85, y, w: 9.2, h: 0.78, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    s.addText(pg, { x: 11.0, y, w: 1.35, h: 0.78, fontFace: F, fontSize: 12.5, color: C.blue, bold: true, align: "right", valign: "middle", margin: 0, isTextBox: true }); });
  foot(s, 1, "1장 1.4"); }

// 3 TSFM의 예측구간과 캘리브레이션 오차
{ const s = S(); head(s, ["TSFM의 예측구간과 캘리브레이션 오차", "TSFM이 내는 80% 예측구간을 믿고 쓰려면 실제값이 80% 들어가야 하며, 본 연구는 그 차이를 캘리브레이션 오차로 쟀다."], "핵심 개념");
  fit(s, "발표/v20/figs/s_tsfm_분포.png", 0.45, 1.7, 4.1, 2.85);
  bcard(s, 0.45, 4.7, 4.1, 2.15, "TSFM(시계열 파운데이션 모델)", ["여러 분야의 대규모 시계열로 미리 학습한 모델이다.", "다시 학습하지 않고 예측한다(제로샷 예측).", "본 연구: Chronos-T5, Chronos-2, TimesFM, Moirai"], 12.5);
  fit(s, "발표/v20/figs/s_캘리브레이션.png", 4.8, 1.7, 8.08, 2.95);
  bcard(s, 4.8, 4.7, 3.8, 2.15, "정의", ["캘리브레이션 오차 = 들어간 비율 − 80%", "음수는 덜 들어간 것, 양수는 더 들어간 것이다.", "크기가 2%p 이내이면 허용 범위 안이다."], 12.5);
  bcard(s, 8.75, 4.7, 4.13, 2.15, "주지표로 쓴 이유", ["분위수 손실(WQL)은 분포 전체의 정확도를 한 값으로만 보여 준다.", "그래서 값이 작아도 80% 구간이 맞는다는 보장은 없다."], 12.5);
  foot(s, 3, "2장 2.2, 2.3");
  s.addNotes("오른쪽 그림의 20일과 14일은 설명을 위한 예시이다. 실험에서는 평가일 수천 일을 모아 비율을 구했다. 최근 TSFM 연구들(Adler 외 ICLR 2026, Decker와 Tresp NeurIPS 2026, Michael 외 2026)도 캘리브레이션을 따로 재야 한다고 보았다. 허용 범위 2%p는 구간 밖 비율이 목표 20%에서 18~22%로 달라지는 크기이다."); }

// 5 금융 특성
{ const s = S(); head(s, ["금융 특성", "금융 수익률에는 군집, 두꺼운 꼬리, 국면 전환이 함께 나타난다."], "핵심 개념");
  fit(s, "figs/v6/fig3_3_AAPL_특성.png", 0.45, 1.7, 6.3, 4.65);
  s.addText("AAPL(2019년 7월~2021년 6월): (가) 종가, (나) 로그수익률, (다) 직전 20거래일 변동성", { x: 0.45, y: 6.38, w: 6.3, h: 0.5, fontFace: F, fontSize: 11, color: C.gray, margin: 0, isTextBox: true });
  [["군집", ["변동이 큰 날이 몰려서 나타난다.", "그림 (다): 2020년 3월에 변동성이 크게 오른 뒤 한동안 높게 이어졌다."]],
   ["두꺼운 꼬리", ["극단값이 정규분포보다 자주 나온다.", "그림 (나): 표준편차 3배 띠 밖으로 벗어난 날(빨간 점)이 여러 번 나왔다."]],
   ["국면 전환", ["변동성이 낮은 시기와 높은 시기가 번갈아 나타나고, 그 사이가 갑자기 바뀐다.", "그림의 분홍 음영: 고변동성 국면으로 추정된 기간"]]].forEach(([t, d], i) =>
    bcard(s, 7.0, 1.75 + i * 1.45, 5.88, 1.33, t, d, 12.5));
  s.addShape(pres.shapes.RECTANGLE, { x: 7.0, y: 6.15, w: 5.88, h: 0.7, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("세 특성이 같은 시기에 겹쳐 나타나, 실제 주가로는 특성 하나의 영향을 따로 볼 수 없다.", { x: 7.15, y: 6.15, w: 5.58, h: 0.7, fontFace: F, fontSize: 12.5, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
  foot(s, 4, "1장 1.1, 2장 2.1.2, 그림 3-3"); }

// 6 연구 질문과 가설
{ const s = S(); head(s, "연구 질문과 가설", "질문과 기여");
  const bl = (arr) => ({ text: arr.flatMap((t, i) => para(t, 3.68 - 0.4, 12, { bullet: { indent: 11 } }, i === arr.length - 1)), options: { valign: "middle" } });
  table(s, [["연구 질문", "가설", "세운 근거"],
    ["RQ1. TSFM이 예측한 확률분포의 80% 예측구간에 실제값이 80% 확률로 들어가는가?", "H1: 실제 주식에서 TSFM의 분포 정확도는 RW보다 높다.", bl(["구간이 맞아도 분포 전체는 틀릴 수 있다.", "가장 단순한 분포 예측인 RW와 비교했다."])],
    ["RQ2. 캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "H2-1: 군집이 강해질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-2: 꼬리가 두꺼워질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-3: 국면 전환이 많이 발생할수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-4: 국면 전환의 크기가 클수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-5: 금융 특성마다 캘리브레이션 오차는 다르다.", bl(["금융 특성이 예측을 어렵게 한다는 연구가 있지만, 처음부터 학습한 모델만 다뤘다.", "TSFM의 사전학습 데이터에서 금융 분야는 약 0.1%이고, 개별 주식은 없다."])],
    ["RQ3. TSFM 예측에 보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가?", "H3: 적응형 콘포멀 예측으로 보정하면 캘리브레이션 오차가 허용 범위(2%p) 안으로 들어간다.", bl(["TSFM은 다시 학습하지 않고 쓴다.", "예측은 그대로 두고 구간만 고치는 보정을 썼다."])]],
    { x: 0.45, y: 1.75, w: 12.43, colW: [3.4, 5.35, 3.68], fontSize: 12, rowH: [0.42, 1.0, 2.45, 1.0] });
  foot(s, 5, "1장 1.2, 3장 3.1, 2장 2.2");
  s.addNotes("RW는 입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포이다. H2-1~H2-4는 특성을 가장 강하게 넣은 L5와 특성이 없는 L1을 비교한다."); }

// 6 새로운 점과 기여
{ const s = S(); head(s, ["새로운 점과 기여", "관련 연구는 아래 다섯 가지 가운데 일부만 다뤘고, 본 연구는 다섯 가지를 함께 다뤘다."], "질문과 기여");
  const o = "○", x = "×";
  table(s, [["연구", "TSFM", "금융 수익률", "합성 데이터 진단", "예측구간의 캘리브레이션", "재학습 없는 보정"],
    ["Re(Visiting) TSFMs in Finance (2025)", o, o, x, x, x],
    ["Pretrained TSFMs for Financial Return Forecasting (2026)", o, o, x, x, x],
    ["FinStressTS (KDD 2026)", x, "합성", o, x, x],
    ["CQR (NeurIPS 2019), 적응형 콘포멀 예측 (NeurIPS 2021)", x, "-", x, o, o],
    [{ text: "본 연구", options: { bold: true, color: C.navy, fill: { color: C.light } } }, ...[o, o, o, o, o].map(t => ({ text: t, options: { bold: true, color: C.navy, align: "center", fill: { color: C.light } } }))]],
    { x: 0.45, y: 1.68, w: 12.43, colW: [4.9, 1.35, 1.35, 1.5, 1.85, 1.48], fontSize: 11, center: [1, 2, 3, 4, 5], rowH: 0.32, margin: [2, 6, 2, 6] });
  [["새로운 점 1 (RQ1)", "금융 수익률에서 TSFM 예측구간의 캘리브레이션 평가", "점 예측만 평가했다.", "80% 예측구간의 캘리브레이션 오차를 평가했다.", "TSFM의 예측구간은 쓰기 전에 확인해야 한다는 근거"],
   ["새로운 점 2 (RQ2)", "금융 특성별 합성 데이터로 TSFM 오차의 요인 진단", "처음부터 학습한 모델만 진단했다.", "TSFM에 적용해 오차가 특성 때문인지, 모델과 입력 때문인지 나눴다.", "점검할 때 먼저 볼 곳은 모델과 입력 설정"],
   ["새로운 점 3 (RQ3)", "TSFM 예측구간의 재학습 없는 보정과 그 비용", "TSFM과 금융 수익률에는 적용하지 않았다.", "재학습 없이 보정하고, 늘어난 구간 폭을 오라클 모형과 비교했다.", "재학습 없이 고치는 방법과 늘어나는 폭"]].forEach(([n, t, pre, ours, contrib], i) => {
    const x = 0.45 + i * 4.2, y = 4.2, w = 4.03;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 2.68, fill: { color: "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.82, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText([{ text: n, options: { fontSize: 11, color: "C9D6EA", breakLine: true } }, { text: t, options: { fontSize: 13.5, bold: true, color: "FFFFFF" } }], { x: x + 0.15, y, w: w - 0.3, h: 0.82, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    [["기존 연구", pre, C.gray], ["본 연구", ours, C.blue], ["기여", contrib, C.green]].forEach(([lab, txt, col], k) => { const yy = y + 0.9 + k * 0.6;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.15, y: yy + 0.04, w: 0.85, h: 0.3, rectRadius: 0.06, fill: { color: col }, line: { color: col } });
      s.addText(lab, { x: x + 0.15, y: yy + 0.04, w: 0.85, h: 0.3, fontFace: F, fontSize: 10.5, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
      s.addText(txt, { x: x + 1.1, y: yy - 0.02, w: w - 1.25, h: 0.62, fontFace: F, fontSize: 11.5, bold: k === 2, color: k === 2 ? C.navy : C.text, valign: "top", margin: 0, isTextBox: true }); }); });
  foot(s, 6, "1장 1.1, 1.3, 표 1-1");
  s.addNotes("오라클 모형은 연구 설계의 예측 방법(10쪽)에서 설명한다. 여기서 물으면 뒤에서 설명드리겠다고 답한다."); }

// 7 실험 개요
{ const s = S(); head(s, ["실험 개요", "합성 데이터와 실제 주식에 같은 절차를 적용해, 두 결과를 그대로 비교할 수 있게 했다."], "연구 설계");
  fit(s, "figs/v6/fig3_1_실험흐름.png", 0.45, 1.7, 6.6, 5.15);
  lbox(s, 7.3, 1.75, 5.58, 2.35, "합성 데이터", ["금융 특성을 하나씩만 넣은 데이터이다.", "17개 시나리오, 시나리오마다 시계열 100개", "시나리오와 실험 조건마다 평가일 6,000일"]);
  lbox(s, 7.3, 4.3, 5.58, 2.55, "실제 주식", ["미국 5종목: AAPL, AMZN, GOOG, JPM, META", "한국 5종목: 삼성전자, SK하이닉스, 현대차, 한국전력, 현대모비스", "평가 기간 2017년 1월 ~ 2026년 9월, 평가일 17,700일"]);
  foot(s, 7, "3장 3.2, 3.3, 그림 3-1, 표 3-3");
  s.addNotes("미국 종목은 같은 TSFM의 점 예측을 평가한 선행연구와 같게 했다. 한국 종목은 평가를 시작한 2017년 1월 2일의 시가총액 순으로 골랐다. 현재 시가총액으로 고르면 그동안 크게 성장한 종목만 들어가기 때문이다."); }

// 8 합성 데이터: 만드는 방법
{ const s = S(); head(s, ["합성 데이터를 만드는 방법", "실제 주가로는 특성 하나의 영향을 따로 볼 수 없어, 특성을 하나씩만 넣은 합성 데이터를 만들었다."], "연구 설계");
  [["① 강도 측정", ["실제 10종목에서 특성마다 강도를 측정했다."]],
   ["② 강도 단계", ["L1: 특성 없음", "L2: L1과 L3의 중간", "L3: 가장 약한 종목", "L4: 중간 종목", "L5: 가장 강한 종목"]],
   ["③ 생성", ["특성을 하나씩만 넣어 만들었다.", "같은 번호의 시계열은 모든 시나리오에서 같은 난수를 썼다."]],
   ["④ 조정", ["모든 시나리오의 평균과 표준편차를 같게 맞췄다."]]].forEach(([t, d], i) => {
    const x = 0.45 + i * 3.15;
    lbox(s, x, 1.8, 2.95, 2.75, t, d, 12.5);
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.97, y: 3.0, w: 0.16, h: 0.3, fill: { color: C.blue }, line: { color: C.blue } }); });
  bcard(s, 0.45, 4.75, 6.1, 1.3, "L1(특성 없는 기준 데이터)", ["평균 0, 표준편차 2.11%인 정규분포에서 날마다 독립으로 뽑았다.", "2.11%는 실제 10종목 표준편차의 중간값이다."], 12.5);
  bcard(s, 6.78, 4.75, 6.1, 1.3, "시나리오", ["L1 하나 + 네 특성 × L2~L5 = 17개", "시나리오마다 시계열 100개(각 532일)"], 12.5);
  band(s, 6.22, "평균과 표준편차가 같으므로, L1과의 캘리브레이션 오차 차이는 특성 때문에만 생긴다.");
  foot(s, 8, "3장 3.3.1");
  s.addNotes("시계열 하나는 532일이며, 처음 200일은 생성 초기값의 영향이 남아 버리고 나머지를 입력 252일과 평가 단위 80일로 썼다. 가격을 입력하는 조건에는 시작 가격 100에 로그수익률을 누적한 가격을 썼다."); }

// 9 합성 데이터: 특성별 생성
{ const s = S(); head(s, "특성별로 바꾼 것", "연구 설계");
  table(s, [["특성", "만든 모형", "강도로 바꾼 값", "고정한 것"],
    ["군집", "GARCH(1,1)", "α + β\n큰 변동이 얼마나 오래 이어지는지(1에 가까울수록 오래)", "α와 β의 비는 1 : 9"],
    ["두꺼운 꼬리", "분산을 맞춘 t분포", "자유도\n작을수록 극단값이 많음", "일별 표준편차는 날마다 같게"],
    ["전환 빈도", "두 국면의 마르코프 전환", "국면이 바뀌는 빈도", "전환 크기는 L4 수준\nL5는 빈도를 실제의 두 배로"],
    ["전환 크기", "두 국면의 마르코프 전환", "두 국면의 표준편차 비", "전환 빈도는 L4 수준"]],
    { x: 0.45, y: 1.75, w: 7.6, colW: [1.3, 1.75, 2.75, 1.8], fontSize: 11.5, boldFirst: true, rowH: [0.4, 0.95, 0.75, 0.85, 0.7] });
  s.addText(para("강도는 실제 10종목에서 추정했다. 군집과 꼬리는 GARCH-t 모형으로, 국면 전환은 마르코프 전환 모형으로 추정했다.", 7.6, 11.5, {}, true), { x: 0.45, y: 5.6, w: 7.6, h: 0.6, fontFace: F, fontSize: 11.5, color: C.gray, margin: 0, isTextBox: true });
  fit(s, "figs/v6/fig3_4_합성특성.png", 8.25, 1.65, 4.63, 5.25);
  foot(s, 9, "2장 2.1.2, 3장 3.3.1, 그림 3-4");
  s.addNotes("오른쪽 그림: (가) 군집 L5의 일별 표준편차, (나) L1과 꼬리 L5의 분포(로그 눈금), (다) 전환 빈도 L4와 L5, (라) 전환 크기 L2와 L5. 회색 점선은 L1(날마다 2.11%)이다. 전환 빈도는 실제 주식에서 관측이 드물어 L5만 빈도를 두 배로 늘렸다."); }

// 10 예측 방법
{ const s = S(); head(s, ["예측 방법", "TSFM 4종에 입력 조건 4개를 조합한 16개 실험 조건에서 다음 날 로그수익률의 분포를 예측했다."], "연구 설계");
  stat(s, 0.45, 1.8, 2.0, 1.2, "4종", "TSFM");
  s.addText("×", { x: 2.45, y: 1.8, w: 0.4, h: 1.2, fontFace: F, fontSize: 24, bold: true, color: C.gray, align: "center", valign: "middle", margin: 0, isTextBox: true });
  stat(s, 2.85, 1.8, 2.0, 1.2, "4개", "입력 조건");
  s.addText("=", { x: 4.85, y: 1.8, w: 0.4, h: 1.2, fontFace: F, fontSize: 24, bold: true, color: C.gray, align: "center", valign: "middle", margin: 0, isTextBox: true });
  stat(s, 5.25, 1.8, 2.0, 1.2, "16개", "실험 조건");
  lbox(s, 0.45, 3.2, 3.3, 3.65, "TSFM 4종", ["Chronos-T5", "Chronos-2", "TimesFM", "Moirai", "모두 제로샷으로 썼다."]);
  lbox(s, 3.95, 3.2, 3.3, 3.65, "입력 조건 4개", ["입력 길이: 21일(한\u00A0달), 252일(1년)", "입력 형태: 로그수익률, 가격", "가격을 넣으면 낸 분위수를 로그수익률로 바꿔 평가했다."]);
  lbox(s, 7.5, 1.8, 5.38, 1.6, "RW (21일, 252일)", ["입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포", "H1에서 TSFM과 비교하는 기준이다."], 12, C.blue);
  lbox(s, 7.5, 3.55, 5.38, 1.5, "GARCH-t (252일)", ["군집과 두꺼운 꼬리를 직접 담은 금융 모형", "비교용으로 함께 보였고, 가설 판정에는 쓰지 않았다."], 12, C.blue);
  lbox(s, 7.5, 5.2, 5.38, 1.65, "오라클 모형 (합성 데이터만)", ["데이터를 만든 분포를 아는 모형으로, 실제값이 80% 들어가는 구간을 낸다.", "평가 절차 검증과 보정 후 구간 폭 비교의 기준이다."], 12, C.green);
  foot(s, 10, "3장 3.4");
  s.addNotes("기준 모형 3개 조건을 더하면 실험 조건은 19개이다. GARCH(1,1)은 관측치가 적으면 추정이 크게 치우쳐 252일 입력에서만 썼다. 실험 중 바꾼 설정은 Chronos-T5의 표본 추출 설정 하나로, 기본 설정이 분포의 양 끝을 잘라 구간이 비정상적으로 좁아져 제한을 풀고 다시 예측했다."); }

// 11 보정과 평가 단위
{ const s = S(); head(s, ["보정과 평가 단위", "보정은 모델을 그대로 두고, 지난날 실제값이 구간을 벗어난 정도에 따라 구간의 폭을 날마다 조정한다."], "연구 설계");
  fit(s, "figs/v6/fig2_1_적응형콘포멀.png", 0.45, 1.7, 7.2, 3.15);
  lbox(s, 7.9, 1.75, 4.98, 3.1, "적응형 콘포멀 예측", ["벗어난 날이 많으면 구간을 넓히고, 적으면 좁힌다.", "오래 보면 구간 밖 비율이 20%에 가까워진다.", "TSFM, 기준 모형, 오라클 모형에 같은 방법을 썼다."]);
  fit(s, "figs/v6/fig3_2_평가단위.png", 0.45, 5.0, 7.2, 1.9);
  lbox(s, 7.9, 5.0, 4.98, 1.85, "평가 단위 80일", ["처음 20일은 보정에 쓸 기록만 모으고, 뒤 60일에서 평가한다.", "보정 전 구간과 보정 후 구간을 같은 60일에서 비교한다."]);
  foot(s, 11, "2장 2.5, 3장 3.2, 3.5, 그림 2-1, 그림 3-2");
  s.addNotes("80일은 새 모델의 예측구간을 약 한 달 지켜보며 보정 기록을 모은 뒤, 한 분기 동안 쓰고 점검하는 상황을 가정한 것이다. 이 길이는 최적화하지 않았다. 그림 2-1 (나)는 표준편차가 모델이 본 것의 1.5배인 가상 자료로, 실제값이 들어간 비율이 모델 구간에서 65.0%, 보정한 구간에서 80.0%이다."); }

// 12 평가 방법
{ const s = S(); head(s, "평가 지표와 가설 판정", "연구 설계");
  lbox(s, 0.45, 1.75, 4.0, 1.95, "캘리브레이션 오차", ["RQ1~RQ3: 실제값이 80% 구간에 들어갔는지", "허용 범위: 크기 2%p"], 12.5);
  lbox(s, 4.66, 1.75, 4.0, 1.95, "분위수 손실", ["H1: 예측 분포 전체의 정확도", "RW보다 몇 % 작은지로 비교, 허용 범위 2%"], 12.5);
  lbox(s, 8.87, 1.75, 4.01, 1.95, "구간 폭", ["RQ3: 보정 후 구간이 얼마나 넓은지", "오라클 모형의 구간과 비교"], 12.5);
  table(s, [["가설", "비교", "검정"],
    ["H1", "TSFM과 RW의 분위수 손실", "달력 월별 평균 차이의 t검정"],
    ["H2-1~H2-4", "같은 시계열의 L1과 L5", "Wilcoxon 부호순위 검정"],
    ["H2-5", "네 특성(L4와 L5의 평균)", "Friedman 검정"],
    ["H3", "보정 후 캘리브레이션 오차", "동등성 검정(90% 신뢰구간)"]],
    { x: 0.45, y: 3.95, w: 7.1, colW: [1.4, 2.95, 2.75], fontSize: 12, boldFirst: true, rowH: 0.5 });
  lbox(s, 7.8, 3.95, 5.08, 2.9, "판정", ["유의하고 허용 범위를 넘으면 지지, 유의하나 범위 안이면 유의하나 작음, 반대로 유의하면 반대 방향", "유의수준 5%, 16개 조건의 반복 검정은 Holm 방법으로 보정", "2%p는 구간 밖 비율이 목표 20%에서 18~22%로 달라지는 크기"], 12);
  foot(s, 12, "3장 3.6, 표 3-4");
  s.addNotes("허용 범위는 실무에서 의미가 있다고 볼 가장 작은 차이로 실험 전에 정했다(Lakens 2017). 평가일이 많으면 의미 없는 작은 차이도 유의하게 나오기 때문이다. 합성 데이터는 시나리오와 실험 조건마다 6,000일을 평가하므로 캘리브레이션 오차의 표준오차가 약 0.5%p이고, 2%p는 그 네 배 가까이 된다. H2-5는 전환 빈도 L5가 실제보다 빈도를 두 배로 키운 단계라 L4와 평균을 냈다."); }

pres.writeFile({ fileName: OUT }).then(f => { console.log("wrote", f); const cp = require("child_process"); cp.execSync(`python3 gen/deck/korean_wrap.py "${OUT}"`, { stdio: "inherit" }); try { cp.execSync(`zip -dq "${OUT}" "*/"`); } catch (e) {} });
