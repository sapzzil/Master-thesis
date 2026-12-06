// 발표 v19.1(304차): v19에 목차와 장마다 짧은 제목을 되살리고, 주장 문장은 제목 아래 리드로 내림.
// 발표 v19(304차): 구조를 다시 잡음. 제목 = 그 장의 주장 한 문장(원고 문장 그대로), 아래는 그림이나 표,
// 글은 옆에 세 줄까지(끝맺은 짧은 문장), 더 할 말은 슬라이드 노트에. 설계 장은 평범한 제목.
// 실행: node gen/deck/deck_v19.js (05_논문작성에서)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "김승민";
pres.title = "석사학위논문 심사 발표";
const F = "Malgun Gothic";
const C = { navy: "1D3461", blue: "2F62B0", light: "DDE6F1", panel: "F1F2F4", green: "2E7D4F", greenL: "EAF5E1", red: "C0392B", gray: "6B7280", line: "C9CED6", text: "222222" };
const NAV = ["배경", "연구 설계", "RQ1", "RQ2", "RQ3", "결론"];
const TOTAL = 28;
const OUT = "발표/석사학위논문_심사발표_v19.1.pptx";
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
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.3 + i * 0.77, y: 0.18, w: 0.72, h: 0.3, rectRadius: 0.07, fill: { color: on ? C.navy : "F3F4F6" }, line: { color: on ? C.navy : "E5E7EB", width: 0.5 } });
    s.addText(t, { x: 8.3 + i * 0.77, y: 0.18, w: 0.72, h: 0.3, fontFace: F, fontSize: 9, bold: on, color: on ? "FFFFFF" : "9CA3AF", align: "center", valign: "middle", margin: 0, isTextBox: true }); });
  s.addText(title, { x: 0.45, y: 0.5, w: 7.7, h: 0.48, fontFace: F, fontSize: 22, bold: true, color: C.navy, valign: "middle", margin: 0, isTextBox: true });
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
  [["01", "배경", "선행연구, 예측구간과 캘리브레이션 오차, 금융 특성, 새로운 점, 연구 질문과 가설, 기여", "3~8쪽"],
   ["02", "연구 설계", "실험 개요, 합성 데이터, 실제 주식, 예측 방법, 보정과 평가 단위, 평가 방법", "9~15쪽"],
   ["03", "RQ1  예측구간의 캘리브레이션", "특성이 없는 합성 데이터, 실제 주식, RW와 비교한 분포 정확도", "16~18쪽"],
   ["04", "RQ2  캘리브레이션 오차의 요인", "특성의 강도, 꼬리가 반대 방향인 이유, 특성 사이 비교, 실제 주식과 합성 데이터, 오차의 요인", "19~23쪽"],
   ["05", "RQ3  보정의 효과", "보정 후 캘리브레이션 오차, 보정 후 구간 폭", "24~25쪽"],
   ["06", "결론", "질문별 답과 실무적 의미, 한계와 향후 연구", "26~27쪽"]].forEach(([no, t, d, pg], i) => { const y = 1.75 + i * 0.85;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y, w: 0.7, h: 0.68, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(no, { x: 0.8, y, w: 0.7, h: 0.68, fontFace: F, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addShape(pres.shapes.RECTANGLE, { x: 1.6, y, w: 10.9, h: 0.68, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, fontSize: 16, color: C.navy, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.gray } }], { x: 1.8, y, w: 9.2, h: 0.68, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    s.addText(pg, { x: 11.0, y, w: 1.35, h: 0.68, fontFace: F, fontSize: 12, color: C.blue, bold: true, align: "right", valign: "middle", margin: 0, isTextBox: true }); });
  foot(s, 1, "1장 1.4"); }
// 2 선행연구
{ const s = S(); head(s, ["TSFM과 선행연구", "TSFM으로 주식 수익률을 예측한 연구들은 점 예측만 평가했고, 예측구간은 평가하지 않았다."], "배경");
  card(s, 0.45, 1.8, 12.43, 1.15, "시계열 파운데이션 모델(TSFM)", "대규모 시계열 데이터로 미리 학습해 두어, 예측할 데이터로 다시 학습하지 않고도 예측을 낸다(제로샷 예측). 예: Chronos, TimesFM, Moirai");
  card(s, 0.45, 3.2, 6.1, 1.7, `94개 국가와 지역의 일별 초과수익률[${R.rahimikia}]`, "제로샷 TSFM이 CatBoost, LightGBM 같은 앙상블 모형보다 성능이 낮았다.");
  card(s, 6.78, 3.2, 6.1, 1.7, `미국 5종목[${R.noguer}]`, "처음부터 학습한 딥러닝 모델보다는 나았지만, 랜덤워크보다 유의하게 나은 과제는 10개 가운데 2개뿐이었다.");
  band(s, 5.2, "두 연구의 결과는 무엇과 비교하느냐에 따라 달랐다.");
  foot(s, 2, "1장 1.1");
  s.addNotes("랜덤워크는 값이 변하지 않는다고 예측하는 점 예측 기준이다."); }

// 3 예측구간이 맞아야 하는 이유
{ const s = S(); head(s, ["예측구간과 캘리브레이션 오차", "80% 예측구간이라면 실제값이 80% 들어가야 위험 관리에 쓸 수 있다."], "배경");
  fit(s, "발표/v19/figs/s03_구간예시.png", 0.45, 1.75, 12.43, 3.3);
  side(s, 0.45, 5.25, 12.43, 1.6, [
    `금융기관은 예측구간을 위험 한도나 VaR로 쓰고, 실제 손실이 한도를 넘은 횟수로 모형을 점검한다[${R.basel}].`,
    "실제값이 80%보다 덜 들어가면 위험을 작게 본 것이고, 더 들어가면 위험을 크게 본 것이다.",
    "본 연구는 실제값이 구간에 들어간 비율에서 80%를 뺀 값을 캘리브레이션 오차라 한다."], null, 14);
  foot(s, 3, "1장 1.1");
  s.addNotes("그림은 정규분포를 따르는 값에 대해 구간 폭만 바꾼 예시이다. 같은 분포에서 구간이 좁으면 실제값이 48%만 들어가고, 넓으면 99%가 들어간다."); }

// 4 금융 특성
{ const s = S(); head(s, ["금융 특성", "금융 특성이 예측을 어렵게 한다는 연구는 있었지만, 사전학습한 TSFM은 다루지 않았다."], "배경");
  [["군집", "변동이 큰 날이 몰려서 나타난다."], ["두꺼운 꼬리", "극단값이 정규분포보다 자주 나온다."], ["국면 전환", "변동성이 낮은 시기와 높은 시기가 번갈아 나타난다."]].forEach(([t, d], i) =>
    card(s, 0.45 + i * 4.2, 1.8, 4.03, 1.6, t, d));
  s.addText("본 연구는 이 세 특성을 금융 특성이라 부른다.", { x: 0.45, y: 3.5, w: 12.43, h: 0.4, fontFace: F, fontSize: 13, color: C.gray, margin: 0, isTextBox: true });
  card(s, 0.45, 4.1, 12.43, 1.8, `FinStressTS[${R.sun}]`, "금융 특성을 하나씩 조절한 합성 데이터로 예측 모델의 약점을 진단하였다. 그러나 모델을 합성 데이터로 처음부터 학습시켜 평가했고, 사전학습한 TSFM을 그대로 쓰는 경우는 다루지 않았다.");
  foot(s, 4, "1장 1.1"); }

// 5 관련 연구와 새로운 점
{ const s = S(); head(s, "관련 연구와 본 연구의 새로운 점", "배경");
  const o = "○", x = "×";
  table(s, [["연구", "사전학습 TSFM", "금융 수익률", "합성 데이터 진단", "예측구간의 캘리브레이션", "재학습 없는 보정"],
    [`94개 국가와 지역의 수익률 평가[${R.rahimikia}]`, o, o, x, x, x],
    [`미국 5종목의 수익률 평가[${R.noguer}]`, o, o, x, x, x],
    [`FinStressTS[${R.sun}]`, x, "합성", o, x, x],
    [`CQR[${R.romano}], 적응형 콘포멀 예측[${R.gibbs}]`, x, "-", x, o, o],
    [{ text: "본 연구", options: { bold: true, color: C.navy, fill: { color: C.light } } }, ...[o, o, o, o, o].map(t => ({ text: t, options: { bold: true, color: C.navy, align: "center", fill: { color: C.light } } }))]],
    { x: 0.45, y: 1.75, w: 12.43, colW: [3.9, 1.6, 1.6, 1.75, 2.0, 1.58], fontSize: 13, center: [1, 2, 3, 4, 5], rowH: 0.42 });
  const nv = ["사전학습 TSFM의 예측구간을 금융 수익률에서 캘리브레이션 오차로 평가했다. 선행연구는 점 예측만 평가했다.",
    "금융 특성을 하나씩 넣은 합성 데이터 진단을 사전학습 TSFM에 적용했다. FinStressTS는 처음부터 학습한 모델을 진단했다.",
    "재학습 없는 보정을 TSFM의 금융 수익률 예측구간에 적용했다. 콘포멀 보정 연구는 TSFM과 금융 수익률을 다루지 않았다."];
  s.addText(nv.flatMap((t, i) => [{ text: `새로운 점 ${i + 1}  `, options: { bold: true, color: C.navy } }, { text: t, options: { breakLine: i < 2, paraSpaceAfter: 10 } }]),
    { x: 0.45, y: 4.5, w: 12.43, h: 2.35, fontFace: F, fontSize: 14, color: C.text, valign: "top", margin: 0, isTextBox: true });
  foot(s, 5, "1장 1.1, 표 1-1", [["B5 선행연구와의 관계", P.B5]]); }

// 6 연구 질문과 가설
{ const s = S(); head(s, "연구 질문과 가설", "배경");
  table(s, [["연구 질문", "가설"],
    ["RQ1. TSFM이 예측한 확률분포의 80% 예측구간에 실제값이 80% 확률로 들어가는가? (새로운 점 1)", "H1: 실제 주식에서 TSFM의 분포 정확도는 RW보다 높다."],
    ["RQ2. 캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가? (새로운 점 2)", "H2-1: 군집이 강해질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-2: 꼬리가 두꺼워질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-3: 국면 전환이 많이 발생할수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-4: 국면 전환의 크기가 클수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-5: 금융 특성마다 캘리브레이션 오차는 다르다."],
    ["RQ3. TSFM 예측에 보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가? (새로운 점 3)", "H3: 적응형 콘포멀 예측으로 보정하면 캘리브레이션 오차가 허용 범위(2%p) 안으로 들어간다."]],
    { x: 0.45, y: 1.75, w: 12.43, colW: [5.0, 7.43], fontSize: 13, rowH: [0.42, 0.85, 2.4, 0.85] });
  foot(s, 6, "1장 1.2, 3장 3.1, 표 3-1");
  s.addNotes(`H2는 금융 특성이 예측을 어렵게 한다는 선행연구[${R.sun}]에 따라, 특성이 강할수록 실제값이 구간에 덜 들어갈 것으로 보고 세웠다. RW는 입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포이다.`); }

// 7 기여
{ const s = S(); head(s, "연구 기여", "배경");
  [["기여 1 (RQ1)", "TSFM의 예측구간은 쓰기 전에 확인해야 한다는 근거", "금융 수익률에 대한 TSFM의 예측구간을 캘리브레이션 오차로 평가하였다."],
   ["기여 2 (RQ2)", "예측구간을 점검할 때 먼저 볼 곳은 모델과 입력 설정", "금융 특성을 하나씩 넣은 합성 데이터로 캘리브레이션 오차의 요인을 나누었다."],
   ["기여 3 (RQ3)", "재학습 없이 예측구간을 고치는 방법과 그 비용", "제로샷 예측에 적응형 콘포멀 예측을 적용하고, 늘어난 구간 폭을 오라클 모형과 비교하였다."]].forEach(([t, a, b], i) => {
    const x = 0.45 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 3.4, fill: { color: "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 0.55, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(t, { x, y: 1.85, w: 4.03, h: 0.55, fontFace: F, fontSize: 15, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: a, options: { bold: true, color: C.navy, fontSize: 17, breakLine: true, paraSpaceAfter: 18 } }, { text: b, options: { color: C.text, fontSize: 14 } }],
      { x: x + 0.25, y: 2.65, w: 3.53, h: 2.5, fontFace: F, valign: "top", margin: 0, isTextBox: true }); });
  foot(s, 7, "1장 1.3"); }

// 8 실험 개요
{ const s = S(); head(s, "실험 개요", "연구 설계");
  fit(s, "figs/v6/fig3_1_실험흐름.png", 0.45, 1.7, 7.4, 5.15);
  side(s, 8.2, 1.9, 4.68, 4.9, ["합성 데이터와 실제 주식에 같은 절차를 적용해, 두 결과를 그대로 비교할 수 있게 했다.",
    "보정 전 평가로 RQ1과 RQ2에, 보정과 보정 후 평가로 RQ3에 답한다."]);
  foot(s, 8, "3장 3.2, 그림 3-1"); }

// 9 실제 주가의 세 특성
result(9, ["실제 주가의 금융 특성", "실제 주가에서는 세 특성이 한꺼번에 나타나, 특성 하나의 영향을 따로 볼 수 없다."], "연구 설계", "figs/v6/fig3_3_AAPL_특성.png",
  ["AAPL은 2020년 3월 전후에 극단적인 로그수익률(빨간 점)과 높은 변동성이 함께 나타났다.", "분홍색 음영은 국면 전환 모형이 고변동성 국면으로 추정한 기간이다."],
  null, "3장 3.3.1, 그림 3-3", "(가) 종가, (나) 로그수익률(회색 띠는 평균에서 표준편차 3배까지), (다) 직전 20거래일로 계산한 변동성.");

// 10 합성 데이터
result(10, ["합성 데이터", "그래서 금융 특성을 하나씩만 넣은 합성 데이터를 만들었다."], "연구 설계", "figs/v6/fig3_4_합성특성.png",
  ["L1은 특성이 없는 기준 데이터로, 평균 0, 표준편차 2.11%인 정규분포에서 날마다 뽑았다.",
   "특성의 강도는 실제 10종목에서 측정해 L2~L5로 정했다(17개 시나리오, 시나리오마다 시계열 100개).",
   "모든 시나리오는 평균과 표준편차가 같아, L1과의 차이는 특성 때문에만 생긴다."],
  null, "3장 3.3.1, 그림 3-4", "L3은 10종목 가운데 그 특성이 가장 약한 종목, L4는 중간 종목, L5는 가장 강한 종목 수준이고, L2는 L1과 L3의 중간이다. 전환 빈도는 실제 주식에서 관측이 드물어 L5만 빈도를 두 배로 늘렸다. 같은 번호의 시계열은 모든 시나리오에서 같은 난수로 만들었다.",
  [["B1 합성 데이터 구현", P.B1]]);

// 11 실제 주식
{ const s = S(); head(s, "실제 주식", "연구 설계");
  table(s, [["항목", "내용"], ["미국 5종목", "AAPL, AMZN, GOOG, JPM, META"], ["한국 5종목", "삼성전자, SK하이닉스, 현대차, 한국전력, 현대모비스"], ["자료 기간", "2015년 1월 2일 ~ 2026년 9월 22일(일별 종가)"], ["평가 기간", "2017년 1월 2일 ~ 2026년 9월 22일"]],
    { x: 0.45, y: 1.85, w: 7.7, colW: [1.9, 5.8], fontSize: 14, boldFirst: true, rowH: 0.65 });
  side(s, 8.5, 1.9, 4.38, 4.9, [`미국 종목은 같은 TSFM의 점 예측을 평가한 선행연구[${R.noguer}]와 같게 했다.`,
    "한국 종목은 평가를 시작한 2017년 1월 2일의 시가총액 순으로 골랐다.", "현재 시가총액으로 고르면 그동안 크게 성장한 종목만 들어가기 때문이다."]);
  foot(s, 11, "3장 3.3.2, 표 3-3");
  s.addNotes("미국 종목은 yfinance, 한국 종목은 FinanceDataReader에서 받았다. 거래량이 0인 날은 뺐다."); }

// 12 예측 방법
{ const s = S(); head(s, "예측 방법", "연구 설계");
  stat(s, 0.45, 1.85, 2.3, 1.3, "4종", "TSFM(제로샷)");
  s.addText("×", { x: 2.75, y: 1.85, w: 0.45, h: 1.3, fontFace: F, fontSize: 26, bold: true, color: C.gray, align: "center", valign: "middle", margin: 0, isTextBox: true });
  stat(s, 3.2, 1.85, 2.3, 1.3, "4개", "입력 조건");
  s.addText("=", { x: 5.5, y: 1.85, w: 0.45, h: 1.3, fontFace: F, fontSize: 26, bold: true, color: C.gray, align: "center", valign: "middle", margin: 0, isTextBox: true });
  stat(s, 5.95, 1.85, 2.3, 1.3, "16개", "실험 조건");
  table(s, [["구분", "내용"], ["TSFM 4종", "Chronos-T5, Chronos-2, TimesFM, Moirai"], ["입력 조건 4개", "입력 길이(21일, 252일) × 입력 형태(로그수익률, 가격)"], ["기준 모형 3개 조건", "RW 21일, RW 252일, GARCH-t 252일"], ["예측구간", "다음 날 로그수익률의 0.1 분위수 ~ 0.9 분위수"]],
    { x: 0.45, y: 3.45, w: 7.8, colW: [2.1, 5.7], fontSize: 13, boldFirst: true, rowH: 0.62 });
  side(s, 8.6, 1.9, 4.28, 4.9, ["RW는 입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포이다.",
    "오라클 모형은 합성 데이터를 만든 분포를 아는 모형으로, 절차 검증과 구간 폭 비교의 기준이다.",
    "모든 모델은 그날까지의 종가만 보고 다음 날을 예측했다."]);
  foot(s, 12, "3장 3.4");
  s.addNotes("TSFM 16개에 기준 모형 3개를 더해 실험 조건은 모두 19개이다. GARCH-t는 관측치가 적으면 추정이 크게 치우쳐 252일 입력에서만 썼고, 가설 판정에는 쓰지 않았다."); }

// 13 보정과 평가 단위
{ const s = S(); head(s, "보정과 평가 단위", "연구 설계");
  fit(s, "figs/v6/fig2_1_적응형콘포멀.png", 0.45, 1.65, 7.6, 2.95);
  fit(s, "figs/v6/fig3_2_평가단위.png", 0.45, 4.7, 7.6, 2.2);
  side(s, 8.35, 1.9, 4.53, 4.9, ["적응형 콘포멀 예측은 모델은 그대로 두고, 지난날 구간을 벗어난 정도에 따라 구간의 폭을 날마다 조정한다.",
    "평가 단위 80일 가운데 처음 20일은 기록만 모으고, 뒤 60일에서 평가했다.", "보정 전 구간과 보정 후 구간은 같은 60일에서 비교했다."]);
  foot(s, 13, "2장 2.5, 3장 3.2, 3.5, 그림 2-1, 그림 3-2");
  s.addNotes("80일은 새 모델의 예측구간을 약 한 달 지켜보며 보정 기록을 모은 뒤, 한 분기 동안 쓰고 점검하는 상황을 가정한 것이다. 이 길이는 최적화하지 않았다."); }

// 14 평가 방법
{ const s = S(); head(s, "평가 방법", "연구 설계");
  [["캘리브레이션 오차(주지표)", "80% 예측구간에 실제값이 들어가는지"], ["분위수 손실", "예측 분포 전체의 정확도(RW와 비교)"], ["구간 폭", "보정으로 오차를 맞춘 뒤 비교"]].forEach(([t, d], i) => { const x = 0.45 + i * 2.67;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.8, w: 2.55, h: 1.1, fill: { color: i === 0 ? C.light : C.panel }, line: { color: i === 0 ? C.blue : C.panel } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 13, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.text } }], { x: x + 0.08, y: 1.8, w: 2.39, h: 1.1, fontFace: F, align: "center", valign: "middle", margin: 0, isTextBox: true }); });
  table(s, [["가설", "비교하는 것", "검정"],
    ["H1", "TSFM과 RW의 분위수 손실", "달력 월별 평균 차이의 t검정"],
    ["H2-1~H2-4", "같은 번호의 시계열에서 L1과 L5의 오차", "Wilcoxon 부호순위 검정"],
    ["H2-5", "네 특성의 오차(L4와 L5의 평균)", "Friedman 검정"],
    ["H3", "보정 후 오차", "동등성 검정(90% 신뢰구간)"]],
    { x: 0.45, y: 3.15, w: 7.9, colW: [1.5, 3.7, 2.7], fontSize: 12.5, boldFirst: true, rowH: 0.52 });
  side(s, 8.6, 1.9, 4.28, 4.9, [`허용 범위는 실무에서 의미가 있다고 볼 가장 작은 차이로, 실험 전에 정했다[${R.lakens}].`,
    "캘리브레이션 오차에서 2%p는 구간 밖 비율이 목표 20%에서 18~22%로 달라지는 크기이다.",
    "검정 결과(유의수준 5%)와 허용 범위를 함께 보고 판정했다."]);
  foot(s, 14, "3장 3.6, 표 3-4", [["B2 허용 범위의 근거", P.B2]]);
  s.addNotes("가설 방향으로 유의하고 차이가 허용 범위를 넘으면 지지, 유의하나 허용 범위 안이면 '유의하나 작음', 반대 방향으로 유의하면 '반대 방향'으로 판정했다. 16개 실험 조건에서 반복한 검정은 Holm 방법으로 p값을 보정했다. 분위수 손실의 허용 범위는 RW 대비 2%이다."); }

