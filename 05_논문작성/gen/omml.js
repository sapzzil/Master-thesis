// 원고의 한 줄 수식($$ … $$)을 Word 수식(OMML)으로 바꾼다.
// 지원: X_t, X_{t−1}, X^{2}(아래·위첨자), √(…)(루트), A / B(분수: 괄호 묶음이나 한 덩어리끼리),
//       (…)(크기가 맞춰지는 괄호), f(…)(함수 이름 + 괄호), cases{행 ;; 행}(왼쪽 중괄호 여러 줄)
const { ImportedXmlComponent } = require("docx");

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const isWord = (c) => /[A-Za-z0-9.%Ͱ-Ͽ가-힣]/.test(c);

function parse(s) {
  let i = 0;
  function seq(stop) {
    const out = [];
    while (i < s.length && !(stop && s[i] === stop)) {
      const c = s[i];
      if (s.startsWith("cases{", i) || s.startsWith("rows{", i)) {
        const kind = s.startsWith("rows{", i) ? "rows" : "cases";
        i += kind.length + 1; let d = 1, j = i;
        while (j < s.length && d) { if (s[j] === "{") d++; else if (s[j] === "}") d--; j++; }
        const body = s.slice(i, j - 1); i = j;
        out.push({ t: kind, rows: body.split(";;").map((r) => parse(r.trim())) });
      } else if (c === "√" && s[i + 1] === "(") { i += 2; const k = seq(")"); i++; out.push({ t: "rad", kids: k }); }
      else if (c === "(") { i++; const k = seq(")"); i++; out.push({ t: "grp", kids: k }); }
      else if (c === "_" || c === "^") {
        i++; let arg;
        if (s[i] === "{") { i++; arg = seq("}"); i++; } else { arg = [{ t: "id", v: s[i] }]; i++; }
        const last = out[out.length - 1];
        if (last) last[c === "_" ? "sub" : "sup"] = arg;
      } else if (c === "/") { out.push({ t: "slash" }); i++; }
      else if (c === " ") { let j = i; while (s[j] === " ") j++; out.push({ t: "sp", n: j - i }); i = j; }
      else if (isWord(c)) { let j = i; while (j < s.length && isWord(s[j])) j++; out.push({ t: "id", v: s.slice(i, j) }); i = j; }
      else { out.push({ t: "op", v: c }); i++; }
    }
    return fold(out);
  }
  return seq(null);
}

function fold(nodes) {
  // 함수 이름 바로 뒤의 괄호는 한 덩어리로
  const a = [];
  for (const n of nodes) {
    const p = a[a.length - 1];
    if (n.t === "grp" && p && p.t === "id" && !p.sub && !p.sup) a[a.length - 1] = { t: "fn", name: p, grp: n, sub: n.sub, sup: n.sup };
    else a.push(n);
  }
  // 분수
  for (let k = 0; k < a.length; k++) {
    if (a[k].t !== "slash") continue;
    let p = k - 1; while (p >= 0 && a[p].t === "sp") p--;
    let q = k + 1; while (q < a.length && a[q].t === "sp") q++;
    if (p < 0 || q >= a.length) continue;
    const part = (n) => (n.t === "grp" && !n.sub && !n.sup ? n.kids : [n]);
    a.splice(p, q - p + 1, { t: "frac", num: part(a[p]), den: part(a[q]) });
    k = p;
  }
  return a;
}

function run(text, plain, rpr) {
  // plain: "word"(한글, ln·max·err 같은 두 글자 이상 영문)는 보통 글자(m:nor), true는 곧은 글씨(sty p)
  const sty = plain === "word" ? "<m:rPr><m:nor/></m:rPr>" : plain ? '<m:rPr><m:sty m:val="p"/></m:rPr>' : "";
  return `<m:r>${sty}${rpr}<m:t xml:space="preserve">${esc(text)}</m:t></m:r>`;
}

