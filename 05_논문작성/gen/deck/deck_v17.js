// 발표 v17: 원고 v5의 장 순서(1장 → 3~7장)를 따라 다시 짠 심사 발표 자료. 실행: node gen/deck/deck_v17.js (05_논문작성에서)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const ASP = JSON.parse(fs.readFileSync("발표/v16/aspect.json", "utf8"));
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "김승민";
pres.title = "석사학위논문 심사 발표";
const F = "Malgun Gothic";
const C = { navy: "1D3461", blue: "2F62B0", light: "DDE6F1", panel: "F1F2F4", green: "2E7D4F", greenL: "EAF5E1", red: "C0392B", gray: "6B7280", line: "C9CED6", text: "222222" };
const NAV = ["배경", "연구 설계", "RQ1", "RQ2", "RQ3", "결론"];
const TOTAL_MAIN = 26;
const slides = [];

function fit(slide, path, x, y, w, h) {
  const a = ASP[path]; if (!a) throw new Error("no aspect " + path);
  let W = w, H = w / a; if (H > h) { H = h; W = h * a; }
  slide.addImage({ path, x: x + (w - W) / 2, y: y + (h - H) / 2, w: W, h: H });
}
function head(s, n, title, msg, nav) {
  s.background = { color: "FFFFFF" };
  s.addText(title, { x: 0.45, y: 0.28, w: 7.9, h: 0.55, fontFace: F, fontSize: 24, bold: true, color: C.navy, margin: 0, isTextBox: true });
  NAV.forEach((t, i) => {
    const on = t === nav;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.3 + i * 0.77, y: 0.36, w: 0.72, h: 0.34, rectRadius: 0.08, fill: { color: on ? C.navy : "F3F4F6" }, line: { color: on ? C.navy : "E5E7EB", width: 0.5 } });
    s.addText(t, { x: 8.3 + i * 0.77, y: 0.36, w: 0.72, h: 0.34, fontFace: F, fontSize: 9.5, bold: on, color: on ? "FFFFFF" : "9CA3AF", align: "center", valign: "middle", margin: 0, isTextBox: true });
  });
  s.addShape(pres.shapes.LINE, { x: 0.45, y: 0.95, w: 12.43, h: 0, line: { color: C.navy, width: 1.5 } });
  if (msg) s.addText(msg, { x: 0.45, y: 1.05, w: 12.43, h: 0.62, fontFace: F, fontSize: 16, color: C.text, bold: true, valign: "middle", margin: 0, isTextBox: true });
}
function foot(s, n, src, links) {
  s.addShape(pres.shapes.LINE, { x: 0.45, y: 6.98, w: 12.43, h: 0, line: { color: C.line, width: 0.75 } });
  const runs = [{ text: "원고: " + src, options: { color: C.gray } }];
  (links || []).forEach(([label, target]) => {
    runs.push({ text: "   |   자세히 → ", options: { color: C.gray } });
    runs.push({ text: label, options: { color: C.blue, hyperlink: { slide: target } } });
  });
  s.addText(runs, { x: 0.45, y: 7.02, w: 11.0, h: 0.32, fontFace: F, fontSize: 9.5, margin: 0, valign: "middle", isTextBox: true });
  s.addText(n <= TOTAL_MAIN ? `${n} / ${TOTAL_MAIN}` : `부록`, { x: 11.6, y: 7.02, w: 1.28, h: 0.32, fontFace: F, fontSize: 9.5, color: C.gray, align: "right", margin: 0, isTextBox: true });
}
// 오른쪽 숫자 상자: items = [[굵은 머리, 본문], ...] 또는 ["→ ...", "concl"]
function box(s, x, y, w, h, title, items, concl, fs) { fs = fs || 12;
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  const runs = [{ text: title, options: { bold: true, color: C.navy, fontSize: 13.5, breakLine: true, paraSpaceAfter: 6 } }];
  items.forEach(([b, t]) => {
    if (b) runs.push({ text: b + "  ", options: { bold: true, color: C.text, fontSize: fs } });
    runs.push({ text: t, options: { color: C.text, fontSize: fs, breakLine: true, paraSpaceAfter: fs > 12 ? 10 : 5 } });
  });
  s.addText(runs, { x: x + 0.15, y: y + 0.12, w: w - 0.3, h: h - (concl ? 1.0 : 0.24), fontFace: F, valign: "top", margin: 0, isTextBox: true });
  if (concl) {
    s.addShape(pres.shapes.RECTANGLE, { x: x + 0.12, y: y + h - 0.92, w: w - 0.24, h: 0.8, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(concl, { x: x + 0.22, y: y + h - 0.92, w: w - 0.44, h: 0.8, fontFace: F, fontSize: 12.5, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
  }
}
function table(s, rows, opt) {
  const hdr = rows[0].map(t => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: C.navy }, align: "center", valign: "middle" } }));
  const body = rows.slice(1).map((r, ri) => r.map((t, ci) => (typeof t === "object" ? Object.assign({ options: { valign: "middle" } }, t) : { text: t, options: { valign: "middle", fill: { color: ri % 2 ? "F7F8FA" : "FFFFFF" }, bold: ci === 0 && opt.boldFirst } })));
  s.addTable([hdr, ...body], Object.assign({ fontFace: F, fontSize: 12, color: C.text, border: { type: "solid", pt: 0.5, color: C.line }, margin: [4, 6, 4, 6] }, opt));
}
function chips(s, items, x, y, w, h, gap, colorFn) {
  // 가로로 이어진 단계 상자와 화살표
  const n = items.length, bw = (w - gap * (n - 1)) / n;
  items.forEach(([t, d], i) => {
    const bx = x + i * (bw + gap), last = colorFn ? colorFn(i) : null;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: bx, y, w: bw, h, rectRadius: 0.08, fill: { color: last || "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 13, breakLine: true } }, { text: d, options: { color: C.text, fontSize: 11 } }], { x: bx + 0.08, y, w: bw - 0.16, h, fontFace: F, align: "center", valign: "middle", margin: 0, isTextBox: true });
    if (i < n - 1) s.addShape(pres.shapes.RIGHT_TRIANGLE ? pres.shapes.RIGHT_ARROW : pres.shapes.RIGHT_ARROW, { x: bx + bw + 0.04, y: y + h / 2 - 0.13, w: gap - 0.08, h: 0.26, fill: { color: C.blue }, line: { color: C.blue } });
  });
}
function eq(str) { const out = []; const re = /([_^])\{([^}]*)\}|([_^])(\S)/g; let last = 0, m;
  while ((m = re.exec(str))) { if (m.index > last) out.push({ text: str.slice(last, m.index) });
    const kind = m[1] || m[3], t = m[2] !== undefined ? m[2] : m[4]; out.push({ text: t, options: kind === "_" ? { subscript: true } : { superscript: true } }); last = re.lastIndex; }
  if (last < str.length) out.push({ text: str.slice(last) }); return out; }
const S = () => { const s = pres.addSlide(); slides.push(s); return s; };

