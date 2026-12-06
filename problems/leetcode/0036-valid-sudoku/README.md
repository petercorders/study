# 36. Valid Sudoku

[LeetCode](https://leetcode.com/problems/valid-sudoku/) · Medium · 2026-12-07

## 문제

9×9 스도쿠 판(일부만 채워짐)이 규칙에 맞는지 판단하기. 채워진 숫자가 행 · 열 · 3×3 박스 안에서 겹치지 않으면 `True`.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "Determine if a 9 x 9 Sudoku board is valid." · `board.length == 9` · `board[i].length == 9`
   - 💭 크기가 고정 → 어떻게 짜도 O(1). 속도보다 "81칸을 한 번만 보고 끝나는 구조" 가 목표
   - ➡️ 칸마다 다시 훑지 말고, 한 번 순회하면서 기록하는 방식
2. 👀 "Each row must contain the digits 1-9 without repetition." (column · 3 x 3 sub-box 도 같은 문장)
   - 💭 "without repetition" = 중복 검사 = "이 숫자 이 줄에서 본 적 있나?" → set 으로 O(1) 확인
   - ➡️ 행 9개 · 열 9개 · 박스 9개마다 set. 넣기 전에 이미 있으면 `False`
3. 👀 "Each of the nine 3 x 3 sub-boxes of the grid"
   - 💭 칸 `(r, c)` 가 몇 번 박스인지 바로 계산돼야 박스 set 을 고를 수 있음
   - ➡️ 박스 번호 = `(r // 3, c // 3)` (한 줄로 쓰면 `r // 3 * 3 + c // 3`)
4. 👀 "Only the filled cells need to be validated" · "A Sudoku board (partially filled) could be valid but is not necessarily solvable."
   - 💭 빈칸 `.` 은 건너뛰고, 풀 수 있는지는 안 봐도 됨 → 백트래킹으로 풀어 볼 필요 없음
   - ➡️ 채워진 칸의 중복만 확인

> 🧭 내 풀이는: 주석의 "각 행, 열이 중복이지 않은지 3X3까지" 로 2번 규칙을 잡았고, 박스 시작점 `(ver_idx // 3) * 3` 으로 3번도 옴. 4번(`.` 건너뛰기)도 맞음. 멈춘 곳은 주석의 "데이터 구조를 어떻게 해야할까? - dict?" — 여기서 "중복 = 본 적 있나 → set" 으로 갔으면 칸마다 27칸을 다시 훑는 대신 81칸 한 번 순회로 끝났음.

## 내 풀이

- 채워진 칸마다 같은 행 9칸 · 같은 열 9칸 · 같은 3×3 박스 9칸을 다시 훑어서 같은 숫자가 있으면 `False`.
- 박스 시작점은 `(idx // 3) * 3`, 자기 자신 칸은 `continue` 로 뺌.
- 무작위 보드 20,000개(채움 10~50%)를 set 풀이와 비교해서 불일치 0, 예제 1 · 2 통과.

## 복잡도

- 시간: O(1) — 9×9 고정. 꽉 찬 보드면 칸마다 24번 비교 → 81 × 24 = 1,944번. n×n 판으로 일반화하면 O(n³) (set 풀이는 O(n²))
- 공간: O(1)

## 아쉬운 점

- 같은 쌍을 양쪽에서 두 번씩 비교함(A 가 B 를 보고, 나중에 B 가 다시 A 를 봄). 본 숫자를 set 에 기록하면 한 번이면 됨.
- `horiziontal` 은 안 쓰는 변수(+ 오타). `for c, x in enumerate(row)` 로 받아서 값까지 쓰면 됨.
- `board[ver_idx][hor_idx]` 를 6번 넘게 반복 → `x = board[r][c]` 로 한 번만.

## 개선 풀이

행 · 열 · 박스마다 set 9개씩, 81칸 한 번 순회.

```python
class Solution:
    def isValidSudoku(self, board: list[list[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                x = board[r][c]
                if x == ".":
                    continue
                b = (r // 3) * 3 + c // 3
                if x in rows[r] or x in cols[c] or x in boxes[b]:
                    return False
                rows[r].add(x)
                cols[c].add(x)
                boxes[b].add(x)
        return True
```

대안: set 하나에 `(r, x)` · `(c, x)` 가 겹치지 않게 `("r", r, x)` · `("c", c, x)` · `("b", r // 3, c // 3, x)` 튜플을 넣기. 그룹이 늘어도 키만 추가하면 됨.

<details>
<summary>돌려 본 케이스</summary>

| 입력 | 답 | 포인트 |
|---|---|---|
| 예제 1 | `true` | |
| 예제 1 에서 `[0][0]` 을 `8` 로 | `false` | 왼쪽 위 박스에 8 두 개 (0번 열에도 8 이 겹침) |
| 꽉 찬 정답 판 | `true` | 조기 종료 없음 → 비교 1,944번 다 돎 |
| 무작위 20,000개 | set 풀이와 같음 | 내 풀이 · 개선 풀이 모두 불일치 0 (그중 `true` 2,625개) |

</details>

## 배운 점

- "without repetition · 중복 없이" 가 보이면 다시 훑지 말고 "본 적 있나" 를 set 에 기록.
- 행 · 열 · 박스처럼 여러 그룹을 동시에 볼 땐 그룹마다 set, 또는 키를 (그룹, 값) 으로.

## 다음에 이 유형 보면

- **Hash Table**: "without repetition · 중복" 이 보이면 다시 훑지 말고 "본 적 있나" 를 `set` 에 기록 — 넣기 전에 `in` 확인
- **Hash Table**: 여러 그룹을 동시에 중복 체크하면 키를 (그룹, 값) 으로 — `("r", r, x)` · `("c", c, x)` · `("b", r // 3, c // 3, x)` 를 set 하나에
- **Matrix**: 격자를 k×k 블록으로 나누면 블록 번호는 `(r // k, c // k)` — 시작점을 구해 다시 훑지 말고 번호로 묶기