// 15~17 RQ1
result(15, ["특성이 없는 합성 데이터의 오차", "금융 특성이 없는 L1에서도 TSFM 16개 실험 조건 가운데 8개는 캘리브레이션 오차가 허용 범위를 넘었다."], "RQ1", "figs/v6/fig4_1_L1오차.png",
  ["오라클 모형은 −0.7~+0.2%p로, 평가 절차에는 문제가 없었다.", "21일 입력은 Chronos-2를 빼면 모두 실제값이 덜 들어갔다.", "TimesFM 가격 252일은 +7.6%p로 가장 크게 벗어났다."],
  null, "4장 4.1, 그림 4-1", "점은 L1의 캘리브레이션 오차, 회색 막대는 17개 시나리오의 범위, 초록 띠는 허용 범위이다. 21일 입력 여섯 조건은 −4.7~−2.5%p였다. 252일 입력에서 로그수익률을 넣은 네 조건은 모두 허용 범위 안이었다. TimesFM은 같은 252일을 로그수익률로 넣으면 −1.2%p였으므로, 큰 오차는 가격을 넣었을 때만 나타났다.");
result(16, ["실제 주식의 오차", "실제 10종목에서도 TSFM 16개 실험 조건 가운데 8개는 캘리브레이션 오차가 허용 범위를 넘었다."], "RQ1", "figs/v6/fig4_2_실제오차.png",
  ["범위는 Chronos-T5 가격 252일 −3.8%p부터 TimesFM 가격 252일 +7.7%p까지였다.", "L1에서와 같이 Chronos-2는 네 입력 조건 모두 허용 범위 안에 있었다.", "같은 조건 안에서 종목에 따라 다른 정도(회색 막대)는 조건 사이의 차이보다 작았다."],
  null, "4장 4.2, 그림 4-2", "검은 점은 10종목 전체, 파란 삼각형은 미국 5종목, 빨간 역삼각형은 한국 5종목이다. 실제 주식의 오차는 10종목의 평가일 17,700일을 모아 하나로 구했다.", [["B3 사전학습 데이터", P.B3]]);
