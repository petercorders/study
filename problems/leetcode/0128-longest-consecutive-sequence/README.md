# 128. Longest Consecutive Sequence

[LeetCode](https://leetcode.com/problems/longest-consecutive-sequence/) · Medium · 2026-12-10

## 문제

정렬 안 된 정수 배열에서 1씩 이어지는 값들(`1, 2, 3, 4`)의 최장 길이. 배열 안 위치는 상관없음.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "Given an unsorted array of integers nums, return the length of the longest consecutive elements sequence."
   - 💭 정렬돼 있으면 옆 칸끼리 +1 인지만 보면 끝. 정렬이 안 돼 있으니 떠오르는 건 두 갈래 — 정렬하고 훑기 vs "다음 값(+1)이 있나" 를 바로 물어보기
   - ➡️ 후보 두 개: 정렬 O(n log n) / `set` 조회 O(1)
2. 👀 "You must write an algorithm that runs in O(n) time."
   - 💭 정렬은 O(n log n) 이라 이 한 줄로 탈락. 남은 건 `set` 에 다 넣고 "`x + 1` 있나?" 를 묻는 쪽
   - ➡️ `num_set = set(nums)` 후 값마다 오른쪽으로 이어 세기
3. 👀 `0 <= nums.length <= 10^5`
   - 💭 그런데 **모든 값에서** 이어 세면 `1..n` 같은 입력에서 1에서 n칸, 2에서 n-1칸 … → O(n²). 10^5 면 50억 번이라 시간 초과 — 여기가 이 문제에서 제일 어려운 곳
   - ➡️ 같은 구간을 여러 번 세는 게 문제 → **구간의 시작점에서만** 센다. 시작점 = `x - 1` 이 `set` 에 없는 값
4. 👀 Example 2: `nums = [0,3,7,2,5,8,4,6,0,1]` → `9` (`0` 이 두 번)
   - 💭 값이 중복돼도 연속 길이엔 한 번만 셈. 원본 배열을 돌면 같은 시작점(`0`)을 두 번 세게 됨
   - ➡️ 순회도 `nums` 말고 `num_set`

> 🧭 내 풀이는: 주석의 "set에 담아서 다음이 있는지" vs "정렬을 한번 하고" 가 정확히 1번의 두 갈래. 그중 `set` 쪽을 골라 2번(O(n) 이면 정렬 탈락)을 맞게 통과했고, 제일 어려운 3번 — "모든 값에서 세면 O(n²)" — 을 `if (num - 1) not in num_set` 한 줄로 넘김. 4번(`num_set` 순회)까지 챙겨서 놓친 단계 없음. 어려웠던 곳도 이 3번 — 주석엔 아직 시작점 생각이 없고 코드에서 처음 나옴.

## 내 풀이

- `nums` 를 `set` 으로 바꾸고, `set` 을 돌면서 `num - 1` 이 없는 값(= 구간 시작점)만 고름.
- 시작점에서 `num + 1` 이 있는 동안 while 로 이어 세고, 최대 길이 갱신.
- 시작점이 아니면(`num - 1` 이 있으면) 그 값은 앞 시작점의 while 이 세 줄 거라 건너뜀.
- 예제 1~3 + `[]` → `0` 통과, 무작위 20,000개를 정렬 기준 풀이와 대조해 불일치 0.

## 복잡도

- 시간: O(n) — for 는 n번, while 은 **전체 합쳐서** 최대 n번
  - while 안에서 밟는 값은 "시작점 뒤에 이어지는 값" 이고, 각 값은 정확히 한 구간에만 속함 → 각 값은 while 에서 한 번만 밟힘
  - 실측: `0..99999` 를 섞은 입력에서 시작점 1개, while 99,999번 (n - 1)
  - 시작점 검사를 빼고 모든 값에서 세면 `range(20000)` 에서 while 약 2억 번 · 7.8초 → 내 풀이는 0.0015초
- 공간: O(n) — `num_set`

## 아쉬운 점

- 로직은 고칠 것 없음. 굳이 꼽으면 이름 정도 — `result_count` → `longest`, `current_num` → `cur` 면 한눈에 읽힘.
- 잘한 점 하나 더: `nums` 가 아니라 `num_set` 을 순회한 것. `[0] * 5000 + list(range(5000))` 에서 `nums` 를 돌면 시작점 `0` 을 5,001번 다시 세서 while 약 2,500만 번 · 0.78초, `num_set` 순회는 0.00초. 중복 개수 × 구간 길이로 커져서 길이 10^5 급이면 while 25억 번.

## 개선 풀이

이미 정석이라 바꿀 풀이 없음. 비교용으로 주석의 다른 갈래 — 정렬 풀이(O(n log n), 문제의 O(n) 요구는 못 맞춤).

```python
class Solution:
    def longestConsecutive(self, nums: list[int]) -> int:
        longest = cur = 0
        prev = None
        for x in sorted(set(nums)):
            cur = cur + 1 if prev is not None and x == prev + 1 else 1
            longest = max(longest, cur)
            prev = x
        return longest
```

- 중복을 `set` 으로 먼저 지워야 `[1, 2, 2, 3]` 에서 `2, 2` 가 연속을 끊지 않음.

## 배운 점

- "모든 원소에서 뻗어 나가며 세기" 가 O(n²) 이면, **같은 구간을 여러 번 세고 있지 않나** 부터 의심 → 대표(시작점)에서만 세면 각 원소가 한 번씩만 밟혀 O(n).
- 제약의 O(n) 문장은 "정렬 쓰지 마" 라는 뜻.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Hash Table**: 연속 구간 · 이어지는 값을 세면 `set` 에 넣고 "`x - 1` 이 없는 시작점" 에서만 while — 각 값이 한 번만 밟혀 O(n)
- **Hash Table**: `set` 을 만들었으면 원본 대신 `set` 을 순회 — 중복 값이 같은 작업(시작점 검사 · while)을 반복하지 않게
- **Array**: "unsorted" + "must run in O(n)" 이면 정렬(O(n log n))은 탈락 → `set` · `dict` 조회로