// 부록 쪽 번호
const P = { B1: 27, B2: 28, B3: 29, B4: 30, B5: 31 };
// 단계 상자를 세로로 잇기
function vsteps(s, steps, x, y, w, h, gap, hl) {
  steps.forEach(([t, d], i) => { const yy = y + i * (h + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: yy, w, h, rectRadius: 0.08, fill: { color: hl && hl(i) ? hl(i) : "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 13.5, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.text } }], { x: x + 0.15, y: yy, w: w - 0.3, h, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    if (i < steps.length - 1) s.addShape(pres.shapes.DOWN_ARROW, { x: x + w / 2 - 0.15, y: yy + h + 0.01, w: 0.3, h: gap - 0.02, fill: { color: C.blue }, line: { color: C.blue } }); });
}
// 큰 숫자 칸
function stat(s, x, y, w, h, num, label) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panel }, line: { color: C.panel } });
  s.addText([{ text: num, options: { bold: true, color: C.navy, fontSize: 26, breakLine: true } }, { text: label, options: { color: C.text, fontSize: 11.5 } }], { x: x + 0.1, y, w: w - 0.2, h, fontFace: F, align: "center", valign: "middle", margin: 0, isTextBox: true });
}
function band(s, y, text) {
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y, w: 12.43, h: 0.7, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText(text, { x: 0.65, y, w: 12.0, h: 0.7, fontFace: F, fontSize: 14, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
}

// 1 표지
{ const s = S(); s.background = { color: "FFFFFF" };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.28, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("석사학위논문 심사 발표  ·  한양대학교 인공지능융합대학원", { x: 1.0, y: 1.5, w: 11, h: 0.4, fontFace: F, fontSize: 14, color: C.gray, margin: 0, isTextBox: true });
  s.addText("사전학습 시계열 모델의 금융 수익률 예측구간:\n캘리브레이션 오차의 원인 진단과 적응형 콘포멀 예측", { x: 1.0, y: 2.1, w: 11.3, h: 1.6, fontFace: F, fontSize: 32, bold: true, color: C.navy, margin: 0, valign: "top", isTextBox: true });
  s.addShape(pres.shapes.LINE, { x: 1.0, y: 4.1, w: 2.2, h: 0, line: { color: C.navy, width: 2 } });
  s.addText("발표자: 김승민   |   지도교수: 노영균", { x: 1.0, y: 4.4, w: 8, h: 0.4, fontFace: F, fontSize: 16, bold: true, color: C.text, margin: 0, isTextBox: true });
  s.addText("2026년 12월", { x: 1.0, y: 4.85, w: 8, h: 0.35, fontFace: F, fontSize: 13, color: C.gray, margin: 0, isTextBox: true });
}
// 2 목차
{ const s = S(); head(s, 2, "발표 목차", null, null);
  const items = [["01", "연구 배경과 연구 질문", "연구 배경, 선행연구 대비 새로운 점, 연구 질문과 가설", "1장", "3~5쪽"],
    ["02", "연구 설계", "실험 개요, 합성 데이터, 실제 주식, 예측 방법, 보정 방법, 평가 방법", "3장", "6~11쪽"],
    ["03", "RQ1  예측구간의 캘리브레이션 평가", "특성이 없는 합성 데이터, 실제 주식, RW와 비교한 분포 정확도", "4장", "12~14쪽"],
    ["04", "RQ2  캘리브레이션 오차의 요인", "특성의 강도, 꼬리가 반대 방향인 이유, 특성 사이 비교, 실제 주식과 합성 데이터, 오차를 만든 요인", "5장", "15~19쪽"],
    ["05", "RQ3  보정의 효과", "보정 후 캘리브레이션 오차, 보정 후 구간 폭", "6장", "20~21쪽"],
    ["06", "결론", "연구 질문별 답, 선행연구와의 관계, 기여와 실무적 의미, 한계와 향후 연구", "7장", "22~25쪽"]];
  items.forEach(([no, t, d, ch, p], i) => { const y = 1.2 + i * 0.92;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y, w: 0.7, h: 0.72, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(no, { x: 0.8, y, w: 0.7, h: 0.72, fontFace: F, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addShape(pres.shapes.RECTANGLE, { x: 1.6, y, w: 10.9, h: 0.72, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, fontSize: 16, color: C.navy, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.gray } }], { x: 1.8, y, w: 8.9, h: 0.72, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: ch, options: { bold: true, color: C.blue, breakLine: true } }, { text: p, options: { color: C.gray } }], { x: 10.8, y, w: 1.55, h: 0.72, fontFace: F, fontSize: 12, align: "right", valign: "middle", margin: 0, isTextBox: true }); });
  foot(s, 2, "1장 1.4 논문 구성"); }
// 3 연구 배경
{ const s = S(); head(s, 3, "연구 배경", "TSFM의 예측구간을 위험 관리에 쓰려면 실제값이 약속한 비율만큼 들어가야 하지만, 선행연구는 점 예측만 평가하였다", "배경");
  vsteps(s, [["TSFM", "대규모 시계열 데이터로 미리 학습해 둔 모델. 다시 학습하지 않고 과거 값만 넣어 예측(제로샷 예측). 예: Chronos, TimesFM, Moirai"],
    ["선행연구: 금융 수익률의 점 예측", "결과는 비교 대상에 따라 달랐고(앙상블 모형보다 낮음, 딥러닝보다 나으나 랜덤워크보다 유의하게 나은 과제는 10개 중 2개), 예측구간은 평가하지 않음"],
    ["실무: 예측구간을 위험 한도와 VaR로 씀", "80% 예측구간이라면 일정 기간 동안 실제값이 구간에 들어간 비율이 80%가 되어야 함"],
    ["금융 특성: 군집, 두꺼운 꼬리, 국면 전환", "금융 특성을 조절한 합성 데이터 진단 연구는 처음부터 학습한 모델만 다루고, 사전학습 TSFM의 예측구간은 다루지 않음"]],
    0.45, 1.8, 7.9, 1.0, 0.22);
  box(s, 8.6, 1.8, 4.28, 4.94, "캘리브레이션 오차", [[null, "실제값이 80% 예측구간에 들어간 비율 − 80%"], ["음수", "실제값이 덜 들어감 → 위험을 작게 봄"], ["양수", "실제값이 더 들어감 → 위험을 크게 봄"], ["허용 범위", "크기 2%p 이내"]],
    "아직 확인되지 않은 것: 실제값이 약속한 비율만큼 들어가는지, 오차의 요인, 보정의 효과", 13);
  foot(s, 3, "1장 1.1"); }
// 4 새로운 점
{ const s = S(); head(s, 4, "선행연구 대비 새로운 점", "기존 연구가 다루지 않은 사전학습 TSFM의 금융 예측구간을 캘리브레이션 오차로 평가하고, 요인을 나누고, 재학습 없이 보정한다", "배경");
  table(s, [["연구 갈래", "기존 연구가 다룬 것", "다루지 않은 것", "본 연구의 새로운 점"],
    ["금융 수익률의 TSFM 평가", "금융 수익률의 점 예측 정확도", "예측구간의 캘리브레이션", "Novelty 1  금융 수익률에서 TSFM 예측구간의 캘리브레이션 오차 평가"],
    ["합성 데이터 진단", "금융 특성을 조절한 합성 데이터로, 처음부터 학습한 모델 진단", "사전학습 TSFM의 예측구간", "Novelty 2  실제 종목에서 측정한 강도로 만든 합성 데이터로 오차의 요인 진단"],
    ["콘포멀 보정", "모델과 관계없이 구간을 목표 비율에 맞추는 방법", "금융 수익률의 TSFM 예측구간에 적용", "Novelty 3  재학습 없는 보정의 효과와 구간 폭 비용 측정"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [2.6, 3.3, 2.9, 3.63], fontSize: 13, boldFirst: true, rowH: [0.5, 1.15, 1.15, 1.15] });
  s.addText("Novelty 1~3에서 각각 RQ1~RQ3이 나온다 → 다음 쪽", { x: 0.45, y: 6.35, w: 12.4, h: 0.4, fontFace: F, fontSize: 13, color: C.blue, bold: true, margin: 0, isTextBox: true });
  foot(s, 4, "1장 1.1, 표 1-1"); }
// 5 연구 질문과 가설
{ const s = S(); head(s, 5, "연구 질문과 가설", "세 질문을 세우고, 질문마다 실험 전에 가설을 정하였다", "배경");
  table(s, [["연구 질문", "가설", "데이터"],
    ["Novelty 1 → RQ1\nTSFM이 예측한 확률분포의 80% 예측구간에 실제값이 80% 확률로 들어가는가?", "H1: 실제 주식에서 TSFM의 분포 정확도는 RW보다 높다.", "특성이 없는 합성 데이터,\n실제 주식 10종목"],
    ["Novelty 2 → RQ2\n캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "H2-1: 군집이 강해질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-2: 꼬리가 두꺼워질수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-3: 국면 전환이 많이 발생할수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-4: 국면 전환의 크기가 클수록 80% 예측구간에 실제값이 덜 들어간다.\nH2-5: 금융 특성마다 캘리브레이션 오차는 다르다.", "합성 데이터 17개 시나리오,\n실제 주식 10종목"],
    ["Novelty 3 → RQ3\nTSFM 예측에 보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가?", "H3: 적응형 콘포멀 예측으로 보정하면 캘리브레이션 오차가 0에 수렴한다.", "합성 데이터와 실제 주식"]],
    { x: 0.45, y: 1.8, w: 12.43, colW: [4.0, 5.9, 2.53], fontSize: 12, rowH: [0.42, 0.95, 2.4, 0.95] });
  s.addText("H2는 금융 특성이 예측을 어렵게 한다는 선행연구[8]에 따라 세웠다. RW: 주가가 랜덤워크를 따른다고 보고, 입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포", { x: 0.45, y: 6.4, w: 12.4, h: 0.5, fontFace: F, fontSize: 11, color: C.gray, margin: 0, isTextBox: true });
  foot(s, 5, "1장 1.2, 1.3, 3장 3.1, 표 3-1"); }
// 6 실험 개요
{ const s = S(); head(s, 6, "실험 개요", "합성 데이터와 실제 주식에 같은 절차로 예측, 평가, 보정, 보정 후 평가를 하였다", "연구 설계");
  fit(s, "figs/v5/fig3_1_실험흐름.png", 0.45, 1.8, 6.6, 5.0);
  s.addText("평가 단위: 80거래일 = 초기화 기간 20일 + 평가 기간 60일", { x: 7.3, y: 1.8, w: 5.58, h: 0.35, fontFace: F, fontSize: 13, bold: true, color: C.navy, margin: 0, isTextBox: true });
  fit(s, "figs/v5/fig3_2_평가단위.png", 7.3, 2.2, 5.58, 2.05);
  stat(s, 7.3, 4.5, 1.78, 1.25, "19개", "실험 조건");
  stat(s, 9.2, 4.5, 1.78, 1.25, "6,000일", "합성: 시나리오와\n조건마다 평가일");
  stat(s, 11.1, 4.5, 1.78, 1.25, "17,700일", "실제: 10종목\n평가일");
  s.addText("한 달(20일) 기록을 모은 뒤 한 분기(60일) 쓰고 점검하는 상황을 가정. 보정 전후 구간은 같은 평가 기간 60일에서 비교", { x: 7.3, y: 5.9, w: 5.58, h: 0.8, fontFace: F, fontSize: 11.5, color: C.gray, margin: 0, valign: "top", isTextBox: true });
  foot(s, 6, "3장 3.2, 그림 3-1, 그림 3-2, 표 3-2"); }
// 7 합성 데이터
{ const s = S(); head(s, 7, "합성 데이터", "실제 10종목에서 측정한 강도로, 같은 난수에 금융 특성을 하나씩 넣어 17개 시나리오를 만들었다", "연구 설계");
  vsteps(s, [["① 실제 10종목에서 강도 측정", "군집 α + β와 꼬리 자유도는 GARCH-t로, 전환 빈도와 크기는 마르코프 전환 모형으로"],
    ["② 강도 단계 정하기", "L1 특성 없음, L3 가장 약한 종목, L4 중간 종목, L5 가장 강한 종목, L2는 L1과 L3의 중간(전환 빈도 L5는 두 배)"],
    ["③ 특성을 하나씩 넣어 생성", "L1 + 4개 특성 × L2~L5 = 17개 시나리오, 시나리오마다 시계열 100개. 평균 0, 표준편차 2.11%로 같게, 같은 번호의 시계열은 같은 난수"],
    ["④ 평가 절차 확인", "데이터를 만든 분포를 아는 오라클 모형의 캘리브레이션 오차 −0.7~+0.2%p"]],
    0.45, 1.8, 6.6, 1.05, 0.22, i => (i === 3 ? C.greenL : null));
  fit(s, "figs/v5/fig3_4_합성특성.png", 7.25, 1.75, 5.63, 5.15);
  foot(s, 7, "3장 3.3.1, 4장 4.1, 그림 3-4", [["B1 합성 데이터 구현", P.B1]]); }
// 8 실제 주식
{ const s = S(); head(s, 8, "실제 주식", "미국과 한국의 대형주 10종목을 2017년부터 겹치지 않는 80일 평가 단위로 나누어 평가하였다", "연구 설계");
  table(s, [["항목", "내용"], ["미국 5종목", "AAPL, AMZN, GOOG, JPM, META"], ["한국 5종목", "삼성전자, SK하이닉스, 현대차, 한국전력, 현대모비스"], ["자료 기간", "2015년 1월 2일 ~ 2026년 9월 22일(일별 종가)"], ["평가 대상 기간", "2017년 1월 2일 ~ 2026년 9월 22일"], ["평가 단위", "10종목 합계 295개(평가일 17,700일)"]],
    { x: 0.45, y: 1.85, w: 7.6, colW: [1.9, 5.7], fontSize: 13, boldFirst: true, rowH: 0.62 });
  box(s, 8.35, 1.85, 4.53, 4.9, "고른 방법과 처리", [["미국 종목", "같은 TSFM의 점 예측을 평가한 선행연구와 같게"], ["한국 종목", "평가를 시작하는 2017년 1월 2일의 시가총액 순. 현재 시가총액으로 고르면 크게 성장한 종목만 들어가는 편향"], ["자료", "미국 yfinance, 한국 FinanceDataReader. 거래량이 0인 날은 뺌"], ["평가 단위", "보정 기록을 단위마다 새로 쌓으므로 종목마다 80일씩 겹치지 않게 자름"]]);
  foot(s, 8, "3장 3.3.2, 표 3-3"); }
// 9 예측 방법
{ const s = S(); head(s, 9, "예측 방법", "TSFM 4종과 입력 조건 4개를 조합한 16개 조건에 기준 모형 3개 조건을 더해 19개 실험 조건으로 예측하였다", "연구 설계");
  const models = ["Chronos-T5", "Chronos-2", "TimesFM", "Moirai"], inputs = ["로그수익률 21일", "가격 21일", "로그수익률 252일", "가격 252일"];
  const gx = 2.25, gy = 2.25, cw = 1.35, ch = 0.62;
  inputs.forEach((t, j) => s.addText(t, { x: gx + j * cw, y: gy - 0.5, w: cw - 0.06, h: 0.45, fontFace: F, fontSize: 11, bold: true, color: C.navy, align: "center", valign: "middle", margin: 0, isTextBox: true }));
  models.forEach((m, i) => { s.addText(m, { x: 0.45, y: gy + i * ch, w: 1.7, h: ch - 0.06, fontFace: F, fontSize: 12, bold: true, color: C.navy, align: "right", valign: "middle", margin: 0, isTextBox: true });
    inputs.forEach((_, j) => s.addShape(pres.shapes.RECTANGLE, { x: gx + j * cw, y: gy + i * ch, w: cw - 0.06, h: ch - 0.06, fill: { color: C.light }, line: { color: C.light } })); });
  s.addText("TSFM 16개 조건(제로샷)", { x: gx, y: gy + 4 * ch + 0.02, w: 4 * cw, h: 0.35, fontFace: F, fontSize: 12, bold: true, color: C.blue, align: "center", margin: 0, isTextBox: true });
  const by = gy + 4 * ch + 0.55;
  [["RW 21일", C.panel], ["RW 252일", C.panel], ["GARCH-t 252일", C.panel]].forEach(([t, c], j) => { s.addShape(pres.shapes.RECTANGLE, { x: gx + j * 1.8, y: by, w: 1.7, h: 0.55, fill: { color: c }, line: { color: C.line } });
    s.addText(t, { x: gx + j * 1.8, y: by, w: 1.7, h: 0.55, fontFace: F, fontSize: 12, bold: true, color: C.text, align: "center", valign: "middle", margin: 0, isTextBox: true }); });
  s.addText("기준 모형 3개 조건", { x: 0.45, y: by, w: 1.7, h: 0.55, fontFace: F, fontSize: 12, bold: true, color: C.navy, align: "right", valign: "middle", margin: 0, isTextBox: true });
  box(s, 8.35, 1.8, 4.53, 4.95, "설정", [["출력", "모델마다 출력 형태가 달라 모두 0.1~0.9 분위수 9개로 맞추고, 0.1 분위수와 0.9 분위수 사이를 80% 예측구간으로 씀"], ["입력 형태", "TSFM에 주가를 어떤 형태로 넣을지 정해진 답이 없어 두 가지. 가격 입력은 예측한 가격 분위수를 로그수익률로 바꿔 평가"], ["GARCH-t", "날마다 다시 추정. 관측치가 적으면 추정이 치우쳐 252일만"], ["오라클 모형", "합성 데이터를 만든 분포를 아는 검증 기준(실제 주식에서는 만들 수 없음)"]]);
  foot(s, 9, "3장 3.4"); }
// 10 보정 방법
{ const s = S(); head(s, 10, "보정 방법: 적응형 콘포멀 예측", "모델은 그대로 두고, 실제값이 구간을 벗어난 정도에 따라 날마다 구간의 양 끝을 옮긴다", "연구 설계");
  chips(s, [["① 콘포멀 점수", "실제값이 구간을 벗어난 거리\n÷ 그날 구간 폭\n(안이면 음수, 밖이면 양수)"], ["② 구간 옮기기", "지난 점수 가운데 80%가 그 이하인 점수 Q로\n양 끝을 Q × 구간 폭만큼 바깥으로\n(Q가 음수이면 좁아짐)"], ["③ 비율 고치기", "벗어난 날: Q를 고르는 비율을 올림\n들어간 날: 조금 내림\n→ 벗어나는 날의 비율이 20%에 가까워짐"]], 0.45, 1.8, 12.43, 1.45, 0.4);
  fit(s, "figs/v5/fig2_1_적응형콘포멀.png", 0.45, 3.45, 8.1, 3.4);
  box(s, 8.75, 3.45, 4.13, 3.35, "본 연구의 적용", [["대상", "TSFM, 기준 모형, 오라클 모형의 예측구간 모두"], ["단위", "합성은 시계열마다, 실제는 종목마다 평가 단위별로"], ["초기화 기간", "처음 20일은 점수만 모으고 평가하지 않음"]]);
  foot(s, 10, "2장 2.5, 그림 2-1, 3장 3.5"); }
// 11 평가 방법
{ const s = S(); head(s, 11, "평가 방법", "주지표는 캘리브레이션 오차이고, 통계적 유의성과 허용 범위를 함께 보고 가설을 판정하였다", "연구 설계");
  [["캘리브레이션 오차 (주지표)", "80% 예측구간에 실제값이 들어가는지"], ["분위수 손실", "예측 분포 전체의 정확도(RW 대비 개선율)"], ["구간 폭", "보정으로 오차를 맞춘 뒤 비교"]].forEach(([t, d], i) => { const x = 0.45 + i * 2.67;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.8, w: 2.55, h: 1.0, fill: { color: i === 0 ? C.light : C.panel }, line: { color: i === 0 ? C.blue : C.panel } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 12.5, breakLine: true } }, { text: d, options: { fontSize: 11, color: C.text } }], { x: x + 0.08, y: 1.8, w: 2.39, h: 1.0, fontFace: F, align: "center", valign: "middle", margin: 0, isTextBox: true }); });
  table(s, [["가설", "비교하는 것", "검정"],
    ["H1", "실제 주식에서 같은 날, 같은 종목의 TSFM과 RW의 분위수 손실", "달력 월별 평균 차이의 t검정"],
    ["H2-1~H2-4", "같은 번호의 시계열에서 L1과 L5의 캘리브레이션 오차", "Wilcoxon 부호순위 검정"],
    ["H2-5", "같은 번호의 시계열에서 네 특성의 캘리브레이션 오차(L4와 L5의 평균)", "Friedman 검정"],
    ["H3", "보정 후 캘리브레이션 오차", "동등성 검정: 90% 신뢰구간(부트스트랩)이 허용 범위 안인지"]],
    { x: 0.45, y: 3.0, w: 7.9, colW: [1.35, 3.95, 2.6], fontSize: 11.5, boldFirst: true });
  s.addText("16개 실험 조건에서 반복하는 검정은 Holm 방법으로 p값을 보정. 요인은 분산분석으로 봄", { x: 0.45, y: 6.4, w: 7.9, h: 0.35, fontFace: F, fontSize: 11, color: C.gray, margin: 0, isTextBox: true });
  box(s, 8.6, 1.8, 4.28, 4.95, "허용 범위 2%p", [["정한 방법", "실무에서 의미가 있다고 볼 가장 작은 차이로, 실험 전에 정함[30]"], ["뜻", "벗어나는 날의 비율이 목표 20%에서 18~22%로 달라지는 크기"], ["표준오차와 비교", "6,000일 평가의 표준오차 약 0.5%p의 네 배 가까이"], ["판정", "가설 방향으로 유의 + 2%p 초과 → 지지, 유의하나 2%p 안 → 유의하나 작음, 반대로 유의 → 반대 방향"]]);
  foot(s, 11, "3장 3.6, 표 3-4, 2장 2.3, 2.6", [["B2 허용 범위의 근거", P.B2]]); }