result(17, ["RW와 비교한 분포 정확도 (H1)", "16개 조건 가운데 12개에서 TSFM의 분위수 손실이 RW보다 유의하게 커서, H1은 지지되지 않았다."], "RQ1", "발표/v18/figs/s11_RW대비.png",
  ["21일 입력과 가격 입력에서는 손실이 RW보다 0.8~9.8% 컸다.", "TSFM이 유의하게 나은 것은 Chronos-2 수익률 252일 하나로, 차이는 0.9%였다.", "나머지 수익률 252일 세 조건은 RW와 차이가 없었다."],
  "RQ1의 답: TSFM의 80% 예측구간에 실제값이 80% 들어가지 않는 경우가 많았고, 분포 정확도도 RW보다 높지 않았다.", "4장 4.3, 4.4, 표 4-1",
  "막대는 RW 대비 분위수 손실 개선율, 곧 TSFM의 손실이 RW보다 몇 % 작은지이다. 왼쪽(음수)이면 RW가 낫다. 21일 입력과 가격 입력에서는 손실이 RW보다 0.8~9.8% 컸다. 따라서 H1은 지지되지 않았다.", [["B4 분위수 손실", P.B4]]);

// 18~22 RQ2
result(18, ["금융 특성의 강도와 오차 (H2-1~H2-4)", "예상과 달리 금융 특성을 강하게 넣어도 대부분의 경우 캘리브레이션 오차는 크게 달라지지 않았다."], "RQ2", "발표/v18/figs/s12_특성강도.png",
  ["군집은 두 조건에서만 가설 방향으로 2%p를 넘었다.", "꼬리와 전환 빈도는 오히려 실제값이 구간에 더 들어가게 했다.", "전환 크기는 어느 조건에서도 유의한 변화가 없었다."],
  null, "5장 5.1, 표 5-1", "점은 TSFM 조건마다 L5에서 L1을 뺀 오차이다. 군집에서 허용 범위를 넘은 것은 Chronos-2 가격 252일(−2.5%p)과 Moirai 가격 21일(−2.0%p)이다. 꼬리는 11개 조건, 전환 빈도는 7개 조건에서 실제값이 더 들어가는 쪽으로 유의하게 변했다. 따라서 H2-1은 두 조건에서만 지지, H2-2와 H2-3은 반대 방향, H2-4는 지지되지 않았다.");
