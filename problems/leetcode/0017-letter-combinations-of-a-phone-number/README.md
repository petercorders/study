# 17. Letter Combinations of a Phone Number

[LeetCode](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) · Medium · 2026-12-06

## 문제

전화 키패드 숫자 문자열(`2`-`9`, 길이 1~4)이 주어지면, 숫자마다 글자 하나씩 골라 만들 수 있는 모든 조합 반환하기.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "return all possible letter combinations"
   - 💭 답 하나가 아니라 경우를 전부 내놓아야 함 → 완전탐색
   - ➡️ 모든 경우를 빠짐없이 만드는 방법을 고르기
2. 👀 `1 <= digits.length <= 4` · `digits[i] is a digit in the range ['2', '9']`
   - 💭 숫자 하나당 글자 3~4개 → 결과 최대 4^4 = 256개. 다 만들어도 충분하고, 결과 개수 자체가 4^n 이라 더 빠른 방법도 없음
   - ➡️ 최적화 말고 "빠짐없이 · 깔끔하게" 가 목표
3. 👀 "A mapping of digits to letters (just like on the telephone buttons)" + 조합 길이 = 입력 길이
   - 💭 숫자 한 자리 = 트리 한 레벨, 그 숫자의 글자 = 자식. 깊이가 `len(digits)` 로 고정된 트리를 끝까지 내려가면 조합 하나
   - ➡️ 백트래킹(DFS): `path` 에 글자 추가 → 다음 자리로 재귀 → `pop()`
4. 👀 "Return the answer in any order."
   - 💭 순서 상관없음 → 레벨 단위로 넓히든(BFS) 깊이로 내려가든(DFS) 다 정답
   - ➡️ 어느 쪽이든 OK. 대신 순서를 안 보니 매핑 오타가 채점에 안 걸릴 수 있음 → 직접 대조

> 🧭 내 풀이는: 주석의 "원래 있던 곳에서 추가를 계속 해야 해" 로 "앞 결과에 글자를 이어 붙여 넓히기" 를 떠올려 레벨 단위 BFS 로 맞게 풂(1 · 2 · 4번). 놓친 건 3번 — "깊이 고정 트리" 로 알아봤으면 백트래킹 틀(추가 → 재귀 → `pop()`)로 바로 갔을 것이고, 이 틀은 순열 · 부분집합 문제에도 그대로 쓰임. 4번 덕에 `"9": "wxzy"` 오타도 통과해 버림.

## 내 풀이

- 숫자 → 글자 매핑은 dict 로 둠.
- 첫 숫자는 글자를 그대로 리스트에 넣고, 다음 숫자부터는 기존 결과 하나하나에 새 글자를 붙여 새 리스트로 교체.
- 앞 결과를 레벨 단위로 넓혀 가는 반복형 BFS = 결국 카테시안 곱.
- 길이 0~4 모든 입력을 `itertools.product` 결과와 정렬해서 대조, 틀린 것 0개.

## 복잡도

- 시간: O(4^n · n) — 조합이 최대 4^n 개, 조합마다 길이 n 문자열을 만듦
- 공간: O(4^n · n) — 결과 자체

## 아쉬운 점

- `"9": "wxzy"` 오타(y · z 순서 바뀜). LeetCode 는 순서 무관이라 통과했지만, `9` 가 들어간 입력은 출력이 사전순이 아님(길이 0~4 중 1,880개).
- 안쪽 `for digit in digit_list` 가 바깥 루프 `digit` 을 가림. 동작은 하지만 읽을 때 헷갈림.
- `len(digit_list) == 0` 분기는 `digit_list = [""]` 로 시작하면 없앨 수 있음(빈 입력만 `[]` 반환 따로 처리).

## 개선 풀이

백트래킹(DFS) — 경로에 글자 추가 → 다음 자리로 재귀 → `pop()` 으로 되돌리기.

```python
class Solution:
    def letterCombinations(self, digits: str) -> list[str]:
        if not digits:
            return []
        keypad = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                  "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        res, path = [], []

        def dfs(i: int) -> None:
            if i == len(digits):
                res.append("".join(path))
                return
            for ch in keypad[digits[i]]:
                path.append(ch)
                dfs(i + 1)
                path.pop()

        dfs(0)
        return res
```

대안: `["".join(p) for p in itertools.product(*(keypad[d] for d in digits))]` 한 줄, 또는 내 풀이를 `res = [""]` 로 시작해 `res = [r + ch for r in res for ch in keypad[d]]` 로 줄인 반복형.

<details>
<summary>돌려 본 케이스</summary>

| 입력 | 답 | 포인트 |
|---|---|---|
| `"23"` | `ad ae af bd be bf cd ce cf` | 예제 |
| `""` | `[]` | 빈 입력 — `[""]` 아님 |
| `"2"` | `a b c` | 한 자리 |
| `"9"` | `w x y z` | 내 풀이는 `w x z y` (오타) |
| `"79"` | 16개 | 글자 4개짜리끼리 → 최대 분기 |

내 풀이 · 개선 풀이 모두 길이 0~4 전체 입력(4,681개)을 `itertools.product` 와 정렬 대조해서 통과. 개선 풀이는 순서까지 같음.

</details>

## 배운 점

- "모든 조합 · 모든 경우 나열" + 작은 입력이면 바로 백트래킹 떠올리기. 경로 추가 → 재귀 → `pop()` 이 기본 틀.
- 반복형으로 짤 땐 `[""]` 로 시작하면 첫 단계 분기가 사라짐.

## 다음에 이 유형 보면

- **Backtracking**: "all combinations · 모든 경우" + 작은 n 이면 추가 → 재귀 → `pop()` 틀부터. 결과 개수가 곧 시간이라 더 줄일 것 없음
- **Backtracking**: "any order" 면 채점이 순서 · 매핑 오타를 못 잡음 → 작은 입력 결과를 직접 대조