// 12 RQ1 L1
{ const s = S(); head(s, 12, "특성이 없는 합성 데이터의 오차", "금융 특성이 없는 L1에서도 TSFM 16개 실험 조건 가운데 8개가 허용 범위를 벗어났다", "RQ1");
  fit(s, "figs/v5/fig4_1_L1오차.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "읽는 법과 숫자", [["점", "L1의 오차, 막대는 17개 시나리오의 범위, 초록 띠는 허용 범위"], ["오라클 모형", "−0.7~+0.2%p → 평가 절차에는 문제가 없음"], ["L1 범위", "Chronos-T5 가격 21일 −4.7%p ~ TimesFM 가격 252일 +7.6%p"], ["입력에 따라", "21일 입력은 Chronos-2를 빼면 −4.7~−2.5%p. Chronos-2는 네 조건 모두 허용 범위 안"]],
    "특성이 없는데도 오차가 나므로, 오차는 모델이 낸 예측 분포에서 생겼다");
  foot(s, 12, "4장 4.1, 그림 4-1"); }
// 13 RQ1 실제
{ const s = S(); head(s, 13, "실제 주식의 오차", "실제 10종목에서도 TSFM 16개 실험 조건 가운데 8개가 허용 범위를 벗어났다", "RQ1");
  fit(s, "figs/v5/fig4_2_실제오차.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "읽는 법과 숫자", [["점", "검은 점 10종목 전체, 파란 삼각형 미국 5종목, 빨간 역삼각형 한국 5종목"], ["범위", "Chronos-T5 가격 252일 −3.8%p ~ TimesFM 가격 252일 +7.7%p"], ["L1과 같은 모습", "Chronos-2는 네 조건 모두 허용 범위 안, TimesFM 가격 252일은 실제값이 지나치게 많이 들어감"]],
    "실제 주식에서도 실험 조건의 절반이 허용 범위를 벗어났다");
  foot(s, 13, "4장 4.2, 그림 4-2", [["B4 사전학습 데이터", P.B4]]); }
