// 발표 v16: 원고 v5만을 근거로 만든 심사 발표 자료. 실행: node gen/deck/deck_v16.js (05_논문작성에서)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const ASP = JSON.parse(fs.readFileSync("발표/v16/aspect.json", "utf8"));
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "김승민";
pres.title = "석사학위논문 심사 발표";
const F = "Malgun Gothic";
const C = { navy: "1D3461", blue: "2F62B0", light: "DDE6F1", panel: "F1F2F4", green: "2E7D4F", greenL: "EAF5E1", red: "C0392B", gray: "6B7280", line: "C9CED6", text: "222222" };
const NAV = ["배경", "질문·설계", "RQ1", "RQ2", "RQ3", "결론"];
const TOTAL_MAIN = 22;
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
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.45 + i * 0.75, y: 0.36, w: 0.7, h: 0.34, rectRadius: 0.08, fill: { color: on ? C.navy : "F3F4F6" }, line: { color: on ? C.navy : "E5E7EB", width: 0.5 } });
    s.addText(t, { x: 8.45 + i * 0.75, y: 0.36, w: 0.7, h: 0.34, fontFace: F, fontSize: 9.5, bold: on, color: on ? "FFFFFF" : "9CA3AF", align: "center", valign: "middle", margin: 0, isTextBox: true });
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

// 쪽 번호(부록 연결용)
const P = { B1: 23, B2: 24, B3: 25, B4: 26, B5: 27, B6: 28 };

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
  const items = [["01", "연구 배경", "TSFM 예측구간의 위험 관리 활용, 선행연구 대비 새로운 점", "3~4쪽"],
    ["02", "연구 질문과 실험 설계", "연구 질문과 가설, 실험 전체 구성, 합성 데이터, 평가와 판정", "5~8쪽"],
    ["03", "RQ1  실제값이 80% 들어가는가", "특성이 없는 합성 데이터, 실제 주식, RW와 비교한 분포 정확도", "9~11쪽"],
    ["04", "RQ2  오차를 키우는 요인", "특성의 강도, 꼬리가 반대 방향인 이유, 특성 사이 비교, 오차를 만든 요인", "12~15쪽"],
    ["05", "RQ3  보정의 효과", "적응형 콘포멀 예측, 보정 후 캘리브레이션 오차, 보정 후 구간 폭", "16~18쪽"],
    ["06", "결론", "연구 질문별 답, 기여와 실무적 의미, 한계와 향후 연구", "19~21쪽"]];
  items.forEach(([no, t, d, p], i) => { const y = 1.25 + i * 0.9;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y, w: 0.7, h: 0.7, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(no, { x: 0.8, y, w: 0.7, h: 0.7, fontFace: F, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addShape(pres.shapes.RECTANGLE, { x: 1.6, y, w: 10.9, h: 0.7, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, fontSize: 16, color: C.navy, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.gray } }], { x: 1.8, y, w: 9.2, h: 0.7, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    s.addText(p, { x: 11.0, y, w: 1.35, h: 0.7, fontFace: F, fontSize: 12, color: C.gray, align: "right", valign: "middle", margin: 0, isTextBox: true }); });
  foot(s, 2, "1장 1.4 논문 구성"); }
// 3 위험 관리 활용
{ const s = S(); head(s, 3, "TSFM 예측구간의 위험 관리 활용", "TSFM이 낸 80% 예측구간의 하한은 VaR 10%로 쓰이므로, 실제값이 구간에 80% 들어가는지가 중요하다", "배경");
  chips(s, [["과거 종가", "21일 또는 252일"], ["TSFM", "다시 학습하지 않고 예측"], ["분위수 9개", "다음 날 로그수익률의\n0.1~0.9 분위수"], ["80% 예측구간", "0.1 분위수 ~ 0.9 분위수"], ["VaR 10%", "구간의 하한"]], 0.45, 1.8, 12.43, 0.95, 0.35, i => (i === 4 ? "FDECEC" : null));
  s.addText("하루 로그수익률이 정규분포(평균 0, 표준편차 σ)를 따를 때. σ = 2.11%(10종목 로그수익률 표준편차의 중간값), 1억 원 기준", { x: 0.45, y: 2.95, w: 12.4, h: 0.32, fontFace: F, fontSize: 11.5, color: C.gray, margin: 0, isTextBox: true });
  table(s, [["80% 예측구간 (하한 = VaR 10%)", "실제값이 들어간 비율", "캘리브레이션 오차", "VaR보다 낮은 날"],
    ["① 적정  ±1.28σ (±270만 원)", "80%", "0", "10%"],
    ["② 절반 폭  ±0.64σ (±135만 원)", "48%", "−32%p", "26%  → 위험을 작게 봄"],
    ["③ 2배 폭  ±2.56σ (±540만 원)", "99%", "+19%p", "0.5%  → 위험을 크게 봄"]], { x: 0.45, y: 3.35, w: 7.4, colW: [2.75, 1.45, 1.4, 1.8], fontSize: 11.5, boldFirst: true });
  fit(s, "발표/v16/figs/s03_구간예시.png", 8.05, 3.3, 4.85, 1.55);
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 5.65, w: 12.43, h: 1.1, fill: { color: C.greenL }, line: { color: C.greenL } });
  s.addText([{ text: "캘리브레이션 오차 = 실제값이 80% 예측구간에 들어간 비율 − 80%", options: { bold: true, color: C.green, breakLine: true } },
    { text: "음수이면 구간이 위험을 작게 본 것이고, 양수이면 크게 본 것이다. 본 연구는 크기가 2%p 이내이면 허용 범위 안으로 보았다.", options: { color: C.text } }],
    { x: 0.65, y: 5.65, w: 12.0, h: 1.1, fontFace: F, fontSize: 13, valign: "middle", margin: 0, isTextBox: true });
  foot(s, 3, "1장 1.1, 2장 2.2~2.4, 그림 2-1  (예시 수치는 정규분포로 계산)"); }
