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
  const reset = () => { output.textContent = "—"; state.textContent = ""; };
  expression.addEventListener("input", reset);
  form.addEventListener("submit", event => {
    event.preventDefault();
    reset();
    try {
      const result = calculate(expression.value);
      output.textContent = result.exact;
      state.textContent = result.approximate === null
        ? "Kết quả chính xác."
        : `Giá trị gần đúng (làm tròn tối đa 12 chữ số thập phân): ${result.approximate}`;
    } catch (error) {
      state.textContent = error instanceof CalcError ? error.message : "Không thể tính biểu thức này.";
    }
  });
  form.addEventListener("reset", reset);
}