result(19, ["꼬리가 반대 방향인 이유", "꼬리를 넣으면 오히려 실제값이 구간에 더 들어갔는데, 이는 꼬리가 두꺼운 분포의 모양 때문이다."], "RQ2", "발표/v18/figs/s13_꼬리.png",
  ["표준편차가 같으면 꼬리가 두꺼운 분포는 가운데에 값이 더 많다.", "그래서 정규분포로 만든 80% 구간에 실제값이 6.6%p 더 들어간다.", "정규분포로 예측하는 RW 252일은 +6.8%p로 이 값과 거의 같았다."],
  null, "5장 5.1, 2장 2.1.2", "6.6%p는 꼬리 L5의 자유도로 계산한 값이다. TSFM의 변화는 +0.2~+3.2%p로 그보다 작았다. 저변동성 국면과 고변동성 국면이 섞인 데이터도 전체로 보면 꼬리가 두꺼운 분포가 되므로, 전환 빈도도 같은 이유로 실제값을 더 담게 할 수 있다.");
result(20, ["금융 특성 사이의 비교 (H2-5)", "16개 조건 가운데 10개에서 특성마다 오차가 달랐고, 이 10개 모두에서 군집의 오차가 음수 쪽으로 가장 컸다."], "RQ2", "발표/v18/figs/s14_특성비교.png",
  ["특성 사이의 차이는 주로 특성마다 오차를 옮기는 방향이 달라서 생겼다.", "군집은 실제값이 덜 들어가게 했고, 꼬리와 국면 전환은 더 들어가게 하거나 거의 바꾸지 않았다."],
  null, "5장 5.2, 표 5-2", "강한 단계는 L4와 L5의 평균으로 비교했다. 전환 빈도의 L5는 실제보다 빈도를 두 배로 키운 단계라, 이것이 비교를 좌우하지 않도록 L4와 평균을 냈다. 2개 조건은 유의하나 작음, 4개 조건은 지지되지 않았다.");
