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
const TOTAL = 19;
const OUT = "발표/석사학위논문_심사발표_v20.4_앞부분.pptx";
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
  if (lead) s.addText(lead, { x: 0.45, y: 0.99, w: 12.43, h: 0.52, fontFace: F, fontSize: 14.5, color: C.text, valign: "middle", margin: 0, isTextBox: true });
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
function side(s, x, y, w, h, lines, ans, fs) { fs = fs || 15;
  const runs = lines.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < lines.length - 1, paraSpaceAfter: 14 } }));
  s.addText(runs, { x, y, w, h: h - (ans ? 1.35 : 0), fontFace: F, fontSize: fs, color: C.text, valign: "top", margin: 0, isTextBox: true });
  if (ans) { s.addShape(pres.shapes.RECTANGLE, { x, y: y + h - 1.2, w, h: 1.2, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(ans, { x: x + 0.15, y: y + h - 1.2, w: w - 0.3, h: 1.2, fontFace: F, fontSize: 13.5, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true }); }
}
function table(s, rows, opt) {
  const hdr = rows[0].map(t => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: C.navy }, align: "center", valign: "middle" } }));
  const body = rows.slice(1).map((r, ri) => r.map((t, ci) => (typeof t === "object" ? Object.assign({ options: { valign: "middle" } }, t)
    : { text: t, options: { valign: "middle", align: opt.center && opt.center.includes(ci) ? "center" : "left", fill: { color: ri % 2 ? "F7F8FA" : "FFFFFF" }, bold: ci === 0 && opt.boldFirst } })));
  const o = Object.assign({ fontFace: F, fontSize: 13, color: C.text, border: { type: "solid", pt: 0.5, color: C.line }, margin: [4, 6, 4, 6] }, opt); delete o.center; delete o.boldFirst;
  s.addTable([hdr, ...body], o);
}
function stat(s, x, y, w, h, num, label) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  s.addText([{ text: num, options: { bold: true, color: C.navy, fontSize: 26, breakLine: true } }, { text: label, options: { color: C.text, fontSize: 12.5 } }], { x: x + 0.1, y, w: w - 0.2, h, fontFace: F, align: "center", valign: "middle", margin: 0, isTextBox: true });
}
function card(s, x, y, w, h, title, body, fs) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  s.addText([{ text: title, options: { bold: true, color: C.navy, fontSize: (fs || 15) + 1, breakLine: true, paraSpaceAfter: 8 } }, { text: body, options: { color: C.text, fontSize: fs || 15 } }],
    { x: x + 0.22, y: y + 0.15, w: w - 0.44, h: h - 0.3, fontFace: F, valign: "top", margin: 0, isTextBox: true });
}
// 제목 + 불릿 상자
function bcard(s, x, y, w, h, title, items, fs) { fs = fs || 13;
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  const runs = [{ text: title, options: { bold: true, color: C.navy, fontSize: fs + 1.5, breakLine: true, paraSpaceAfter: 6 } }];
  items.forEach((t, i) => runs.push({ text: t, options: { bullet: { indent: 13 }, breakLine: i < items.length - 1, paraSpaceAfter: 5 } }));
  s.addText(runs, { x: x + 0.2, y: y + 0.13, w: w - 0.4, h: h - 0.26, fontFace: F, fontSize: fs, color: C.text, valign: "top", margin: 0, isTextBox: true });
}
function band(s, y, text) {
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y, w: 12.43, h: 0.62, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText(text, { x: 0.65, y, w: 12.0, h: 0.62, fontFace: F, fontSize: 15, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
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
   ["03", "연구 설계", "실험 개요, 합성 데이터, 예측과 보정, 평가 방법", "7~11쪽"],
   ["04", "실험 결과", "RQ1 캘리브레이션 평가, RQ2 오차의 요인, RQ3 보정의 효과", "12~15쪽"],
   ["05", "결론", "결론, 선행연구와의 관계, 한계와 향후 연구", "16~18쪽"]].forEach(([no, t, d, pg], i) => { const y = 1.8 + i * 0.98;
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
  const bl = (arr) => ({ text: arr.map((t, i) => ({ text: t, options: { bullet: { indent: 11 }, breakLine: i < arr.length - 1 } })), options: { valign: "middle" } });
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
  table(s, [["연구", "사전학습 TSFM", "금융 수익률", "합성 데이터 진단", "예측구간의 캘리브레이션", "재학습 없는 보정"],
    ["Re(Visiting) TSFMs in Finance (2025)", o, o, x, x, x],
    ["Pretrained TSFMs for Financial Return Forecasting (2026)", o, o, x, x, x],
    ["FinStressTS (KDD 2026)", x, "합성", o, x, x],
    ["CQR (NeurIPS 2019), 적응형 콘포멀 예측 (NeurIPS 2021)", x, "-", x, o, o],
    [{ text: "본 연구", options: { bold: true, color: C.navy, fill: { color: C.light } } }, ...[o, o, o, o, o].map(t => ({ text: t, options: { bold: true, color: C.navy, align: "center", fill: { color: C.light } } }))]],
    { x: 0.45, y: 1.68, w: 12.43, colW: [4.9, 1.35, 1.35, 1.5, 1.85, 1.48], fontSize: 11, center: [1, 2, 3, 4, 5], rowH: 0.32, margin: [2, 6, 2, 6] });
  [["새로운 점 1 (RQ1)", "금융 수익률에서 TSFM 예측구간의 캘리브레이션 평가", "점 예측만 평가했다.", "80% 예측구간의 캘리브레이션 오차를 평가했다.", "TSFM의 예측구간은 쓰기 전에 확인해야 한다는 근거"],
   ["새로운 점 2 (RQ2)", "금융 특성별 합성 데이터로 TSFM 오차의 요인 진단", "처음부터 학습한 모델만 진단했다.", "사전학습 TSFM에 적용해 오차가 특성 때문인지, 모델과 입력 때문인지 나눴다.", "점검할 때 먼저 볼 곳은 모델과 입력 설정"],
   ["새로운 점 3 (RQ3)", "TSFM 예측구간의 재학습 없는 보정과 그 비용", "TSFM과 금융 수익률에는 적용하지 않았다.", "재학습 없이 보정하고, 늘어난 폭을 오라클 모형과 비교했다.", "재학습 없이 고치는 방법과 늘어나는 폭"]].forEach(([n, t, pre, ours, contrib], i) => {
    const x = 0.45 + i * 4.2, y = 4.2, w = 4.03;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 2.68, fill: { color: "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.82, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText([{ text: n, options: { fontSize: 11, color: "C9D6EA", breakLine: true } }, { text: t, options: { fontSize: 13.5, bold: true, color: "FFFFFF" } }], { x: x + 0.15, y, w: w - 0.3, h: 0.82, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    [["기존 연구", pre, C.gray], ["본 연구", ours, C.blue], ["기여", contrib, C.green]].forEach(([lab, txt, col], k) => { const yy = y + 0.9 + k * 0.6;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.15, y: yy + 0.04, w: 0.85, h: 0.3, rectRadius: 0.06, fill: { color: col }, line: { color: col } });
      s.addText(lab, { x: x + 0.15, y: yy + 0.04, w: 0.85, h: 0.3, fontFace: F, fontSize: 10.5, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
      s.addText(txt, { x: x + 1.1, y: yy - 0.02, w: w - 1.25, h: 0.62, fontFace: F, fontSize: 11.5, bold: k === 2, color: k === 2 ? C.navy : C.text, valign: "top", margin: 0, isTextBox: true }); }); });
  foot(s, 6, "1장 1.1, 1.3, 표 1-1"); }

pres.writeFile({ fileName: OUT }).then(f => { console.log("wrote", f); const cp = require("child_process"); cp.execSync(`python3 gen/deck/korean_wrap.py "${OUT}"`, { stdio: "inherit" }); try { cp.execSync(`zip -dq "${OUT}" "*/"`); } catch (e) {} });