// 14 RQ1 H1
{ const s = S(); head(s, 14, "RW와 비교한 분포 정확도 (H1)", "16개 조건 가운데 12개에서 RW의 분위수 손실이 더 작아, H1은 지지되지 않았다", "RQ1");
  fit(s, "발표/v16/figs/s11_RW대비.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "숫자", [["12개", "RW가 유의하게 나음(손실이 0.8~9.8% 큼). 21일 입력과 가격 입력"], ["3개", "차이 없음(수익률 252일)"], ["1개", "Chronos-2 수익률 252일 +0.9%. 유의하나 허용 범위(2%)보다 작음"], ["RW", "입력 기간 로그수익률의 평균과 표준편차만으로 만든 가장 단순한 분포"]],
    "H1 지지되지 않음. TSFM은 252일을 로그수익률로 넣었을 때만 RW 수준");
  foot(s, 14, "4장 4.3, 표 4-1", [["B5 분위수 손실", P.B5]]); }
// 15 RQ2 H2-1~4
{ const s = S(); head(s, 15, "금융 특성의 강도와 오차 (H2-1~H2-4)", "예상과 달리 금융 특성을 강하게 넣어도 대부분의 경우 캘리브레이션 오차는 크게 달라지지 않았다", "RQ2");
  fit(s, "발표/v16/figs/s12_특성강도.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "가설별 판정 (TSFM 16개 조건)", [["H2-1 군집", "두 조건만 지지(Chronos-2 가격 252일 −2.5%p, Moirai 가격 21일 −2.0%p)"], ["H2-2 꼬리", "11개 조건에서 반대 방향(실제값이 더 들어감)"], ["H2-3 전환 빈도", "7개 조건에서 반대 방향(모두 2%p 미만)"], ["H2-4 전환 크기", "유의한 변화 없음"]],
    "금융 특성을 강하게 넣어도 오차는 대부분 크게 달라지지 않았다");
  foot(s, 15, "5장 5.1, 표 5-1"); }