result(21, ["실제 주식과 합성 데이터의 비교", "금융 특성이 함께 나타나는 실제 주식의 오차는 특성이 없는 L1의 오차와 가까웠다."], "RQ2", "figs/v6/fig5_1_L1과_실제.png",
  ["19개 실험 조건에서 두 값의 차이는 평균 1.1%p였다.", "두 오차의 상관계수는 0.90이었다.", "가장 크게 벗어난 TimesFM 가격 252일도 L1 +7.6%p, 실제 +7.7%p였다."],
  null, "5장 5.3, 그림 5-1", "가장 큰 차이는 RW 252일의 3.6%p였다. TimesFM 가격 252일을 빼면 상관계수는 0.79였다.");
{ const s = S(); head(s, ["캘리브레이션 오차를 만든 요인", "합성 데이터와 실제 주식 모두에서 오차 차이의 90% 이상을 실험 조건이 차지하였다."], "RQ2");
  table(s, [["데이터", "실험 조건", "시나리오(실제 주식은 종목)", "나머지"],
    ["합성 데이터", "90.0", "7.3", "2.6"], ["합성 데이터(TimesFM 가격 252일 제외)", "76.3", "18.2", "5.5"],
    ["실제 주식", "91.8", "0.7", "7.5"], ["실제 주식(TimesFM 가격 252일 제외)", "83.4", "1.4", "15.2"]],
    { x: 0.45, y: 1.9, w: 8.1, colW: [3.5, 1.4, 2.0, 1.2], fontSize: 14, center: [1, 2, 3], rowH: 0.62 });
  s.addText("단위: %. 캘리브레이션 오차의 차이를 실험 조건, 시나리오(종목), 나머지가 차지하는 비율로 나눈 값이다.", { x: 0.45, y: 5.15, w: 8.1, h: 0.6, fontFace: F, fontSize: 12, color: C.gray, margin: 0, isTextBox: true });
  side(s, 8.85, 1.85, 4.03, 4.95, ["시나리오가 차지한 비율은 7.3%, 종목은 0.7%였다.", "TimesFM 가격 252일을 빼도 실험 조건이 76.3%, 83.4%로 가장 컸다."],
    "RQ2의 답: 캘리브레이션 오차에 가장 큰 영향을 준 요인은 금융 특성보다 모델의 종류와 입력 설정이었다.");
  foot(s, 22, "5장 5.4, 5.5, 표 5-3");
  s.addNotes("TSFM 16개 실험 조건과 17개 시나리오(실제 주식은 10종목)의 오차 표를 이원 분산분석으로 나누었다. 나머지에는 조합 효과와 표본 변동이 함께 들어 있다."); }

