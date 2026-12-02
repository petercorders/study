// 대시보드 통계 테스트. 실행: node tests/stats.test.js
const assert = require("node:assert/strict");
const S = require("../site/assets/stats.js");

const P = (date, extra = {}) => ({ date, difficulty: "Easy", platform: "leetcode", tags: ["Array"], status: "self", id: "1", ...extra });
const cases = [];
const test = (name, fn) => cases.push([name, fn]);

test("빈 기록은 연속 0", () => {
  assert.deepEqual(S.streaks([], "2026-12-03"), { current: 0, longest: 0, activeDays: 0 });
});

test("오늘까지 이어진 연속 (같은 날 여러 문제는 하루)", () => {
  const ps = [P("2026-12-01"), P("2026-12-02"), P("2026-12-03"), P("2026-12-03")];
  assert.deepEqual(S.streaks(ps, "2026-12-03"), { current: 3, longest: 3, activeDays: 3 });
});

test("오늘 아직 안 풀었으면 어제까지의 연속을 유지", () => {
  assert.equal(S.streaks([P("2026-12-01"), P("2026-12-02")], "2026-12-03").current, 2);
});

test("이틀 비면 현재 연속 0, 최장은 남는다", () => {
  const st = S.streaks([P("2026-11-28"), P("2026-11-29"), P("2026-11-30"), P("2026-12-01")], "2026-12-03");
  assert.equal(st.current, 0);
  assert.equal(st.longest, 4);
});

test("월 · 연 경계를 넘는 연속", () => {
  const ps = [P("2025-12-30"), P("2025-12-31"), P("2026-01-01"), P("2026-02-28"), P("2026-03-01")];
  const st = S.streaks(ps, "2026-03-01");
  assert.equal(st.current, 2);
  assert.equal(st.longest, 3);
});

test("잔디는 일요일에 시작해 오늘에서 끝난다", () => {
  const cells = S.heatmapCells([P("2026-12-03"), P("2026-12-03"), P("2026-11-30")], "2026-12-03", 53);
  assert.equal(cells[0].weekday, 0);
  assert.equal(cells.at(-1).date, "2026-12-03");
  assert.equal(cells.at(-1).weekday, 4); // 2026-12-03 은 목요일
  assert.equal(cells.length, 52 * 7 + 5);
  assert.equal(cells.at(-1).count, 2);
  assert.equal(cells.find((c) => c.date === "2026-11-30").count, 1);
});

test("분포: 태그는 펼쳐 세고 많은 순, 난이도는 정한 순서", () => {
  const ps = [P("2026-12-01", { tags: ["A", "B"], difficulty: "Hard" }), P("2026-12-02", { tags: ["B"] })];
  assert.deepEqual(S.distribution(ps, (p) => p.tags), [{ key: "B", count: 2 }, { key: "A", count: 1 }]);
  assert.deepEqual(S.distribution(ps, (p) => p.difficulty, ["Easy", "Medium", "Hard"]).map((r) => r.key), ["Easy", "Hard"]);
});

test("단계: 0 · 1 · 2 · 3~4 · 5+", () => {
  assert.deepEqual([0, 1, 2, 3, 4, 5, 9].map(S.level), [0, 1, 2, 3, 3, 4, 4]);
});

test("지역 날짜는 시간대가 아니라 사용자의 달력 날짜", () => {
  assert.equal(S.localToday(new Date(2026, 0, 5, 23, 59)), "2026-01-05");
});

let failed = 0;
for (const [name, fn] of cases) {
  try { fn(); console.log("ok  ", name); } catch (e) { failed++; console.log("FAIL", name, "\n", e.message); }
}
console.log(`${cases.length - failed}/${cases.length} 통과`);
process.exit(failed ? 1 : 0);
