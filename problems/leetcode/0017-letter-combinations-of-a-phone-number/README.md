# 17. Letter Combinations of a Phone Number

[LeetCode](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) · Medium · 2026-12-06

## 문제

전화 키패드 숫자 문자열(`2`~`9`, 길이 0~4)이 주어지면, 숫자마다 글자 하나씩 골라 만들 수 있는 모든 조합 반환하기.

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

### 이렇게 풀었어야

- "가능한 **모든 조합**을 나열" + 입력 길이 ≤ 4 + 결과가 최대 4^n → 완전탐색, 그중 백트래킹(DFS)이 정석.
- 숫자 한 자리 = 트리 한 레벨, 그 숫자의 글자 = 자식 노드. 경로(`path`)를 들고 내려가다 길이가 `len(digits)` 가 되면 결과에 추가하고 되돌아옴.
- 결과 개수 자체가 4^n 이라 더 빠른 방법은 없음 → 최적화보다 "빠짐없이, 깔끔하게" 나열하는 게 목표.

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