// 23~24 RQ3
result(23, ["보정 후 캘리브레이션 오차 (H3)", "보정하면 모든 경우에 캘리브레이션 오차가 허용 범위 안으로 들어와, H3은 지지되었다."], "RQ3", "figs/v6/fig6_1_보정전후_오차.png",
  ["보정 후 오차는 합성 데이터에서 −0.2~+0.7%p, 실제 주식에서 −0.1~+0.3%p였다.", "보정 전 오차의 방향과 금융 특성의 강도에 관계없이 0 근처로 모였다."],
  null, "6장 6.1, 그림 6-1", "빈 점은 보정 전, 찬 점은 보정 후이다. (가)는 합성 데이터 L1의 값과 17개 시나리오의 범위, (나)는 실제 10종목의 값과 보정 후 90% 신뢰구간이다.");
{ const s = S(); head(s, ["보정 후 구간 폭", "다만 구간은 원래보다 대체로 넓어졌고, 오라클 모형의 구간보다 5~48% 넓었다."], "RQ3");
  stat(s, 0.45, 1.9, 2.55, 1.55, "1.14~1.48배", "21일 입력");
  stat(s, 3.2, 1.9, 2.55, 1.55, "1.05~1.24배", "252일 입력");
  stat(s, 5.95, 1.9, 2.55, 1.55, "1.05~1.09배", "오라클 모형을 보정해도");
  s.addText("합성 데이터에서 보정 후 구간의 평균 폭을 오라클 모형 구간의 폭과 비교한 배율(17개 시나리오의 범위)", { x: 0.45, y: 3.55, w: 8.05, h: 0.6, fontFace: F, fontSize: 12, color: C.gray, margin: 0, isTextBox: true });
  side(s, 0.45, 4.35, 8.05, 2.5, ["원래 구간과 비교하면, 실제값이 지나치게 많이 들어가던 TimesFM 가격 252일만 0.81~0.92배로 좁아졌다."], null, 15);
  side(s, 8.85, 1.85, 4.03, 4.95, ["오라클 모형도 보정하면 1.05~1.09배 넓어지므로, 이 정도는 지난 기록으로 구간을 맞추는 기본 비용이다."],
    "RQ3의 답: 보정하면 캘리브레이션 오차는 모든 경우에 허용 범위 안으로 줄었지만, 구간 폭은 좁아지지 않고 대체로 넓어졌다.");
  foot(s, 24, "6장 6.2, 6.3, 표 6-1");
  s.addNotes("오라클 모형의 구간은 날마다 80%를 맞히는 구간 가운데 가장 좁으므로 폭 비교의 기준이 된다. 252일 입력이 21일 입력보다 오라클 모형의 구간에 가까웠다."); }