// 4 새로운 점
{ const s = S(); head(s, 4, "선행연구 대비 새로운 점", "기존 연구가 다루지 않은 사전학습 TSFM의 금융 예측구간을 캘리브레이션 오차로 평가하고, 요인을 나누고, 재학습 없이 보정한다", "배경");
  table(s, [["연구 갈래", "기존 연구가 다룬 것", "다루지 않은 것", "본 연구 (Novelty)"],
    ["금융 TSFM 평가\nRahimikia 외(2025), Noguer i Alonso와 Franklin(2026)", "금융 수익률의 점 예측 정확도", "예측구간의 캘리브레이션", "N1  금융 수익률에서 TSFM 예측구간의 캘리브레이션 오차 평가"],
    ["합성 데이터 진단\nFinStressTS(Sun 외, 2026)", "금융 특성을 조절한 합성 데이터로, 처음부터 학습한 모델 진단", "사전학습 TSFM의 예측구간", "N2  실제 종목에서 측정한 강도로 만든 합성 데이터로 오차의 요인 진단"],
    ["콘포멀 보정\nCQR(Romano 외, 2019), 적응형 콘포멀 예측(Gibbs와 Candès, 2021)", "모델과 관계없이 구간을 목표 비율에 맞추는 방법", "금융 TSFM 예측구간에 적용하고 비용을 측정", "N3  재학습 없는 보정의 효과와 구간 폭 비용 측정"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [3.4, 3.0, 2.6, 3.43], fontSize: 12.5, boldFirst: true, rowH: [0.45, 1.15, 1.15, 1.15] });
  s.addText("N1~N3에서 각각 RQ1, RQ2, RQ3이 나온다 → 다음 쪽", { x: 0.45, y: 6.4, w: 12.4, h: 0.4, fontFace: F, fontSize: 13, color: C.blue, bold: true, margin: 0, isTextBox: true });
  foot(s, 4, "1장 1.1, 표 1-1"); }
// 5 연구 질문과 가설
{ const s = S(); head(s, 5, "연구 질문과 가설", "세 질문을 세우고, 질문마다 실험 전에 가설을 정하였다", "질문·설계");
  table(s, [["연구 질문", "가설", "데이터", "이어지는 기여"],
    ["RQ1 ← N1\n80% 예측구간에 실제값이 80% 확률로 들어가는가?", "H1  실제 주식에서 TSFM의 분포 정확도는 RW보다 높다", "합성 L1, 실제 10종목", "기여 1  쓰기 전에 확인해야 한다는 근거"],
    ["RQ2 ← N2\n캘리브레이션 오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "H2-1~H2-4  군집, 꼬리, 전환 빈도, 전환 크기가 강할수록 80% 예측구간에 실제값이 덜 들어간다\nH2-5  금융 특성마다 캘리브레이션 오차는 다르다", "합성 17개 시나리오, 실제 10종목", "기여 2  먼저 볼 곳은 모델과 입력 설정"],
    ["RQ3 ← N3\n보정을 하면 캘리브레이션 오차가 줄어드는가, 구간 폭은 좁아지는가?", "H3  적응형 콘포멀 예측으로 보정하면 캘리브레이션 오차가 0에 수렴한다", "두 데이터 모두", "기여 3  재학습 없이 고치는 방법과 비용"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [3.6, 4.6, 1.9, 2.33], fontSize: 12.5, rowH: [0.45, 1.05, 1.45, 1.05] });
  s.addText("H2는 금융 특성이 예측을 어렵게 한다는 선행연구(Sun 외, 2026)에 따라 세웠다. RW: 주가가 랜덤워크를 따른다고 보고, 입력 기간 로그수익률의 평균과 표준편차로 만든 정규분포", { x: 0.45, y: 6.2, w: 12.4, h: 0.6, fontFace: F, fontSize: 11.5, color: C.gray, margin: 0, isTextBox: true });
  foot(s, 5, "1장 1.2, 3장 3.1, 표 3-1, 7장 7.3"); }
// 6 실험 전체 구성
{ const s = S(); head(s, 6, "실험 전체 구성", "합성 데이터와 실제 주식에 같은 절차로 예측, 평가, 보정, 보정 후 평가를 하였다", "질문·설계");
  fit(s, "figs/v5/fig3_1_실험흐름.png", 0.45, 1.8, 7.6, 5.05);
  box(s, 8.35, 1.8, 4.53, 5.05, "실험 설정", [["실험 조건 19개", "TSFM 4종(Chronos-T5, Chronos-2, TimesFM, Moirai) × 입력 4조건(21일·252일 × 로그수익률·가격) + RW 21일·252일 + GARCH-t 252일"],
    ["평가 단위", "80거래일 = 초기화 기간 20일 + 평가 기간 60일"], ["합성 데이터", "17개 시나리오 × 시계열 100개, 시나리오와 조건마다 6,000일 평가"], ["실제 주식", "미국 5종목, 한국 5종목, 2017~2026년, 평가일 17,700일"],
    ["지표", "캘리브레이션 오차(주지표), 분위수 손실, 구간 폭"]]);
  foot(s, 6, "3장 3.2~3.4, 3.6, 그림 3-1, 표 3-2, 표 3-3", [["B3 실험 설정과 데이터", P.B3]]); }
// 7 합성 데이터
{ const s = S(); head(s, 7, "합성 데이터 설계", "실제 10종목에서 측정한 강도로, 같은 난수에 금융 특성을 하나씩 넣어 17개 시나리오를 만들었다", "질문·설계");
  const steps = [["① 실제 10종목에서 강도 측정", "군집 α+β와 꼬리 자유도는 GARCH-t로, 전환 빈도와 크기는 마르코프 전환 모형으로"],
    ["② 강도 단계 정하기", "L1 특성 없음, L3 가장 약한 종목, L4 중간 종목, L5 가장 강한 종목, L2는 L1과 L3의 중간 (전환 빈도 L5는 두 배)"],
    ["③ 특성을 하나씩 넣어 생성", "L1 + 4개 특성 × L2~L5 = 17개 시나리오. 평균 0, 표준편차 2.11%로 같게, 같은 번호의 시계열은 같은 난수"],
    ["④ 평가 절차 확인", "데이터를 만든 분포를 아는 오라클 모형의 캘리브레이션 오차 −0.7~+0.2%p"]];
  steps.forEach(([t, d], i) => { const y = 1.8 + i * 1.27;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.45, y, w: 6.6, h: 1.1, rectRadius: 0.08, fill: { color: i === 3 ? C.greenL : "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 13.5, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.text } }], { x: 0.6, y, w: 6.3, h: 1.1, fontFace: F, valign: "middle", margin: 0, isTextBox: true });
    if (i < 3) s.addShape(pres.shapes.DOWN_ARROW, { x: 3.6, y: y + 1.1, w: 0.3, h: 0.17, fill: { color: C.blue }, line: { color: C.blue } }); });
  fit(s, "figs/v5/fig3_4_합성특성.png", 7.25, 1.75, 5.63, 5.15);
  foot(s, 7, "3장 3.3, 4장 4.1, 그림 3-4", [["B1 합성 데이터 구현", P.B1]]); }
// 8 평가와 판정
{ const s = S(); head(s, 8, "평가와 판정", "주지표는 캘리브레이션 오차이고, 허용 범위 2%p를 넘는 차이만 의미 있는 차이로 판정하였다", "질문·설계");
  table(s, [["가설", "비교하는 것", "검정"],
    ["H1", "실제 주식에서 같은 날, 같은 종목의 TSFM과 RW의 분위수 손실", "달력 월별 평균 차이의 t검정"],
    ["H2-1~H2-4", "같은 번호의 시계열에서 L1과 L5의 캘리브레이션 오차", "Wilcoxon 부호순위 검정"],
    ["H2-5", "같은 번호의 시계열에서 네 특성의 캘리브레이션 오차(L4와 L5의 평균)", "Friedman 검정"],
    ["H3", "보정 후 캘리브레이션 오차", "동등성 검정: 90% 신뢰구간(부트스트랩)이 허용 범위 안인지"]],
    { x: 0.45, y: 1.85, w: 7.9, colW: [1.35, 3.95, 2.6], fontSize: 12, boldFirst: true });
  s.addText("16개 실험 조건에서 반복하는 검정은 Holm 방법으로 p값을 보정", { x: 0.45, y: 5.55, w: 7.9, h: 0.35, fontFace: F, fontSize: 11.5, color: C.gray, margin: 0, isTextBox: true });
  box(s, 8.6, 1.85, 4.28, 4.95, "허용 범위 2%p", [["정한 방법", "실무에서 의미가 있다고 볼 가장 작은 차이로, 실험 전에 정함(Lakens, 2017)"], ["뜻", "벗어나는 날의 비율이 목표 20%에서 18~22%로 달라지는 크기"], ["표준오차와 비교", "6,000일 평가의 표준오차 약 0.5%p의 네 배 가까이"], ["판정", "가설 방향으로 유의 + 2%p 초과 → 지지, 유의하나 2%p 안 → 유의하나 작음, 반대로 유의 → 반대 방향"]]);
  foot(s, 8, "3장 3.6, 표 3-4, 2장 2.6", [["B2 허용 범위의 근거", P.B2]]); }
// 9 RQ1 L1
{ const s = S(); head(s, 9, "특성이 없는 합성 데이터의 오차", "금융 특성이 없는 L1에서도 TSFM 16개 실험 조건 가운데 8개가 허용 범위를 벗어났다", "RQ1");
  fit(s, "figs/v5/fig4_1_L1오차.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "읽는 법과 숫자", [["점", "L1의 오차, 막대는 17개 시나리오의 범위, 초록 띠는 허용 범위"], ["오라클 모형", "−0.7~+0.2%p → 평가 절차에는 문제가 없음"], ["L1 범위", "Chronos-T5 가격 21일 −4.7%p ~ TimesFM 가격 252일 +7.6%p"], ["입력에 따라", "21일 입력은 Chronos-2를 빼면 −4.7~−2.5%p. Chronos-2는 네 조건 모두 허용 범위 안"]],
    "특성이 없는데도 오차가 나므로, 오차는 모델이 낸 예측 분포에서 생겼다");
  foot(s, 9, "4장 4.1, 그림 4-1"); }
// 10 RQ1 실제
{ const s = S(); head(s, 10, "실제 주식의 오차", "실제 10종목에서도 TSFM 16개 실험 조건 가운데 8개가 허용 범위를 벗어났다", "RQ1");
  fit(s, "figs/v5/fig4_2_실제오차.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "읽는 법과 숫자", [["점", "검은 점 10종목 전체, 파란 삼각형 미국 5종목, 빨간 역삼각형 한국 5종목"], ["범위", "Chronos-T5 가격 252일 −3.8%p ~ TimesFM 가격 252일 +7.7%p"], ["L1과 같은 모습", "Chronos-2는 네 조건 모두 허용 범위 안, TimesFM 가격 252일은 실제값이 지나치게 많이 들어감"]],
    "실제 주식에서도 실험 조건의 절반이 허용 범위를 벗어났다");
  foot(s, 10, "4장 4.2, 그림 4-2", [["B5 사전학습 데이터", P.B5]]); }
// 11 RQ1 H1
{ const s = S(); head(s, 11, "RW와 비교한 분포 정확도 (H1)", "16개 조건 가운데 12개에서 RW의 분위수 손실이 더 작아, H1은 지지되지 않았다", "RQ1");
  fit(s, "발표/v16/figs/s11_RW대비.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "숫자", [["12개", "RW가 유의하게 나음(손실이 0.8~9.8% 큼). 21일 입력과 가격 입력"], ["3개", "차이 없음(수익률 252일)"], ["1개", "Chronos-2 수익률 252일 +0.9%. 유의하나 허용 범위(2%)보다 작음"], ["RW", "입력 기간 로그수익률의 평균과 표준편차만으로 만든 가장 단순한 분포"]],
    "H1 지지되지 않음. TSFM은 252일을 로그수익률로 넣었을 때만 RW 수준");
  foot(s, 11, "4장 4.3, 표 4-1", [["B6 분위수 손실", P.B6]]); }
// 12 RQ2 H2-1~4
{ const s = S(); head(s, 12, "특성의 강도와 오차 (H2-1~H2-4)", "특성을 가장 강하게 넣어도 가설처럼 실제값이 구간에 덜 들어가지는 않았다", "RQ2");
  fit(s, "발표/v16/figs/s12_특성강도.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "가설별 판정 (TSFM 16개 조건)", [["H2-1 군집", "두 조건만 지지(Chronos-2 가격 252일 −2.5%p, Moirai 가격 21일 −2.0%p)"], ["H2-2 꼬리", "11개 조건에서 반대 방향(실제값이 더 들어감)"], ["H2-3 전환 빈도", "7개 조건에서 반대 방향(모두 2%p 미만)"], ["H2-4 전환 크기", "유의한 변화 없음"]],
    "특성이 강해져도 실제값이 덜 들어가지 않았다");
  foot(s, 12, "5장 5.1, 표 5-1"); }
// 13 꼬리
{ const s = S(); head(s, 13, "꼬리가 반대 방향인 이유", "표준편차가 같으면 꼬리가 두꺼운 분포는 가운데에 값이 더 많아, 80% 예측구간에 실제값이 더 들어간다", "RQ2");
  fit(s, "발표/v16/figs/s13_꼬리.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "근거", [["이론", "표준편차를 정확히 알고 정규분포로 80% 구간을 만들어도, 데이터가 꼬리 L5의 t분포이면 실제값이 +6.6%p 더 들어감"], ["RW 252일", "정규분포로 구간을 만드는 RW의 변화 +6.8%p로 이론과 거의 같음"], ["TSFM", "+0.2~+3.2%p로 그보다 작음"], ["국면 전환", "두 국면이 섞이면 꼬리가 두꺼운 분포가 되어 같은 방향(RW 252일 +5.5~+7.0%p)"]]);
  foot(s, 13, "5장 5.1, 2장 2.1.2"); }
// 14 H2-5
{ const s = S(); head(s, 14, "특성 사이의 비교 (H2-5)", "16개 조건 가운데 10개에서 특성마다 오차가 달랐고, 10개 모두 군집이 실제값을 가장 덜 담았다", "RQ2");
  fit(s, "발표/v16/figs/s14_특성비교.png", 0.45, 1.8, 7.7, 5.05);
  box(s, 8.4, 1.8, 4.48, 5.05, "숫자", [["판정", "지지 10개, 유의하나 작음 2개, 지지되지 않음 4개 → H2-5 지지"], ["차이가 생긴 이유", "군집은 실제값이 덜 들어가게 하고, 꼬리와 국면 전환은 더 들어가게 하거나 거의 바꾸지 않음"], ["예", "Chronos-2 가격 252일: 군집 −2.5%p, 꼬리 +2.9%p, 전환 빈도 +0.4%p, 전환 크기 −0.3%p"]]);
  foot(s, 14, "5장 5.2, 표 5-3"); }
// 15 요인
{ const s = S(); head(s, 15, "오차를 만든 요인", "실제 주식의 오차는 L1과 평균 1.1%p 차이였고, 오차 변동의 90% 이상을 실험 조건이 설명하였다", "RQ2");
  fit(s, "figs/v5/fig5_1_L1과_실제.png", 0.45, 1.8, 4.6, 4.1);
  fit(s, "figs/v5/fig5_2_ANOVA.png", 5.25, 2.0, 7.63, 3.0);
  s.addText([{ text: "왼쪽", options: { bold: true } }, { text: "  19개 조건에서 L1과 실제의 차이 평균 1.1%p, 상관계수 0.90(TimesFM 가격 252일 제외 0.79)", options: { breakLine: true } },
    { text: "오른쪽", options: { bold: true } }, { text: "  실험 조건이 설명하는 비율: 합성 90.0%, 실제 91.8%. TimesFM 가격 252일을 빼도 합성 76.3%, 실제 83.4%" }],
    { x: 5.35, y: 5.05, w: 7.5, h: 0.85, fontFace: F, fontSize: 11.5, color: C.text, margin: 0, valign: "top", isTextBox: true });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 6.05, w: 12.43, h: 0.75, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("RQ2의 답: 캘리브레이션 오차에 가장 큰 영향을 준 요인은 금융 특성보다 모델의 종류와 입력 설정이었다", { x: 0.65, y: 6.05, w: 12.0, h: 0.75, fontFace: F, fontSize: 14, bold: true, color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
  foot(s, 15, "5장 5.3~5.5, 그림 5-1, 그림 5-2"); }
// 16 적응형 콘포멀 예측
{ const s = S(); head(s, 16, "적응형 콘포멀 예측", "모델은 그대로 두고, 실제값이 구간을 벗어났는지에 따라 날마다 구간을 넓히거나 좁힌다", "RQ3");
  chips(s, [["TSFM의 80% 예측구간", "하한 q_lo, 상한 q_hi\n(모델은 다시 학습하지 않음)"], ["① 벗어난 정도 기록", "가까운 경계에서 떨어진 거리를\n그날 구간 폭에 대한 비율로\n(안이면 음수, 밖이면 양수)"], ["② 양 끝 조정", "지난 점수들의 한 분위수만큼\n하한을 내리고 상한을 올림\n(음수이면 좁아짐)"], ["③ 분위수 수준 갱신", "벗어난 날: 다음 날 더 넓게\n들어간 날: 조금 좁게\n(고치는 속도 γ = 0.05)"]], 0.45, 1.95, 12.43, 1.75, 0.4, i => (i === 0 ? C.panel : null));
  s.addShape(pres.shapes.LINE, { x: 11.0, y: 3.85, w: 0, h: 0.35, line: { color: C.blue, width: 1.5 } });
  s.addShape(pres.shapes.LINE, { x: 4.3, y: 4.2, w: 6.7, h: 0, line: { color: C.blue, width: 1.5 } });
  s.addShape(pres.shapes.LINE, { x: 4.3, y: 3.85, w: 0, h: 0.35, line: { color: C.blue, width: 1.5, beginArrowType: "triangle" } });
  s.addText("다음 날 반복", { x: 6.6, y: 4.25, w: 2.2, h: 0.35, fontFace: F, fontSize: 11.5, color: C.blue, align: "center", margin: 0, isTextBox: true });
  box(s, 0.45, 4.85, 12.43, 1.95, "정리", [["목표", "길게 보았을 때 구간을 벗어나는 날의 비율을 20%로. 분포가 바뀌는 시계열에서도 맞추도록 설계됨(Gibbs와 Candès, 2021)"], ["초기화 기간", "평가 단위의 처음 20일은 점수만 모으고 평가하지 않음"], ["한계", "긴 기간의 평균에 대한 것이며, 벗어나는 날이 특정 시기에 몰리는 것까지 막지는 않음"]]);
  foot(s, 16, "2장 2.5, 3장 3.5"); }
// 17 H3
{ const s = S(); head(s, 17, "보정 후 캘리브레이션 오차 (H3)", "합성 데이터 340개 경우와 실제 주식 19개 조건 모두 허용 범위 안으로 들어와 H3이 지지되었다", "RQ3");
  fit(s, "figs/v5/fig6_1_보정전후_오차.png", 0.45, 1.8, 7.9, 5.05);
  box(s, 8.6, 1.8, 4.28, 5.05, "숫자", [["340개 경우", "19개 실험 조건과 오라클 모형 × 17개 시나리오"], ["보정 후 오차", "합성 −0.2~+0.7%p, 실제 −0.1~+0.3%p"], ["방향과 관계없이", "덜 들어가던 조건은 넓히고, 지나치게 많이 들어가던 TimesFM 가격 252일은 좁힘"]],
    "H3 지지: 보정하면 캘리브레이션 오차가 허용 범위 안으로 들어왔다");
  foot(s, 17, "6장 6.1, 그림 6-1"); }
// 18 구간 폭
{ const s = S(); head(s, 18, "보정 후 구간 폭", "구간은 대체로 넓어졌고, 오라클 모형 구간의 1.05~1.48배였다", "RQ3");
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
  foot(s, 18, "6장 6.2, 표 6-1"); }
// 19 답
{ const s = S(); head(s, 19, "연구 질문별 답", "세 질문의 답과 가설 판정", "결론");
  table(s, [["연구 질문", "답", "가설 판정과 근거"],
    ["RQ1  80% 예측구간에 실제값이 80% 확률로 들어가는가?", "들어가지 않는 경우가 많았다", "L1과 실제 모두 TSFM 16개 조건 중 8개가 허용 범위 밖\nH1 지지되지 않음: 12개 조건에서 RW가 나음"],
    ["RQ2  오차를 키우는 요인은 금융 특성인가, 모델의 종류나 입력 설정인가?", "모델의 종류와 입력 설정", "H2-1 두 조건만 지지, H2-2·H2-3 반대 방향, H2-4 지지되지 않음, H2-5 지지(10개)\n오차 변동의 90% 이상을 실험 조건이 설명"],
    ["RQ3  보정하면 오차가 줄어드는가, 구간 폭은 좁아지는가?", "오차는 허용 범위 안으로 줄었고, 폭은 대체로 넓어졌다", "H3 지지: 합성 340개 경우, 실제 19개 조건 모두\n폭은 오라클 모형 구간의 1.05~1.48배"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [4.0, 2.9, 5.53], fontSize: 13, rowH: [0.45, 1.35, 1.5, 1.35] });
  foot(s, 19, "7장 7.1, 표 7-1"); }
// 20 기여
{ const s = S(); head(s, 20, "연구 기여와 실무적 의미", "TSFM의 예측구간은 보정을 함께 쓰고, RW 같은 단순한 기준 모형과 비교해 확인한 뒤 써야 한다", "결론");
  [["기여 1", "금융 수익률에 대한 TSFM의 예측구간을 캘리브레이션 오차로 평가", "실험 조건의 50%가 허용 범위를 벗어남 → 쓰기 전에 확인해야 한다는 근거"],
   ["기여 2", "금융 특성을 하나씩 넣은 합성 데이터로 오차의 요인을 나눔", "오차의 변동은 대부분 모델과 입력 설정에서 옴 → 먼저 볼 곳은 모델과 입력 설정"],
   ["기여 3", "제로샷 예측에 적응형 콘포멀 예측을 적용하고, 늘어난 폭을 오라클 모형 구간과 비교", "모든 경우 허용 범위 안, 폭은 1.05~1.48배 → 재학습 없이 고치는 방법과 그 비용"]].forEach(([t, a, b], i) => {
    const x = 0.45 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 2.75, fill: { color: "FFFFFF" }, line: { color: C.blue, width: 1.25 } });
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 0.45, fill: { color: C.navy }, line: { color: C.navy } });
    s.addText(t, { x, y: 1.85, w: 4.03, h: 0.45, fontFace: F, fontSize: 14, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: a, options: { bold: true, color: C.navy, breakLine: true, paraSpaceAfter: 8 } }, { text: b, options: { color: C.text } }], { x: x + 0.15, y: 2.4, w: 3.73, h: 2.1, fontFace: F, fontSize: 12.5, valign: "top", margin: 0, isTextBox: true }); });
  box(s, 0.45, 4.8, 12.43, 2.0, "실무적 의미", [["함께 쓸 것", "보정을 함께 적용하고, RW 같은 단순한 기준 모형과 비교해 확인한 뒤 쓴다(보정 후에도 분포 정확도는 RW보다 높지 않음)"], ["VaR", "80% 예측구간의 하한을 VaR 10%로 쓰면, 10종목 중 8종목 이상에서 Kupiec 검정을 통과한 조건이 보정 전 8개 → 보정 후 14개"], ["앞으로의 TSFM", "적응형 콘포멀 예측은 모델을 바꾸지 않으므로 새 TSFM에도 같은 방식으로 적용할 수 있다"]]);
  foot(s, 20, "7장 7.3", [["B4 VaR와 Kupiec 검정", P.B4]]); }
// 21 한계
{ const s = S(); head(s, 21, "한계와 향후 연구", "결론은 80% 예측구간, 다음 날 예측, 대형주 10종목, 종가 입력에 한정된다", "결론");
  [["① 구간 수준", "80% 예측구간만 평가(네 TSFM이 공통으로 내는 가장 넓은 구간). 꼬리의 영향은 분포 모양에서 온 것이라 95%, 99% 구간에서는 방향이 다를 수 있음", "극단 분위수를 내는 모델로 95%, 99% 구간에서 확인"],
   ["② 데이터와 입력", "입력은 종가 하나. 2017년 기준 미국과 한국 대형주 10종목, 다음 날 예측만", "거래량 등 외부 변수, 다른 자산과 시장, 여러 날 뒤의 예측"],
   ["③ 실험 설계", "금융 특성을 하나씩만 넣어 상호작용은 확인하지 못함. 평가 단위와 초기화 기간의 길이는 고정", "특성을 섞은 시나리오, 기간을 바꾸어 보정이 안정되는 기간 확인"]].forEach(([t, a, b], i) => {
    const x = 0.45 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.85, w: 4.03, h: 4.2, fill: { color: C.panel }, line: { color: C.panel } });
    s.addText([{ text: t, options: { bold: true, color: C.navy, fontSize: 15, breakLine: true, paraSpaceAfter: 10 } }, { text: "한계", options: { bold: true, color: C.red, breakLine: true } }, { text: a, options: { breakLine: true, paraSpaceAfter: 12 } }, { text: "향후 연구", options: { bold: true, color: C.green, breakLine: true } }, { text: b }],
      { x: x + 0.2, y: 2.0, w: 3.63, h: 4.7, fontFace: F, fontSize: 13.5, color: C.text, valign: "top", margin: 0, isTextBox: true }); });
  foot(s, 21, "7장 7.4, 7.5"); }
// 22 질의응답
{ const s = S(); s.background = { color: "FFFFFF" };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.28, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("감사합니다\n질의응답", { x: 1.0, y: 1.9, w: 8, h: 1.8, fontFace: F, fontSize: 36, bold: true, color: C.navy, margin: 0, isTextBox: true });
  const ap = [["B1", "합성 데이터 구현"], ["B2", "허용 범위 2%p의 근거"], ["B3", "실험 설정과 실제 주식 데이터"], ["B4", "VaR와 Kupiec 검정"], ["B5", "사전학습 데이터의 금융 비중"], ["B6", "분위수 손실"]];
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
    ["군집", { text: eq("r_t = σ_t z_t,   σ^2_t = ω + α r^2_{t−1} + β σ^2_{t−1}") }, "α+β만 단계별로 바꾸고 α : β = 1 : 9로 고정(10종목 α 비중 4~13% 안). ω는 장기 표준편차가 2.11%가 되도록"],
    ["꼬리", { text: eq("z_t = √((ν − 2)/ν) · T_t,   T_t ~ t_ν") }, "분산을 맞춘 t분포. 꼬리만 보기 위해 GARCH 없이 일별 표준편차를 고정"],
    ["국면 전환", { text: eq("r_t | S_t = s ~ N(μ_s, σ^2_s),   P(S_t = j | S_{t−1} = i) = p_{ij}") }, "두 국면의 평균은 0. 국면을 바꿀 확률은 평균 지속 기간의 역수, 전환 크기는 두 국면의 표준편차 비"]],
    { x: 0.45, y: 1.85, w: 12.43, colW: [1.5, 4.9, 6.03], fontSize: 12.5, boldFirst: true, rowH: [0.45, 1.05, 0.9, 1.05] });
  box(s, 0.45, 5.4, 12.43, 1.4, "같은 난수", [[null, "시계열마다 정규난수를 한 번 뽑아 저장하고, 모든 시나리오가 그 난수에 특성 규칙만 씌운다. 그래서 L1과 L5의 차이는 특성 설정의 차이만 반영한다(라이브러리의 시뮬레이션 함수는 난수를 안에서 새로 뽑아 이 구조를 지키기 어려움)."]]);
}, "2장 2.1.2 식 2.2~2.4, 3장 3.3");
app("B2", "허용 범위 2%p의 근거", "2%p는 실무에서 의미가 있다고 볼 가장 작은 차이로 실험 전에 정하였다", 8, s => {
  box(s, 0.45, 1.85, 12.43, 3.6, "근거", [["원칙", "평가일이 많으면 실무상 의미 없는 작은 차이도 통계적으로 유의하게 나오므로, 의미 있는 가장 작은 차이를 미리 정한다(Lakens, 2017)"], ["뜻", "80% 예측구간에서 2%p는 구간을 벗어나는 날의 비율이 목표 20%에서 18~22%로 달라지는 크기"], ["표준오차", "합성 데이터는 시나리오와 조건마다 6,000일을 평가하므로 캘리브레이션 오차의 표준오차가 약 0.5%p. 2%p는 그 네 배 가까이 → 캘리브레이션이 맞는 모델이 우연히 벗어날 가능성은 매우 작음"], ["분위수 손실", "RW 대비 2%를 허용 범위로 함"]], null, 15);
}, "3장 3.6");
app("B3", "실험 설정과 실제 주식 데이터", "모든 실험 조건은 같은 예측 대상, 같은 평가 단위로 평가하였다", 6, s => {
  table(s, [["항목", "설정"], ["예측 대상", "다음 날 로그수익률의 분포"], ["입력", "일별 종가(합성 데이터는 로그수익률을 누적한 가격)"], ["입력 길이", "21거래일, 252거래일"], ["입력 형태", "로그수익률, 가격"], ["출력", "0.1~0.9 분위수 9개"], ["예측구간", "0.1 분위수 ~ 0.9 분위수(80%)"], ["평가 단위", "80거래일 = 초기화 기간 20일 + 평가 기간 60일"]],
    { x: 0.45, y: 1.85, w: 6.0, colW: [1.6, 4.4], fontSize: 12, boldFirst: true });
  table(s, [["항목", "내용"], ["미국 5종목", "AAPL, AMZN, GOOG, JPM, META"], ["한국 5종목", "삼성전자, SK하이닉스, 현대차, 한국전력, 현대모비스"], ["자료 기간", "2015년 1월 2일 ~ 2026년 9월 22일(일별 종가)"], ["평가 대상 기간", "2017년 1월 2일 ~ 2026년 9월 22일"], ["평가 단위", "10종목 합계 295개(평가일 17,700일)"]],
    { x: 6.75, y: 1.85, w: 6.13, colW: [1.7, 4.43], fontSize: 12, boldFirst: true });
}, "3장 표 3-2, 표 3-3");
app("B4", "VaR와 Kupiec 검정", "80% 예측구간의 하한을 VaR 10%로 쓰면, Kupiec 검정을 통과한 조건이 보정 전 8개에서 보정 후 14개로 늘었다", 20, s => {
  box(s, 0.45, 1.85, 12.43, 3.6, "방법과 결과", [["VaR 10%", "다음 날 로그수익률이 그 값보다 낮을 확률이 10%인 값 = 80% 예측구간의 하한"], ["Kupiec 검정", "VaR가 맞다면 VaR보다 낮은 날의 수가 확률 10%의 이항분포를 따른다는 점을 이용해, 관측한 비율이 10%에서 우연으로 보기 어려울 만큼 벗어났는지 본다"], ["분석", "실제 주식에서 종목마다 Kupiec 검정(유의수준 5%)을 하고, 10종목 가운데 8종목 이상에서 통과한 실험 조건의 수를 보정 전후로 비교(보조 분석)"], ["결과", "19개 실험 조건 가운데 보정 전 8개 → 보정 후 14개"]], null, 15);
}, "2장 2.4, 3장 3.6, 7장 7.3");
app("B5", "사전학습 데이터의 금융 비중", "네 TSFM의 사전학습 데이터에서 금융 데이터의 비중은 매우 작다", 10, s => {
  box(s, 0.45, 1.85, 12.43, 2.4, "근거", [["사전학습 데이터", "여러 분야의 공개 시계열과 합성 데이터"], ["예", "Moirai 계열이 쓰는 LOTSA 데이터에서 경제와 금융 분야는 관측치의 약 0.1%이고, 개별 주식의 주가는 없다(Woo 외, 2024)"], ["사용 방식", "본 연구는 네 모델을 fine-tuning하지 않고 제로샷 예측으로 썼다"]], null, 15);
}, "2장 2.2");
app("B6", "분위수 손실", "분위수 손실은 예측 분포 전체의 정확도를 나타내며, 80% 예측구간이 맞는지는 따로 알려 주지 않는다", 11, s => {
  box(s, 0.45, 1.85, 12.43, 3.6, "정의와 쓰임", [["식", "Lτ(y, q) = τ(y − q) (y ≥ q일 때),  (1 − τ)(q − y) (y < q일 때). τ 분위수 예측 q, 실제값 y"], ["뜻", "0.1 분위수라면 실제값이 예측보다 높게 나오면 거리에 0.1을, 낮게 나오면 0.9를 곱한다. 예측한 분위수가 실제 분포의 분위수와 같을 때 기댓값이 가장 작다"], ["본 연구", "0.1~0.9 분위수 9개의 평균. RW 대비 개선율 = 1 − TSFM의 손실 ÷ RW의 손실"], ["주지표가 아닌 이유", "분위수 손실이 작아도 80% 예측구간에 실제값이 80% 들어간다는 보장은 없다. 그래서 캘리브레이션 오차를 주지표로 썼다(Adler 외, 2026 등)"]], null, 15);
}, "2장 2.3.2~2.3.3, 3장 3.6");

pres.writeFile({ fileName: "발표/석사학위논문_심사발표_v16.pptx" }).then(f => console.log("wrote", f));
