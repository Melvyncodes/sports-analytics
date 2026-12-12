import test from "node:test";
import assert from "node:assert/strict";
import { summarize } from "./model.mjs";
test("worked example", () => { const s=summarize(6,10); assert.equal(s.pointsPerShot,1.2); assert.equal(s.low.toFixed(3),"0.313"); assert.equal(s.high.toFixed(3),"0.832"); });
test("boundary examples", () => { assert.equal(summarize(0,10).rate,0); assert.equal(summarize(10,10).rate,1); assert.ok(summarize(60,100).low > summarize(6,10).low); });
test("invalid totals and incomplete input", () => {
  assert.throws(() => summarize(9,8), RangeError);
  assert.throws(() => summarize(NaN, 2), RangeError);
  assert.throws(() => summarize(1.5, 2), RangeError);
});
