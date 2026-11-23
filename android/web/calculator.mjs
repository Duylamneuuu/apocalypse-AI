// Explicit, model-independent arithmetic. No evaluation of JavaScript or text commands.
const LIMIT = 10n ** 48n;
const MAX_INPUT = 120;
const MAX_DEPTH = 12;
const MAX_DIGITS = 18;
const abs = n => n < 0n ? -n : n;

export class CalcError extends Error {}

function gcd(a, b) {
  a = abs(a); b = abs(b);
  while (b !== 0n) [a, b] = [b, a % b];
  return a;
}

function rational(n, d = 1n) {
  if (d === 0n) throw new CalcError("Không thể chia cho 0.");
  if (d < 0n) { n = -n; d = -d; }
  const g = gcd(n, d);
  n /= g; d /= g;
  if (abs(n) > LIMIT || d > LIMIT) throw new CalcError("Kết quả vượt giới hạn máy tính.");
  return {n, d};
}

function combine(a, op, b) {
  switch (op) {
    case "+": return rational(a.n * b.d + b.n * a.d, a.d * b.d);
    case "-": return rational(a.n * b.d - b.n * a.d, a.d * b.d);
    case "*": return rational(a.n * b.n, a.d * b.d);
    case "/": return rational(a.n * b.d, a.d * b.n);
    default: throw new CalcError("Phép tính không hợp lệ.");
  }
}

function decimal(text) {
  const [whole, frac = ""] = text.replace(",", ".").split(".");
  if (whole.length + frac.length > MAX_DIGITS) throw new CalcError("Mỗi số tối đa 18 chữ số.");
  return rational(BigInt(whole + frac), 10n ** BigInt(frac.length));
}

function parse(raw) {
  if (typeof raw !== "string" || !raw.trim() || raw.length > MAX_INPUT) {
    throw new CalcError("Nhập phép tính không quá 120 ký tự.");
  }
  const s = raw.replaceAll("×", "*").replaceAll("÷", "/").replaceAll("−", "-");
  const tokens = [];
  for (let i = 0; i < s.length;) {
    if (/\s/u.test(s[i])) { i++; continue; }
    const match = /^[0-9]+(?:[.,][0-9]+)?/.exec(s.slice(i));
    if (match) { tokens.push(match[0]); i += match[0].length; continue; }
    if ("+-*/()".includes(s[i])) { tokens.push(s[i++]); continue; }
    throw new CalcError("Chỉ dùng số, dấu thập phân, + − × ÷ và ngoặc.");
  }
  let i = 0;
  const expect = () => new CalcError("Biểu thức chưa đúng cú pháp.");
  function primary(depth) {
    if (depth > MAX_DEPTH) throw new CalcError("Quá nhiều cấp ngoặc.");
    let sign = 1n;
    while (tokens[i] === "+" || tokens[i] === "-") {
      if (tokens[i++] === "-") sign = -sign;
    }
    let value;
    if (tokens[i] === "(") {
      i++;
      value = sum(depth + 1);
      if (tokens[i++] !== ")") throw expect();
    } else {
      const token = tokens[i++];
      if (!token || !/^[0-9]/.test(token)) throw expect();
      value = decimal(token);
    }
    return rational(sign * value.n, value.d);
  }
  function product(depth) {
    let value = primary(depth);
    while (tokens[i] === "*" || tokens[i] === "/") {
      const op = tokens[i++];
      value = combine(value, op, primary(depth));
    }
    return value;
  }
  function sum(depth) {
    let value = product(depth);
    while (tokens[i] === "+" || tokens[i] === "-") {
      const op = tokens[i++];
      value = combine(value, op, product(depth));
    }
    return value;
  }
  const value = sum(0);
  if (i !== tokens.length) throw expect();
  return value;
}

function fixed(n, digits) {
  const negative = n < 0n;
  const str = abs(n).toString().padStart(digits + 1, "0");
  const value = digits ? str.slice(0, -digits) + "." + str.slice(-digits) : str;
  return (negative ? "-" : "") + (digits ? value.replace(/0+$/, "").replace(/\.$/, "") : value);
}

export function calculate(expression) {
  const {n, d} = parse(expression);
  if (d === 1n) return {exact: n.toString(), approximate: null};
  let rest = d, twos = 0, fives = 0;
  while (rest % 2n === 0n) { rest /= 2n; twos++; }
  while (rest % 5n === 0n) { rest /= 5n; fives++; }
  const digits = Math.max(twos, fives);
  if (rest === 1n && digits <= 18) {
    return {exact: fixed(n * 10n ** BigInt(digits) / d, digits), approximate: null};
  }
  // Keep the reduced fraction exact; explicitly mark decimal display as rounded.
  const scaled = abs(n) * 10n ** 12n;
  const rounded = scaled / d + (2n * (scaled % d) >= d ? 1n : 0n);
  return {exact: `${n}/${d}`, approximate: fixed(n < 0n ? -rounded : rounded, 12)};
}