function emit(nodes, rpr) {
  const ko = (n) => n && n.t === "id" && /[가-힣]/.test(n.v);
  return nodes.map((n, k) => {
    let x;
    // 한 칸 띄어쓰기는 한글 낱말 사이에만 남긴다. 수식은 Word가 연산자 둘레 간격을 스스로 넣는다.
    if (n.t === "sp" && n.n < 2 && !(ko(nodes[k - 1]) && ko(nodes[k + 1]))) return "";
    if (n.t === "id") {
      const plain = /[가-힣]/.test(n.v) || (/^[A-Za-z]{3,}$/.test(n.v) || /^(ln|log|exp)$/.test(n.v)) ? "word" : /^[0-9.%]+$/.test(n.v);
      x = run(n.v, plain, rpr);
    } else if (n.t === "op") x = run(({ "~": "∼", "|": "∣" })[n.v] || n.v, true, rpr);
    else if (n.t === "sp") x = run(n.n >= 2 ? "\u2003\u2003" : " ", n.n >= 2 ? true : "word", rpr);
    else if (n.t === "grp") x = `<m:d><m:e>${emit(n.kids, rpr)}</m:e></m:d>`;
    else if (n.t === "fn") x = emit([n.name], rpr) + `<m:d><m:e>${emit(n.grp.kids, rpr)}</m:e></m:d>`;
    else if (n.t === "rad") x = `<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>${emit(n.kids, rpr)}</m:e></m:rad>`;
    else if (n.t === "frac") x = `<m:f><m:num>${emit(n.num, rpr)}</m:num><m:den>${emit(n.den, rpr)}</m:den></m:f>`;
    else if (n.t === "rows") x = `<m:eqArr>${n.rows.map((r) => `<m:e>${emit(r, rpr)}</m:e>`).join("")}</m:eqArr>`;
    else if (n.t === "cases") x = `<m:d><m:dPr><m:begChr m:val="{"/><m:endChr m:val=""/></m:dPr><m:e><m:eqArr>${n.rows.map((r) => `<m:e>${emit(r, rpr)}</m:e>`).join("")}</m:eqArr></m:e></m:d>`;
    else x = "";
    if (n.sub && n.sup && n.t !== "fn") return `<m:sSubSup><m:e>${x}</m:e><m:sub>${emit(n.sub, rpr)}</m:sub><m:sup>${emit(n.sup, rpr)}</m:sup></m:sSubSup>`;
    if (n.sub) return `<m:sSub><m:e>${x}</m:e><m:sub>${emit(n.sub, rpr)}</m:sub></m:sSub>`;
    if (n.sup) return `<m:sSup><m:e>${x}</m:e><m:sup>${emit(n.sup, rpr)}</m:sup></m:sSup>`;
    return x;
  }).join("");
}

function ommlXml(linear, { font = "Cambria Math", eastAsia = "바탕", size = 22 } = {}) {
  const rpr = `<w:rPr><w:rFonts w:ascii="${font}" w:hAnsi="${font}" w:eastAsia="${eastAsia}" w:cs="${font}"/><w:sz w:val="${size}"/><w:szCs w:val="${size}"/></w:rPr>`;
  return `<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">${emit(parse(linear), rpr)}</m:oMath>`;
}

// 직접 만든 XML 문자열을 docx 구성 요소로 바꾼다. docx의 fromXmlString은 공백만 있는 글자를 지우므로
// (식 안의 띄어쓰기가 사라짐) 간단한 변환기를 따로 둔다. 입력은 이 파일이 만든 XML뿐이다.
function toComponent(xml) {
  const unesc = (t) => t.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
  const attrsOf = (s) => { const o = {}; s.replace(/([\w:]+)="([^"]*)"/g, (_, k, v) => (o[k] = unesc(v))); return o; };
  const re = /<(\/?)([\w:]+)((?:\s+[\w:]+="[^"]*")*)\s*(\/?)>|([^<]+)/g;
  const stack = [{ kids: [] }];
  let m;
  while ((m = re.exec(xml))) {
    if (m[5] !== undefined) { stack[stack.length - 1].kids.push(unesc(m[5])); continue; }
    const [, close, name, attrs, self] = m;
    if (close) { const n = stack.pop(); stack[stack.length - 1].kids.push(n.comp); continue; }
    const comp = new ImportedXmlComponent(name, Object.keys(attrsOf(attrs)).length ? attrsOf(attrs) : undefined);
    if (self) stack[stack.length - 1].kids.push(comp);
    else stack.push({ comp, kids: [] });
    // 자식은 닫을 때가 아니라 바로 넣기 위해 kids 배열 대신 comp.push 사용
    if (!self) { const top = stack[stack.length - 1]; top.kids = { push: (k) => comp.push(k) }; }
  }
  return stack[0].kids[0];
}

function ommlComponent(linear, opt) {
  return toComponent(ommlXml(linear, opt));
}

module.exports = { parse, ommlXml, ommlComponent };