// 25 답과 실무적 의미
{ const s = S(); head(s, "질문별 답과 실무적 의미", "결론");
  table(s, [["연구 질문", "답", "가설 판정"],
    ["RQ1  80% 예측구간에 실제값이 80% 확률로 들어가는가?", "들어가지 않는 경우가 많았다", "H1 지지되지 않음"],
    ["RQ2  캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "모델의 종류와 입력 설정", "H2-1 두 조건만 지지, H2-2와 H2-3 반대 방향, H2-4 지지되지 않음, H2-5 지지"],
    ["RQ3  보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가?", "오차는 허용 범위 안으로 줄었고, 폭은 대체로 넓어졌다", "H3 지지"]],
    { x: 0.45, y: 1.75, w: 12.43, colW: [5.0, 3.4, 4.03], fontSize: 12.5, rowH: [0.42, 0.62, 0.9, 0.75] });
  side(s, 0.45, 4.65, 12.43, 2.2, ["실무에서 TSFM의 예측구간을 쓰려면 보정을 함께 적용해야 한다.",
    "보정은 구간의 폭을 조정할 뿐 예측 자체를 낫게 하지는 않으므로, 더 단순한 RW로도 충분한지 비교해 보아야 한다.",
    "적응형 콘포멀 예측은 모델을 바꾸지 않으므로, 앞으로 나올 TSFM에도 같은 방식으로 적용할 수 있다."], null, 15);
  foot(s, 25, "7장 7.1, 7.3, 표 7-1", [["B5 선행연구와의 관계", P.B5]]); }

// 26 한계와 향후 연구
{ const s = S(); head(s, "한계와 향후 연구", "결론");
  [["구간 수준", ["80% 예측구간만 평가했다.", "꼬리의 영향은 분포 모양에서 온 것이라 95%, 99% 구간에서는 달라질 수 있다."], ["극단 분위수를 내는 모델로 넓은 구간을 확인한다."]],
   ["데이터와 입력", ["입력은 종가 하나뿐이다.", "대형주 10종목에서 다음 날 예측만 평가했다."], ["거래량 같은 외부 변수를 넣고, 다른 자산과 여러 날 뒤의 예측으로 넓힌다."]],
   ["실험 설계", ["금융 특성을 하나씩만 넣어 특성 사이의 상호작용은 확인하지 못했다.", "평가 단위와 초기화 기간의 길이는 바꾸지 않았다."], ["특성을 섞은 시나리오와 기간을 바꾼 분석을 한다."]]].forEach(([t, a, b], i) => {
    const x = 0.45 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 3.9, fill: { color: C.panel }, line: { color: C.panel } });
    const bl = (u) => ({ text: u, options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 8 } });
    const runs = [{ text: t, options: { bold: true, color: C.navy, fontSize: 16, breakLine: true, paraSpaceAfter: 12 } }, { text: "한계", options: { bold: true, color: C.red, breakLine: true, paraSpaceAfter: 6 } }, ...a.map(bl), { text: " ", options: { breakLine: true } }, { text: "향후 연구", options: { bold: true, color: C.green, breakLine: true, paraSpaceAfter: 6 } }, ...b.map(bl)];
    delete runs[runs.length - 1].options.breakLine;
    s.addText(runs, { x: x + 0.22, y: 2.0, w: 3.59, h: 3.6, fontFace: F, fontSize: 14, color: C.text, valign: "top", margin: 0, isTextBox: true }); });
  foot(s, 26, "7장 7.4, 7.5"); }

// 27 질의응답
{ const s = S(); s.background = { color: "FFFFFF" };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.28, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("감사합니다\n질의응답", { x: 1.0, y: 1.9, w: 8, h: 1.8, fontFace: F, fontSize: 36, bold: true, color: C.navy, margin: 0, isTextBox: true });
  const ap = [["B1", "합성 데이터 구현"], ["B2", "허용 범위 2%p의 근거"], ["B3", "사전학습 데이터의 금융 비중"], ["B4", "분위수 손실"], ["B5", "선행연구와의 관계"]];
  s.addText(ap.flatMap(([k, t], i) => [{ text: `${k} ${t}`, options: { color: C.blue, hyperlink: { slide: P[k] } } }, ...(i < ap.length - 1 ? [{ text: "   ·   ", options: { color: C.gray } }] : [])]), { x: 1.0, y: 4.1, w: 11.8, h: 0.5, fontFace: F, fontSize: 12.5, margin: 0, isTextBox: true });
  s.addText("발표자: 김승민   |   지도교수: 노영균", { x: 1.0, y: 4.9, w: 8, h: 0.4, fontFace: F, fontSize: 14, color: C.text, margin: 0, isTextBox: true }); }