if (typeof document !== "undefined") {
  const form = document.getElementById("calculatorForm");
  const expression = document.getElementById("expression");
  const output = document.getElementById("calcResult");
  const state = document.getElementById("calcStatus");
  const langSelect = document.getElementById("calcUiLang");
  const LANG_KEY = "lastsignal.ui-lang.v1";
  const ERRORS = {
    "Không thể chia cho 0.": "Cannot divide by zero.",
    "Kết quả vượt giới hạn máy tính.": "The result is outside the calculator limit.",
    "Phép tính không hợp lệ.": "The operation is not valid.",
    "Mỗi số tối đa 18 chữ số.": "Each number can have at most 18 digits.",
    "Nhập phép tính không quá 120 ký tự.": "Enter an expression of at most 120 characters.",
    "Chỉ dùng số, dấu thập phân, + − × ÷ và ngoặc.": "Use only numbers, a decimal mark, + − × ÷, and parentheses.",
    "Biểu thức chưa đúng cú pháp.": "The expression syntax is not valid.",
    "Quá nhiều cấp ngoặc.": "Too many nested parentheses."
  };
  let uiLang = "vi";
  function tx(viText, enText) { return uiLang === "en" ? enText : viText; }
  function shown(message) {
    if (uiLang !== "en") return message;
    if (ERRORS[message]) return ERRORS[message];
    const prefix = "Giá trị gần đúng (làm tròn tối đa 12 chữ số thập phân): ";
    if (message.startsWith(prefix)) {
      return "Approximate value (rounded to at most 12 decimal places): " + message.slice(prefix.length);
    }
    if (message === "Kết quả chính xác.") return "Exact result.";
    if (message === "Không thể tính biểu thức này.") return "This expression could not be calculated.";
    return message;
  }
  function applyChrome() {
    document.documentElement.lang = uiLang === "en" ? "en" : "vi";
    document.title = "LastSignal — " + tx("Máy tính offline", "Offline calculator");
    document.getElementById("calcBack").textContent = tx("← Về chat LastSignal", "← Back to LastSignal chat");
    document.getElementById("calcLangCaption").textContent = tx("Ngôn ngữ giao diện", "Interface language");
    document.getElementById("calcTitle").textContent = tx("Máy tính offline", "Offline calculator");
    document.getElementById("calcIntro").textContent = tx(
      "Phép tính số học thông thường, chạy ngay trong trình duyệt. Không gọi AI, không cần kết nối đến model, không lưu biểu thức.",
      "Ordinary arithmetic, run in the browser. It does not call the AI, does not need the model, and does not save the expression.");
    document.getElementById("calcExprLabel").textContent = tx("Biểu thức", "Expression");
    document.getElementById("syntaxHelp").textContent = tx(
      "Dùng số, + − × ÷ hoặc * /, và ngoặc. Dấu phẩy hoặc chấm là dấu thập phân; không dùng dấu phân cách hàng nghìn. Không nhận văn bản, đơn vị hoặc công thức chuyên môn.",
      "Use numbers, + − × ÷ or * /, and parentheses. A comma or dot is the decimal mark; do not use thousands separators. Text, units, and specialist formulas are not accepted.");
    document.getElementById("calcSubmit").textContent = tx("Tính", "Calculate");
    document.getElementById("calcReset").textContent = tx("Xóa", "Clear");
    document.getElementById("calcResultLabel").textContent = tx("Kết quả", "Result");
    document.getElementById("calcDisclaimer").textContent = tx(
      "Máy tính độc lập với chat: không kiểm tra tính đúng đắn của giả thiết hoặc suy luận, không xác nhận các câu trả lời của AI.",
      "The calculator is separate from chat: it does not check whether a scenario is right, and it does not confirm AI answers.");
    if (state.dataset.raw) state.textContent = shown(state.dataset.raw);
  }
  function remember(message) {
    state.dataset.raw = message;
    state.textContent = shown(message);
  }
  try { uiLang = localStorage.getItem(LANG_KEY) === "en" ? "en" : "vi"; } catch (_) { uiLang = "vi"; }
  langSelect.value = uiLang;
  langSelect.addEventListener("change", () => {
    uiLang = langSelect.value === "en" ? "en" : "vi";
    try { localStorage.setItem(LANG_KEY, uiLang); } catch (_) {}
    applyChrome();
  });
  const reset = () => { output.textContent = "—"; state.dataset.raw = ""; state.textContent = ""; };
  expression.addEventListener("input", reset);
  form.addEventListener("submit", event => {
    event.preventDefault();
    reset();
    try {
      const result = calculate(expression.value);
      output.textContent = result.exact;
      remember(result.approximate === null
        ? "Kết quả chính xác."
        : `Giá trị gần đúng (làm tròn tối đa 12 chữ số thập phân): ${result.approximate}`);
    } catch (error) {
      remember(error instanceof CalcError ? error.message : "Không thể tính biểu thức này.");
    }
  });
  form.addEventListener("reset", reset);
  applyChrome();
}
