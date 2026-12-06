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
const OUT = "발표/석사학위논문_심사발표_v20_앞부분.pptx";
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
  [["01", "핵심 개념", "TSFM과 80% 예측구간, 캘리브레이션 오차와 지표로 쓴 이유, 금융 특성", "3~5쪽"],
   ["02", "연구 질문과 기여", "연구 질문과 가설, 새로운 점과 기여", "6~7쪽"],
   ["03", "연구 설계", "실험 개요, 합성 데이터, 예측과 보정, 평가 방법", "8~12쪽"],
   ["04", "실험 결과", "RQ1 캘리브레이션 평가, RQ2 오차의 요인, RQ3 보정의 효과", "13~16쪽"],
   ["05", "결론", "결론, 선행연구와의 관계, 한계와 향후 연구", "17~19쪽"]].forEach(([no, t, d, pg], i) => { const y = 1.8 + i * 0.98;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y, w: 0.75, h: 0.78, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(no, { x: 0.8, y, w: 0.75, h: 0.78, fontFace: F, fontSize: 19, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addShape(pres.shapes.RECTANGLE, { x: 1.65, y, w: 10.85, h: 0.78, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, fontSize: 17, color: C.navy, breakLine: true } }, { text: d, options: { fontSize: 12.5, color: C.gray } }], { x: 1.85, y, w: 9.2, h: 0.78, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    s.addText(pg, { x: 11.0, y, w: 1.35, h: 0.78, fontFace: F, fontSize: 12.5, color: C.blue, bold: true, align: "right", valign: "middle", margin: 0, isTextBox: true }); });
  foot(s, 1, "1장 1.4"); }

// 3 TSFM과 80% 예측구간
{ const s = S(); head(s, ["TSFM과 80% 예측구간", "TSFM은 다음 값의 확률분포를 분위수로 내므로, 다시 학습하지 않아도 80% 예측구간을 만들 수 있다."], "핵심 개념");
  fit(s, "발표/v20/figs/s_tsfm_구간.png", 0.45, 1.75, 7.6, 4.9);
  side(s, 8.35, 1.9, 4.53, 4.9, [
    "TSFM(시계열 파운데이션 모델)은 여러 분야의 대규모 시계열로 미리 학습해 둔 모델로, 예측할 데이터로 다시 학습하지 않고 과거 값만 넣어 예측한다(제로샷 예측).",
    "본 연구는 Chronos-T5, Chronos-2, TimesFM, Moirai의 네 모델을 썼다.",
    "실제값이 0.1 분위수 아래로 나올 확률은 10%, 0.9 분위수 아래로 나올 확률은 90%이므로, 둘 사이는 실제값이 80% 확률로 들어간다고 모델이 내놓은 구간이다."], null, 14.5);
  foot(s, 3, "1장 1.1, 2장 2.2");
  s.addNotes("네 모델은 출력 형태가 달라(분위수 9개, 표본, 분위수 21개) 모두 0.1~0.9 분위수 9개로 맞췄다. 그림은 개념도이며 실제 예측값이 아니다."); }

// 4 캘리브레이션 오차
{ const s = S(); head(s, ["캘리브레이션 오차와 지표로 쓴 이유", "예측구간을 믿고 쓰려면 실제값이 약속한 비율만큼 들어가야 하며, 본 연구는 이를 캘리브레이션 오차로 쟀다."], "핵심 개념");
  fit(s, "발표/v19/figs/s03_구간예시.png", 0.45, 1.7, 12.43, 2.55);
  card(s, 0.45, 4.45, 5.6, 2.4, "정의", "캘리브레이션 오차 = 실제값이 구간에 들어간 비율 − 80%\n음수면 실제값이 덜 들어간 것이고, 양수면 더 들어간 것이다.\n크기가 2%p 이내이면 허용 범위 안으로 보았다.", 14);
  card(s, 6.25, 4.45, 6.63, 2.4, "주지표로 쓴 이유", `TSFM 평가에 흔히 쓰는 분위수 손실(WQL)은 예측 분포 전체가 실제값에 얼마나 가까운지를 하나의 값으로 보여 줄 뿐이라, 이 값이 작아도 80% 구간에 실제값이 80% 들어간다는 보장은 없다.\n최근 TSFM 연구들도 캘리브레이션을 따로 재야 한다고 보았다[${R.adler}, ${R.decker}, ${R.michael}].`, 14);
  foot(s, 4, "2장 2.3", []);
  s.addNotes("그림은 같은 분포에서 구간 폭만 바꾼 예시이다. 구간이 좁으면 실제값이 48%만, 넓으면 99%가 들어간다. 허용 범위 2%p는 구간 밖 비율이 목표 20%에서 18~22%로 달라지는 크기이며, 근거는 평가 방법에서 다시 설명한다."); }

// 5 금융 특성
{ const s = S(); head(s, ["금융 특성", "금융 수익률에는 군집, 두꺼운 꼬리, 국면 전환이 함께 나타난다."], "핵심 개념");
  fit(s, "figs/v6/fig3_3_AAPL_특성.png", 0.45, 1.7, 6.3, 4.65);
  s.addText("AAPL(2019년 7월~2021년 6월). 2020년 3월 전후에 극단적인 수익률(빨간 점), 높은 변동성, 고변동성 국면(분홍)이 함께 나타났다.", { x: 0.45, y: 6.38, w: 6.3, h: 0.5, fontFace: F, fontSize: 11, color: C.gray, margin: 0, isTextBox: true });
  [["군집", "변동이 큰 날이 몰려서 나타난다. GARCH(1,1) 모형으로 나타내며, α + β가 클수록 큰 변동이 오래 이어진다."],
   ["두꺼운 꼬리", "극단값이 정규분포보다 자주 나온다. t분포로 나타내며, 자유도가 작을수록 꼬리가 두껍다."],
   ["국면 전환", "변동성이 낮은 시기와 높은 시기가 번갈아 나타난다. 마르코프 전환 모형으로 나타내며, 국면이 바뀌는 빈도(전환 빈도)와 두 국면의 표준편차 비(전환 크기)를 따로 보았다."]].forEach(([t, d], i) =>
    card(s, 7.0, 1.75 + i * 1.72, 5.88, 1.6, t, d, 13.5));
  foot(s, 5, "1장 1.1, 2장 2.1.2, 그림 3-3"); }

// 6 연구 질문과 가설
{ const s = S(); head(s, "연구 질문과 가설", "질문과 기여");
  table(s, [["연구 질문", "가설", "세운 근거"],
    ["RQ1. TSFM이 예측한 확률분포의 80% 예측구간에 실제값이 80% 확률로 들어가는가?", "H1: 실제 주식에서 TSFM의 분포 정확도는 RW보다 높다.", "구간이 맞아도 분포 전체는 틀릴 수 있어, 분포 정확도를 가장 단순한 분포 예측인 RW와 비교했다."],
    ["RQ2. 캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "H2-1: 군집이 강해질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-2: 꼬리가 두꺼워질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-3: 국면 전환이 많이 발생할수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-4: 국면 전환의 크기가 클수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-5: 금융 특성마다 캘리브레이션 오차는 다르다.", `금융 특성이 예측을 어렵게 한다는 연구[${R.sun}]는 처음부터 학습한 모델만 다뤘다. TSFM의 사전학습 데이터에서 금융 분야는 관측치의 약 0.1%이고, 개별 주식의 주가는 없다[${R.woo}].`],
    ["RQ3. TSFM 예측에 보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가?", "H3: 적응형 콘포멀 예측으로 보정하면 캘리브레이션 오차가 허용 범위(2%p) 안으로 들어간다.", "TSFM은 제로샷으로 쓰고 사용자가 금융 데이터로 다시 학습하기 어려워, 예측은 그대로 두고 구간만 고치는 보정을 썼다."]],
    { x: 0.45, y: 1.75, w: 12.43, colW: [3.4, 5.35, 3.68], fontSize: 12, rowH: [0.42, 1.0, 2.45, 1.0] });
  foot(s, 6, "1장 1.2, 3장 3.1, 2장 2.2");
  s.addNotes("RW는 입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포이다. H2-1~H2-4는 특성을 가장 강하게 넣은 L5와 특성이 없는 L1을 비교한다."); }

// 7 새로운 점과 기여
{ const s = S(); head(s, "새로운 점과 기여", "질문과 기여");
  const o = "○", x = "×";
  table(s, [["연구", "사전학습 TSFM", "금융 수익률", "합성 데이터 진단", "예측구간의 캘리브레이션", "재학습 없는 보정"],
    [`94개 국가와 지역의 수익률 평가[${R.rahimikia}]`, o, o, x, x, x],
    [`미국 5종목의 수익률 평가[${R.noguer}]`, o, o, x, x, x],
    [`FinStressTS[${R.sun}]`, x, "합성", o, x, x],
    [`CQR[${R.romano}], 적응형 콘포멀 예측[${R.gibbs}]`, x, "-", x, o, o],
    [{ text: "본 연구", options: { bold: true, color: C.navy, fill: { color: C.light } } }, ...[o, o, o, o, o].map(t => ({ text: t, options: { bold: true, color: C.navy, align: "center", fill: { color: C.light } } }))]],
    { x: 0.45, y: 1.7, w: 12.43, colW: [3.9, 1.6, 1.6, 1.75, 2.0, 1.58], fontSize: 12.5, center: [1, 2, 3, 4, 5], rowH: 0.38 });
  table(s, [["", "새로운 점", "기여"],
    ["RQ1", "사전학습 TSFM의 예측구간을 금융 수익률에서 캘리브레이션 오차로 평가했다. 선행연구는 점 예측만 평가했다.", "TSFM의 예측구간은 쓰기 전에 확인해야 한다는 근거"],
    ["RQ2", "금융 특성을 하나씩 넣은 합성 데이터 진단을 사전학습 TSFM에 적용했다. FinStressTS는 처음부터 학습한 모델을 진단했다.", "예측구간을 점검할 때 먼저 볼 곳은 모델과 입력 설정이라는 것"],
    ["RQ3", "재학습 없는 보정을 TSFM의 금융 수익률 예측구간에 적용하고, 늘어난 폭을 오라클 모형과 비교했다.", "재학습 없이 예측구간을 고치는 방법과 그 비용"]],
    { x: 0.45, y: 4.2, w: 12.43, colW: [0.9, 7.33, 4.2], fontSize: 12.5, boldFirst: true, rowH: [0.38, 0.75, 0.75, 0.75] });
  foot(s, 7, "1장 1.1, 1.3, 표 1-1"); }

pres.writeFile({ fileName: OUT }).then(f => { console.log("wrote", f); });
