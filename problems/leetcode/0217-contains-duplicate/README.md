# 217. Contains Duplicate

[LeetCode](https://leetcode.com/problems/contains-duplicate/) · Easy · 2026-12-22

## 문제

정수 배열에 두 번 이상 나오는 값이 하나라도 있으면 `True`, 전부 다르면 `False`.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "return true if any value appears at least twice in the array"
   - 💭 "at least twice" = 지금 보는 값을 앞에서 본 적 있나? 몇 번 나왔는지, 어디 있는지는 안 물어봄 → 개수(`dict`)까지 셀 필요 없음
   - ➡️ 본 값을 `set` 에 넣으면서, 넣기 전에 `in` 으로 확인
2. 👀 `1 <= nums.length <= 10^5`
   - 💭 모든 쌍을 비교하면 최대 약 50억 번 → 시간 초과. 본 값을 리스트에 담아도 `in` 이 매번 훑어서 똑같이 O(n²)
   - ➡️ 확인이 평균 O(1) 인 `set` 으로 한 번만 순회 → O(n)
3. 👀 "if any value" · "return false if every element is distinct"
   - 💭 `True` 는 하나만 찾으면 확정, `False` 는 끝까지 봐야 확정
   - ➡️ 찾는 즉시 `return True`, 루프가 끝나면 `return False`

> 🧭 내 풀이는: 주석의 "중복 문제의 경우 set을 이용" 이 바로 1번. `set` 을 골라 2번(O(n))이 풀렸고, 3번(찾는 즉시 `return`)까지 코드에 있음. 놓친 단계 없음. 주석에 "왜 set 인지"(`n ≤ 10^5` → 확인이 O(1) 이어야 함)까지 한 줄 있으면 완벽.

## 내 풀이

- 빈 `set` 을 두고 앞에서부터 보면서, 이미 있으면 바로 `True`, 없으면 추가. 끝까지 없으면 `False`.
- 잘한 점: 중복을 만나는 즉시 끝남. 맨 앞 두 개가 같으면 10만 개짜리 배열도 2개만 보고 끝.
- 성장한 점: [3번](https://petercorders.github.io/study/p/leetcode/0003-longest-substring-without-repeating-characters/)은 리스트 `in`, [36번](https://petercorders.github.io/study/p/leetcode/0036-valid-sudoku/)은 매번 다시 훑기였는데 이번엔 처음부터 `set`. [중간 점검](https://petercorders.github.io/study/reports/2026-12-12-midterm/)의 고칠 습관 2번("본 적 있나?"는 바로 set / dict)을 그대로 적용함.
- 예제 1~3 통과, 무작위 20,000개를 `len(set(nums)) != len(nums)` 와 비교해 불일치 0.

## 복잡도

- 시간: O(n) — 원소마다 `set` 확인 · 추가 한 번씩 (평균 O(1))
- 공간: O(n) — 중복이 없으면 전부 `set` 에 들어감

## 아쉬운 점

- 로직은 고칠 것 없음. `if` 에서 `return` 하니까 `else` 는 없어도 됨 — 들여쓰기 한 단계가 줄어듦.

## 개선 풀이

이미 정석이라 `else` 만 뺀 버전.

```python
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        seen = set()
        for num in nums:
            if num in seen:
                return True
            seen.add(num)
        return False
```

- 한 줄 대안: `return len(set(nums)) != len(nums)` — 짧지만 중복이 맨 앞에 있어도 `set` 을 끝까지 만듦.
- 정렬 대안: `nums.sort()` 후 이웃끼리 비교 — O(n log n) 이라 느린 대신 추가 공간이 적음. 입력 배열 순서가 바뀌는 건 주의.

<details>
<summary>실측 (Python 3.11, n = 10^5, 15회 중 최소)</summary>

| 입력 | 내 풀이 | `len(set)` 한 줄 | 정렬 후 이웃 비교 |
|---|---|---|---|
| 중복 없음 | 4.6ms | 3.0ms | 11.5ms |
| 맨 앞 두 개가 같음 | 0.0001ms | 2.8ms | 9.2ms |
| 추가 메모리 (중복 없음) | 6.0MB | - | 0.4MB |

- 중복이 없으면 한 줄 버전이 조금 빠름(`set` 만들기가 C 로 돎). 중복이 앞에 있으면 내 풀이가 압도적.

</details>

## 배운 점

- "중복 있나?" 는 개수를 셀 필요 없이 `set` 하나면 끝.
- `len(set)` 한 줄은 짧은 대신 조기 종료가 없음. 빅오는 같아도 멈출 수 있는지가 다름.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Hash Table**: "without repetition · 중복" 이 보이면 다시 훑지 말고 "본 적 있나" 를 `set` 에 기록 — 넣기 전에 `in` 확인
- **Array**: "any · 하나라도 있으면 true" 면 다 모은 뒤 비교하지 말고 찾는 즉시 `return` — `false` 만 끝까지 보고 확정
