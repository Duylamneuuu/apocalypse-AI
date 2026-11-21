import assert from "node:assert/strict";
import {test} from "node:test";
import {calculate, CalcError} from "../android/web/calculator.mjs";

const exact = (input, value) => assert.deepEqual(calculate(input), {exact:value, approximate:null}, input);

test("basic operations, precedence, grouping and left associativity", () => {
  for (const [input, value] of [["2+3","5"],["10-8","2"],["7×8","56"],["18÷3","6"],
    ["2+3*4","14"],["(2+3)*4","20"],["24/3/2","4"],["12-5-2","5"]]) exact(input,value);
});
test("unary and negative values", () => {
  for (const [input,value] of [["−2+5","3"],["-(2+3)","-5"],["2 * -3","-6"],["-2/-3","2/3"],
    ["+5","5"],["2--3","5"],["0/-9","0"]]) {
    if (value==="2/3") assert.deepEqual(calculate(input),{exact:value,approximate:"0.666666666667"});
    else exact(input,value);
  }
});
test("decimal input is exact, including Vietnamese comma", () => {
  for (const [input,value] of [["0.1+0.2","0.3"],["2,75+1,25","4"],["1.2*0.5","0.6"],
    ["(12+8)×2,5","50"],["0.001+0.009","0.01"],["1/8","0.125"],["-0.5*2","-1"],
    ["999999999999999999+1","1000000000000000000"]]) exact(input,value);
});
test("nonterminating fractions retain exact value and rounded approximation", () => {
  for (const [input,value,approximate] of [["1/3","1/3","0.333333333333"],["2/3","2/3","0.666666666667"],
    ["-2/6","-1/3","-0.333333333333"],["10/6","5/3","1.666666666667"],
    ["1/8+1/6","7/24","0.291666666667"],["1/999999999999999999","1/999999999999999999","0"]]) {
    assert.deepEqual(calculate(input),{exact:value,approximate},input);
  }
});
test("division by zero and malformed expressions fail without a result", () => {
  for (const input of ["1/0","8/(2-2)","", "  ","2+", "(2+3", "2+3)", "( )", "2(3)", "1 2", "1.2.3", "2,", "3/*2", ".5", "1,000,000"]) {
    assert.throws(()=>calculate(input),CalcError,input);
  }
});
test("unsupported syntax, text and grouping are rejected", () => {
  for (const input of ["2e3","2^4","50%","12 kg","1_000","one plus two","1+alert(1)","1;2","Infinity","[]","２+３"]) {
    assert.throws(()=>calculate(input),CalcError,input);
  }
});
test("input, digits, nesting and magnitude bounds", () => {
  for (const input of ["1".repeat(121), "1".repeat(19), "(".repeat(13)+"1"+")".repeat(13),
    "999999999999999999*999999999999999999*999999999999999999"]) assert.throws(()=>calculate(input),CalcError,input);
  exact("(".repeat(12)+"1"+")".repeat(12),"1");
});
test("deterministic property check over 100 small integer pairs", () => {
  for (let i=1n;i<=100n;i++) {
    const a=i*17n-311n, b=i*3n+1n;
    exact(`(${a})+(${b})`,String(a+b));
    exact(`(${a})-(${b})`,String(a-b));
    exact(`(${a})*(${b})`,String(a*b));
    exact(`((${a})*(${b}))/(${b})`,String(a));
  }
});