// 16 꼬리
{ const s = S(); head(s, 16, "꼬리가 반대 방향인 이유", "표준편차가 같으면 꼬리가 두꺼운 분포는 가운데에 값이 더 많아, 80% 예측구간에 실제값이 더 들어간다", "RQ2");
  fit(s, "발표/v16/figs/s13_꼬리.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "근거", [["이론", "표준편차를 정확히 알고 정규분포로 80% 구간을 만들어도, 데이터가 꼬리 L5의 t분포이면 실제값이 +6.6%p 더 들어감"], ["RW 252일", "정규분포로 구간을 만드는 RW의 변화 +6.8%p로 이론과 거의 같음"], ["TSFM", "+0.2~+3.2%p로 그보다 작음"], ["국면 전환", "두 국면이 섞이면 꼬리가 두꺼운 분포가 되어 같은 방향(RW 252일 +5.5~+7.0%p)"]]);
  foot(s, 16, "5장 5.1, 2장 2.1.2"); }
// 17 H2-5
{ const s = S(); head(s, 17, "금융 특성 사이의 비교 (H2-5)", "16개 조건 가운데 10개에서 특성마다 오차가 달랐고, 10개 모두 군집이 실제값을 가장 덜 담았다", "RQ2");
  fit(s, "발표/v16/figs/s14_특성비교.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "숫자", [["판정", "지지 10개, 유의하나 작음 2개, 지지되지 않음 4개 → H2-5 지지"], ["차이가 생긴 이유", "군집은 실제값이 덜 들어가게 하고, 꼬리와 국면 전환은 더 들어가게 하거나 거의 바꾸지 않음"], ["예", "Chronos-2 가격 252일: 군집 −2.5%p, 꼬리 +2.9%p, 전환 빈도 +0.4%p, 전환 크기 −0.3%p"]]);
  foot(s, 17, "5장 5.2, 표 5-2"); }
// 18 실제 주식과 합성 데이터
{ const s = S(); head(s, 18, "실제 주식과 합성 데이터의 비교", "금융 특성이 함께 나타나는 실제 주식의 오차는 특성이 없는 L1의 오차와 가까웠다", "RQ2");
  fit(s, "figs/v5/fig5_1_L1과_실제.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "숫자 (19개 실험 조건)", [["차이", "평균 1.1%p, 가장 큰 차이는 RW 252일의 3.6%p"], ["TimesFM 가격 252일", "L1 +7.6%p, 실제 +7.7%p로 거의 같음"], ["상관계수", "0.90(TimesFM 가격 252일 제외 0.79)"], ["같은 모습", "21일 입력은 덜 들어가고, TimesFM 가격 252일은 지나치게 많이 들어감"]],
    "실제 주식의 오차는 특성이 없는 데이터의 오차와 같은 방향으로 움직였다");
  foot(s, 18, "5장 5.3, 그림 5-1"); }
// 19 요인
{ const s = S(); head(s, 19, "캘리브레이션 오차를 만든 요인", "오차 변동의 90% 이상을 실험 조건이 설명하였다", "RQ2");
  fit(s, "figs/v5/fig5_2_ANOVA.png", 0.45, 1.8, 7.7, 4.1);
  box(s, 8.4, 1.8, 4.48, 4.1, "이원 분산분석 (TSFM 16개 조건)", [["합성 데이터", "실험 조건 90.0%, 시나리오 7.3%, 나머지 2.6%"], ["실제 주식", "실험 조건 91.8%, 종목 0.7%, 나머지 7.5%"], ["TimesFM 가격 252일 제외", "합성: 실험 조건 76.3%, 시나리오 18.2%\n실제: 실험 조건 83.4%, 종목 1.4%"]]);
  band(s, 6.1, "RQ2의 답: 캘리브레이션 오차에 가장 큰 영향을 준 요인은 금융 특성보다 모델의 종류와 입력 설정이었다");
  foot(s, 19, "5장 5.4, 5.5, 그림 5-2"); }
// 20 H3
{ const s = S(); head(s, 20, "보정 후 캘리브레이션 오차 (H3)", "합성 데이터 340개 경우와 실제 주식 19개 조건 모두 허용 범위 안으로 들어와 H3이 지지되었다", "RQ3");
  fit(s, "figs/v5/fig6_1_보정전후_오차.png", 0.45, 1.8, 7.9, 5.05);
  box(s, 8.6, 1.8, 4.28, 5.05, "숫자", [["340개 경우", "19개 실험 조건과 오라클 모형 × 17개 시나리오"], ["보정 후 오차", "합성 −0.2~+0.7%p, 실제 −0.1~+0.3%p"], ["방향과 관계없이", "덜 들어가던 조건은 넓히고, 지나치게 많이 들어가던 TimesFM 가격 252일은 좁힘"]],
    "H3 지지: 보정하면 캘리브레이션 오차가 허용 범위 안으로 들어왔다");
  foot(s, 20, "6장 6.1, 그림 6-1"); }
// 21 구간 폭
{ const s = S(); head(s, 21, "보정 후 구간 폭", "구간은 대체로 넓어졌고, 오라클 모형 구간의 1.05~1.48배였다", "RQ3");
  table(s, [["조건", "원래 구간 대비", "오라클 모형 구간 대비"],
    ["TSFM 252일 입력 (TimesFM 가격 252일 제외)", "0.99~1.28배", "1.05~1.24배"],
    [{ text: "TimesFM 가격 252일", options: { bold: true, color: C.red } }, { text: "0.81~0.92배 (좁아짐)", options: { bold: true, color: C.red } }, "1.10~1.20배"],
    ["TSFM 21일 입력", "1.01~1.24배", "1.14~1.48배"],
    ["RW 21일 / 252일", "1.03~1.17배 / 0.87~1.06배", "1.11~1.28배 / 1.05~1.12배"],
    ["오라클 모형에 보정 적용", "1.05~1.09배", "1.05~1.09배"]],
    { x: 0.45, y: 1.85, w: 7.9, colW: [3.5, 2.2, 2.2], fontSize: 12.5, rowH: 0.62 });
  s.addText("합성 데이터, 17개 시나리오의 범위. 원래 구간 대비 = 보정 후 폭 ÷ 보정 전 폭, 오라클 모형 구간 대비 = 보정 후 폭 ÷ 오라클 모형 구간의 폭", { x: 0.45, y: 5.75, w: 7.9, h: 0.6, fontFace: F, fontSize: 11, color: C.gray, margin: 0, isTextBox: true });
  box(s, 8.6, 1.85, 4.28, 4.95, "읽는 법", [["오라클 모형", "데이터를 생성한 분포로 예측구간을 낸 모형. 날마다 80%를 맞히는 가장 좁은 구간"], ["비용", "보정 후 구간은 오라클 모형 구간보다 5~48% 넓음. 252일 입력이 21일보다 오라클에 가까움"], ["기본 비용", "오라클 모형을 보정해도 1.05~1.09배 → 지난 기록만으로 구간을 맞추는 데 드는 비용"]],
    "RQ3의 답: 오차는 줄었지만 구간은 대체로 넓어졌다");
  foot(s, 21, "6장 6.2, 표 6-1"); }
// 22 답
{ const s = S(); head(s, 22, "연구 질문별 답", "세 질문의 답과 가설 판정", "결론");
  table(s, [["연구 질문", "답", "가설 판정과 근거"],
    ["RQ1  80% 예측구간에 실제값이 80% 확률로 들어가는가?", "들어가지 않는 경우가 많았다", "L1과 실제 모두 TSFM 16개 조건 중 8개가 허용 범위 밖\nH1 지지되지 않음: 12개 조건에서 RW가 나음"],
    ["RQ2  캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "모델의 종류와 입력 설정", "H2-1 두 조건만 지지, H2-2와 H2-3 반대 방향, H2-4 지지되지 않음, H2-5 지지(10개)\n오차 변동의 90% 이상을 실험 조건이 설명"],
    ["RQ3  보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가?", "오차는 허용 범위 안으로 줄었고, 폭은 대체로 넓어졌다", "H3 지지: 합성 340개 경우, 실제 19개 조건 모두\n폭은 오라클 모형 구간의 1.05~1.48배"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [4.0, 2.9, 5.53], fontSize: 13, rowH: [0.45, 1.35, 1.5, 1.35] });
  foot(s, 22, "7장 7.1, 표 7-1"); }
// 23 선행연구와의 관계
{ const s = S(); head(s, 23, "선행연구와의 관계", "점 예측 연구와 같은 결과를 분포에서도 확인하였고, 금융 특성의 영향은 합성 데이터 진단 연구와 강조점이 다르다", "결론");
  table(s, [["선행연구", "선행연구의 결과", "본 연구의 결과", "관계"],
    ["금융 수익률의 TSFM 점 예측 평가[4, 5]", "제로샷 TSFM의 표본 외 R²가 음수였고[4], 랜덤워크보다 유의하게 나은 과제는 두 개뿐이었다[5]", "예측 분포 전체의 정확도도 RW보다 높지 않았다", { text: "같은 방향. 점 예측에서 예측 분포로 넓힘", options: { bold: true, color: C.green } }],
    ["합성 데이터 진단(FinStressTS)[8]", "합성 데이터의 구조에 따라 모델 간 우열이 달라졌다", "특성마다 오차는 달랐지만 실험 조건 사이의 차이보다 훨씬 작았다", { text: "강조점이 다름. 처음부터 학습한 모델과 CRPS ↔ 제로샷 TSFM과 80% 구간의 캘리브레이션 오차", options: { bold: true, color: C.blue } }],
    ["적응형 콘포멀 예측[10]", "분포가 바뀌는 자료에서도 벗어나는 날의 장기 비율이 목표에 가까워진다", "모든 경우 캘리브레이션 오차가 허용 범위 안", { text: "같음", options: { bold: true, color: C.green } }]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [2.7, 3.3, 3.1, 3.33], fontSize: 12.5, boldFirst: true, rowH: [0.45, 1.25, 1.45, 1.1] });
  s.addText("꼬리와 전환 빈도가 실제값을 더 담게 한 것은 분포 모양에서 온 효과이므로, 지표와 구간 수준이 다르면 특성의 영향도 다르게 나타날 수 있다", { x: 0.45, y: 6.3, w: 12.4, h: 0.5, fontFace: F, fontSize: 11.5, color: C.gray, margin: 0, isTextBox: true });
  foot(s, 23, "7장 7.2"); }
// 24 기여
{ const s = S(); head(s, 24, "연구 기여와 실무적 의미", "TSFM의 예측구간은 보정을 함께 쓰고, RW 같은 단순한 기준 모형과 비교해 확인한 뒤 써야 한다", "결론");
  [["기여 1", "금융 수익률에 대한 TSFM의 예측구간을 캘리브레이션 오차로 평가", "실험 조건의 50%가 허용 범위를 벗어남 → 쓰기 전에 확인해야 한다는 근거"],
   ["기여 2", "금융 특성을 하나씩 넣은 합성 데이터로 오차의 요인을 나눔", "오차의 변동은 대부분 모델과 입력 설정에서 옴 → 먼저 볼 곳은 모델과 입력 설정"],
   ["기여 3", "제로샷 예측에 적응형 콘포멀 예측을 적용하고, 늘어난 폭을 오라클 모형 구간과 비교", "모든 경우 허용 범위 안, 폭은 1.05~1.48배 → 재학습 없이 고치는 방법과 그 비용"]].forEach(([t, a, b], i) => {
    const x = 0.45 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 2.75, fill: { color: "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 0.45, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(t, { x, y: 1.85, w: 4.03, h: 0.45, fontFace: F, fontSize: 14, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: a, options: { bold: true, color: C.navy, breakLine: true, paraSpaceAfter: 8 } }, { text: b, options: { color: C.text } }], { x: x + 0.15, y: 2.4, w: 3.73, h: 2.1, fontFace: F, fontSize: 12.5, valign: "top", margin: 0, isTextBox: true }); });
  box(s, 0.45, 4.8, 12.43, 2.0, "실무적 의미", [["함께 쓸 것", "보정을 함께 적용하고, RW 같은 단순한 기준 모형과 비교해 확인한 뒤 쓴다(보정 후에도 분포 정확도는 RW보다 높지 않음)"], ["VaR", "80% 예측구간의 하한을 VaR 10%로 쓰면, 10종목 중 8종목 이상에서 Kupiec 검정을 통과한 조건이 보정 전 8개 → 보정 후 14개"], ["앞으로의 TSFM", "적응형 콘포멀 예측은 모델의 제로샷 예측만 활용하므로 새 TSFM에도 적용할 수 있다"]]);
  foot(s, 24, "7장 7.3", [["B3 VaR와 Kupiec 검정", P.B3]]); }
// 25 한계
{ const s = S(); head(s, 25, "한계와 향후 연구", "결론은 80% 예측구간, 다음 날 예측, 대형주 10종목, 종가 입력에 한정된다", "결론");
  [["① 구간 수준", "80% 예측구간만 평가(네 TSFM이 공통으로 내는 가장 넓은 구간). 꼬리의 영향은 분포 모양에서 온 것이라 95%, 99% 구간에서는 방향이 다를 수 있음", "극단 분위수를 내는 모델로 95%, 99% 구간에서 확인"],
   ["② 데이터와 입력", "입력은 종가 하나. 2017년 기준 미국과 한국 대형주 10종목, 다음 날 예측만", "거래량 등 외부 변수, 다른 자산과 시장, 여러 날 뒤의 예측"],
   ["③ 실험 설계", "금융 특성을 하나씩만 넣어 상호작용은 확인하지 못함. 평가 단위와 초기화 기간의 길이는 고정", "특성을 섞은 시나리오, 기간을 바꾸어 보정이 안정되는 기간 확인"]].forEach(([t, a, b], i) => {
    const x = 0.45 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 3.0, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 15, breakLine: true, paraSpaceAfter: 10 } }, { text: "한계", options: { bold: true, color: C.red, breakLine: true } }, { text: a, options: { breakLine: true, paraSpaceAfter: 12 } }, { text: "향후 연구", options: { bold: true, color: C.green, breakLine: true } }, { text: b }],
      { x: x + 0.2, y: 2.0, w: 3.63, h: 2.8, fontFace: F, fontSize: 13.5, color: C.text, valign: "top", margin: 0, isTextBox: true }); });
  foot(s, 25, "7장 7.4, 7.5"); }
// 26 질의응답
{ const s = S(); s.background = { color: "FFFFFF" };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.28, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("감사합니다\n질의응답", { x: 1.0, y: 1.9, w: 8, h: 1.8, fontFace: F, fontSize: 36, bold: true, color: C.navy, margin: 0, isTextBox: true });
  const ap = [["B1", "합성 데이터 구현"], ["B2", "허용 범위 2%p의 근거"], ["B3", "VaR와 Kupiec 검정"], ["B4", "사전학습 데이터의 금융 비중"], ["B5", "분위수 손실"]];
  s.addText(ap.flatMap(([k, t], i) => [{ text: `${k} ${t}`, options: { color: C.blue, hyperlink: { slide: P[k] } } }, ...(i < ap.length - 1 ? [{ text: "   ·   ", options: { color: C.gray } }] : [])]), { x: 1.0, y: 4.1, w: 11.5, h: 0.5, fontFace: F, fontSize: 13, margin: 0, isTextBox: true });
  s.addText("발표자: 김승민   |   지도교수: 노영균", { x: 1.0, y: 4.9, w: 8, h: 0.4, fontFace: F, fontSize: 14, color: C.text, margin: 0, isTextBox: true }); }
// 부록
function app(key, title, msg, back, body, src) {
  const s = S(); head(s, 0, `부록 ${key}: ${title}`, msg, null);
  body(s);
  s.addText([{ text: "원고: " + src + "   |   ", options: { color: C.gray } }, { text: `← ${back}쪽으로`, options: { color: C.blue, hyperlink: { slide: back } } }], { x: 0.45, y: 7.02, w: 11.0, h: 0.32, fontFace: F, fontSize: 9.5, margin: 0, isTextBox: true });
  s.addShape(pres.shapes.LINE, { x: 0.45, y: 6.98, w: 12.43, h: 0, line: { color: C.line, width: 0.75 } });
}
app("B1", "합성 데이터 구현", "세 특성은 2장의 식을 numpy로 직접 구현해 만들었고, 실제 종목의 강도 측정에는 arch와 statsmodels를 썼다", 7, s => {
  table(s, [["특성", "식", "본 연구에서 정한 것"],
    ["군집", { text: eq("σ^2_t = ω + α r^2_{t−1} + β σ^2_{t−1}") }, "α+β만 단계별로 바꾸고 α : β = 1 : 9로 고정(10종목 α 비중 4~13% 안). ω는 장기 표준편차가 2.11%가 되도록"],
    ["꼬리", { text: eq("z_t = √((ν − 2) / ν) · T_t,   T_t ~ t_ν") }, "분산을 맞춘 t분포. 꼬리만 보기 위해 GARCH 없이 일별 표준편차를 고정"],
    ["국면 전환", { text: eq("r_t | S_t = s ~ N(0, σ^2_s),   P(S_t = j | S_{t−1} = i) = p_{ij}") }, "두 국면의 평균은 0. 국면을 바꿀 확률은 평균 지속 기간의 역수, 전환 크기는 두 국면의 표준편차 비"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [1.5, 4.9, 6.03], fontSize: 12.5, boldFirst: true, rowH: [0.45, 1.05, 0.9, 1.05] });
  box(s, 0.45, 5.4, 12.43, 1.4, "같은 난수", [[null, "시계열마다 정규난수를 한 번 뽑아 저장하고, 모든 시나리오가 그 난수에 특성 규칙만 씌운다. 그래서 L1과 L5의 차이는 특성 설정의 차이만 반영한다(라이브러리의 시뮬레이션 함수는 난수를 안에서 새로 뽑아 이 구조를 지키기 어려움)."]]);
}, "2장 2.1.2 식 2.2~2.5, 3장 3.3");
app("B2", "허용 범위 2%p의 근거", "2%p는 실무에서 의미가 있다고 볼 가장 작은 차이로 실험 전에 정하였다", 11, s => {
  box(s, 0.45, 1.85, 12.43, 2.7, "근거", [["원칙", "평가일이 많으면 실무상 의미 없는 작은 차이도 통계적으로 유의하게 나오므로, 의미 있는 가장 작은 차이를 미리 정한다[30]"], ["뜻", "80% 예측구간에서 2%p는 구간을 벗어나는 날의 비율이 목표 20%에서 18~22%로 달라지는 크기"], ["표준오차", "합성 데이터는 시나리오와 조건마다 6,000일을 평가하므로 캘리브레이션 오차의 표준오차가 약 0.5%p. 2%p는 그 네 배 가까이 → 캘리브레이션이 맞는 모델이 우연히 벗어날 가능성은 매우 작음"], ["분위수 손실", "RW 대비 2%를 허용 범위로 함"]], null, 15);
}, "3장 3.6");
app("B3", "VaR와 Kupiec 검정", "80% 예측구간의 하한을 VaR 10%로 쓰면, Kupiec 검정을 통과한 조건이 보정 전 8개에서 보정 후 14개로 늘었다", 24, s => {
  box(s, 0.45, 1.85, 12.43, 2.7, "방법과 결과", [["VaR 10%", "다음 날 로그수익률이 그 값보다 낮을 확률이 10%인 값 = 80% 예측구간의 하한"], ["Kupiec 검정", "VaR가 맞다면 VaR보다 낮은 날의 수가 확률 10%의 이항분포를 따른다는 점을 이용해, 관측한 비율이 10%에서 우연으로 보기 어려울 만큼 벗어났는지 본다"], ["분석", "실제 주식에서 종목마다 Kupiec 검정(유의수준 5%)을 하고, 10종목 가운데 8종목 이상에서 통과한 실험 조건의 수를 보정 전후로 비교(보조 분석)"], ["결과", "19개 실험 조건 가운데 보정 전 8개 → 보정 후 14개"]], null, 15);
}, "2장 2.4, 3장 3.6, 7장 7.3");
app("B4", "사전학습 데이터의 금융 비중", "네 TSFM의 사전학습 데이터에서 금융 데이터의 비중은 매우 작다", 13, s => {
  box(s, 0.45, 1.85, 12.43, 1.8, "근거", [["사전학습 데이터", "여러 분야의 공개 시계열과 합성 데이터"], ["예", "Moirai 계열이 쓰는 LOTSA 데이터에서 경제와 금융 분야는 M1, M3, M4 예측 대회 자료, FRED-MD, 비트코인 가격 등 23개 데이터셋으로 관측치의 약 0.1%이며, 개별 주식의 주가를 모은 데이터셋은 없다[3]"], ["사용 방식", "본 연구는 네 모델을 fine-tuning하지 않고 제로샷 예측으로 썼다"]], null, 15);
}, "2장 2.2");
app("B5", "분위수 손실", "분위수 손실은 예측 분포 전체의 정확도를 나타내며, 80% 예측구간이 맞는지는 따로 알려 주지 않는다", 14, s => {
  box(s, 0.45, 1.85, 12.43, 3.0, "정의와 쓰임", [["식", "L(y, q) = 0.1 (y − q) (y ≥ q), 0.9 (q − y) (y < q). 0.1 분위수의 예측값 q, 실제값 y. 다른 분위수는 0.1 자리에 그 분위수를, 0.9 자리에 1에서 그 분위수를 뺀 값을 넣음"], ["뜻", "0.1 분위수보다 낮은 값은 드물어야 하므로, 실제값이 낮게 나왔을 때 손실을 크게 매긴다. 예측값이 실제 분포의 분위수와 같을 때 손실의 평균이 가장 작다"], ["본 연구", "0.1~0.9 분위수 9개의 평균. RW 대비 개선율 = 1 − TSFM의 손실 ÷ RW의 손실"], ["주지표가 아닌 이유", "분위수 손실이 작아도 80% 예측구간에 실제값이 80% 들어간다는 보장은 없다. 그래서 캘리브레이션 오차를 주지표로 썼다[7, 19, 20]"]], null, 15);
}, "2장 2.3.2~2.3.3, 3장 3.6");

pres.writeFile({ fileName: "발표/석사학위논문_심사발표_v17.1.pptx" }).then(f => console.log("wrote", f));