// 부록
function app(key, title, back, body, src) {
  const s = S(); head(s, `부록 ${key}. ${title}`, null); body(s);
  s.addShape(pres.shapes.LINE, { x: 0.45, y: 6.98, w: 12.43, h: 0, line: { color: C.line, width: 0.75 } });
  s.addText([{ text: "원고: " + src + "   |   ", options: { color: C.gray } }, { text: `← ${back}쪽으로`, options: { color: C.blue, hyperlink: { slide: back } } }], { x: 0.45, y: 7.02, w: 11.0, h: 0.32, fontFace: F, fontSize: 9.5, margin: 0, isTextBox: true });
}
app("B1", "합성 데이터 구현", 11, s => {
  table(s, [["특성", "식", "본 연구에서 정한 것"],
    ["군집", { text: eq("σ^2_t = ω + α r^2_{t−1} + β σ^2_{t−1}") }, "α + β만 단계별로 바꾸고 α와 β의 비는 1 : 9로 고정했다. ω는 장기 표준편차가 2.11%가 되도록 정했다."],
    ["꼬리", { text: eq("z_t = √((ν − 2) / ν) · T_t,   T_t ~ t_ν") }, "분산을 맞춘 t분포이다. 꼬리의 영향만 보기 위해 일별 표준편차는 날마다 같게 두었다."],
    ["국면 전환", { text: eq("r_t | S_t = s ~ N(0, σ^2_s),   P(S_t = j | S_{t−1} = i) = p_{ij}") }, "두 국면의 평균은 0으로 두었다. 전환 빈도는 국면이 바뀌는 확률, 전환 크기는 두 국면의 표준편차 비로 정했다."]],
    { x: 0.45, y: 1.8, w: 12.43, colW: [1.5, 4.9, 6.03], fontSize: 13, boldFirst: true, rowH: [0.45, 1.1, 0.95, 1.1] });
  side(s, 0.45, 5.6, 12.43, 1.3, ["같은 번호의 시계열은 모든 시나리오에서 같은 난수로 만들었으므로, L1과의 차이는 특성 설정의 차이만 반영한다.",
    "세 특성은 제2장의 식을 numpy로 직접 구현했고, 실제 종목의 강도 측정에는 arch와 statsmodels를 썼다."], null, 13.5);
}, "2장 2.1.2, 3장 3.3.1");
app("B2", "허용 범위 2%p의 근거", 15, s => {
  side(s, 0.45, 1.9, 12.43, 4.9, [`평가일이 많으면 실무상 의미가 없는 작은 차이도 유의하게 나오므로, 실무에서 의미가 있다고 볼 가장 작은 차이를 실험 전에 정했다[${R.lakens}].`,
    "80% 예측구간에서 2%p는 구간을 벗어나는 날의 비율이 목표인 20%에서 18~22%로 달라지는 크기이다.",
    "합성 데이터는 시나리오와 실험 조건마다 6,000일을 평가하므로 캘리브레이션 오차의 표준오차가 약 0.5%p이고, 2%p는 그 네 배 가까이 된다.",
    "분위수 손실에서는 RW 대비 2%를 허용 범위로 정했다."], null, 16);
}, "3장 3.6");
app("B3", "사전학습 데이터의 금융 비중", 17, s => {
  side(s, 0.45, 1.9, 12.43, 4.9, ["네 TSFM의 사전학습 데이터는 여러 분야의 공개 시계열과 합성 데이터이며, 금융 데이터의 비중은 매우 작다.",
    `예를 들어 Moirai 계열이 쓰는 LOTSA 데이터에서 경제와 금융 분야는 M1, M3, M4 예측 대회 자료, 미국 거시경제 지표(FRED-MD), 비트코인 가격 등 23개 데이터셋으로 관측치의 약 0.1%이다[${R.woo}].`,
    "그 가운데 개별 주식의 주가를 모은 데이터셋은 없다."], null, 16);
}, "2장 2.2");
app("B4", "분위수 손실", 18, s => {
  side(s, 0.45, 1.9, 12.43, 4.9, ["분위수 손실은 모델이 낸 분위수 하나가 실제값에 비추어 얼마나 맞았는지를 매기는 값이다.",
    "0.1 분위수라면 실제값이 예측값보다 높게 나오면 둘의 거리에 0.1을, 낮게 나오면 0.9를 곱한다. 0.1 분위수보다 낮은 값은 드물어야 하기 때문이다.",
    "본 연구는 0.1~0.9 분위수 9개의 손실을 평균해 분포 정확도로 썼다.",
    `분위수 손실이 작아도 80% 예측구간에 실제값이 80% 들어간다는 보장은 없어, 주지표는 캘리브레이션 오차로 했다[${R.adler}, ${R.decker}, ${R.michael}].`], null, 16);
}, "2장 2.3.2, 2.3.3");
app("B5", "선행연구와의 관계", 26, s => {
  table(s, [["선행연구", "선행연구의 결과", "본 연구의 결과", "관계"],
    [`금융 수익률의 TSFM 점 예측 평가[${R.rahimikia}, ${R.noguer}]`, "제로샷 TSFM의 표본 외 R²가 음수였고, 랜덤워크보다 유의하게 나은 과제는 두 개뿐이었다.", "예측 분포 전체의 정확도도 RW보다 높지 않았다.", { text: "같은 방향이다. 점 예측에서 예측 분포로 넓혔다.", options: { bold: true, color: C.green } }],
    [`FinStressTS[${R.sun}]`, "합성 데이터의 구조에 따라 모델 간 우열이 달라졌다.", "특성마다 오차는 달랐지만 실험 조건 사이의 차이보다 훨씬 작았다.", { text: "강조점이 다르다. 처음부터 학습한 모델을 CRPS로 평가한 것과 제로샷 TSFM의 80% 구간을 평가한 것의 차이로 보인다.", options: { bold: true, color: C.blue } }],
    [`적응형 콘포멀 예측[${R.gibbs}]`, "분포가 바뀌는 자료에서도 구간을 벗어나는 날의 장기 비율이 목표에 가까워진다.", "모든 경우에 캘리브레이션 오차가 허용 범위 안으로 들어왔다.", { text: "같다.", options: { bold: true, color: C.green } }]],
    { x: 0.45, y: 1.8, w: 12.43, colW: [2.7, 3.3, 3.1, 3.33], fontSize: 13, boldFirst: true, rowH: [0.45, 1.3, 1.6, 1.15] });
}, "7장 7.2");

pres.writeFile({ fileName: OUT }).then(f => { console.log("wrote", f); });
