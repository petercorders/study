# 347. Top K Frequent Elements

[LeetCode](https://leetcode.com/problems/top-k-frequent-elements/) · Medium · 2026-12-11

## 문제

정수 배열에서 가장 자주 나온 값 k개를 반환. 순서 상관없음.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "Given an integer array nums and an integer k, return the k most frequent elements."
   - 💭 "most frequent" → 일단 값마다 몇 번 나왔는지부터 세야 함. 그다음이 "빈도 순 위에서 k개" 고르기
   - ➡️ `dict`(`Counter`) 로 빈도 세기 O(n). 남은 문제는 "u개 고유값 중 상위 k개"
2. 👀 Follow up: "Your algorithm's time complexity must be better than O(n log n), where n is the array's size."
   - 💭 가장 먼저 떠오르는 건 빈도로 정렬 후 앞에서 k개. 그런데 모든 값이 다르면 고유값 u = n 이라 정렬이 O(n log n) — 이 한 줄이 정확히 그걸 막음
   - ➡️ 전체 정렬은 탈락. k개만 필요하니 크기 k 힙 O(n log k), 또는 정렬 자체를 안 하는 방법을 찾기
3. 👀 `1 <= nums.length <= 10^5` — 빈도는 아무리 커도 n
   - 💭 빈도가 1..n 범위의 정수로 한정됨 → 비교 정렬 대신 빈도를 **인덱스**로 쓸 수 있음
   - ➡️ 버킷: `buckets[빈도]` 에 값을 담고 큰 빈도부터 k개 → O(n)
4. 👀 "It is guaranteed that the answer is unique." · "You may return the answer in any order."
   - 💭 k번째와 k+1번째 빈도가 같은 경우는 안 나옴 → 동점 처리 고민 안 해도 됨. 순서도 자유라 결과만 k개 맞추면 됨
   - ➡️ 버킷을 뒤에서부터 이어 붙이다 k개 넘으면 `[:k]` 로 끊어도 안전

> 🧭 내 풀이는: 1번(해시맵으로 빈도 세기)은 정확히 했고, 상위 k개 고르기를 `sorted(..., key=numsDict.get)` 로 처리 — 2번 Follow up 의 "O(n log n) 보다 빠르게" 를 못 넘은 지점. 3번(빈도 ≤ n 이라 버킷 가능)까지는 안 감. LeetCode 채점은 통과하니 Follow up 을 읽고 "정렬 말고 뭐가 있나" 를 한 번 더 물었어야 함.

## 내 풀이

- `numsDict` 에 값별 빈도를 셈 (`in` 확인 후 `+= 1` / `= 1`).
- 키를 빈도 기준 내림차순 정렬 → 앞에서 k개 자름.
- 예제 1~3 통과, 답이 유일한 무작위 입력 10,000개를 `Counter.most_common` 기준과 대조해 불일치 0.

## 복잡도

- 시간: O(n + u log u) — 세기 n, 고유값 u개 정렬 u log u. 모든 값이 다르면 u = n → O(n log n)
- 공간: O(u) — `numsDict`
- 참고: 이 문제 제약(`-10^4 <= nums[i] <= 10^4`) 에선 u ≤ 20,001 이라 실제로는 정렬 부담이 크지 않음. Follow up 은 n 기준 이야기

## 아쉬운 점

- Follow up(O(n log n) 보다 빠르게)을 못 맞춤 — 모든 값이 다르면 그대로 O(n log n).
- 빈도 세기 5줄은 `Counter(nums)` 한 줄, 아니면 `d[num] = d.get(num, 0) + 1`.
- 들여쓰기 한 칸 어긋남 — `numsDict[num] = 1` 앞이 공백 5칸 (파이썬은 블록 안에서만 맞으면 통과).

## 개선 풀이

빈도는 1..n 이니까 빈도를 인덱스로 하는 버킷에 담고, 큰 빈도부터 k개. O(n).

```python
from collections import Counter

class Solution:
    def topKFrequent(self, nums: list[int], k: int) -> list[int]:
        cnt = Counter(nums)
        buckets = [[] for _ in range(max(cnt.values()) + 1)]
        for x, c in cnt.items():
            buckets[c].append(x)
        res = []
        for b in reversed(buckets):
            res += b
            if len(res) >= k:
                return res[:k]
```

- 힙 한 줄 대안: `heapq.nlargest(k, cnt, key=cnt.get)` — O(n log k).
- 버킷 크기는 `len(nums) + 1` 말고 `max(빈도) + 1` 로. 빈 리스트를 n+1개 만들면 그 비용이 커서 실측에서 오히려 제일 느림.

<details>
<summary>실측 (Python 3.11, k = 10, 5회 중 최소)</summary>

| 입력 | 내 풀이 | `Counter` + 정렬 | 버킷 (`n+1` 칸) | 버킷 (`max+1` 칸) | 힙 |
|---|---|---|---|---|---|
| n = 10^5, u = 20,001 | 5.5ms | 3.8ms | 9.8ms | 3.1ms | 3.2ms |
| n = 10^6, u = 300,000 | 107.5ms | 78.5ms | 256.7ms | 68.6ms | 73.9ms |

- 내 풀이와 `Counter` + 정렬의 차이는 대부분 세기 쪽(파이썬 루프 vs C 구현).
- u log u 정렬이 C 로 돌아서 이 크기에선 빅오 차이가 크게 안 보임 — Follow up 은 실측보다 "정렬 말고 다른 길을 아는가" 를 묻는 것.

</details>

## 배운 점

- "Top K" 는 전체를 줄 세울 필요 없음 — k개만 필요하면 힙(n log k), 키 값의 범위가 작으면 버킷(O(n)).
- 빈도는 항상 1..n 범위의 정수 → 정렬 대신 인덱스로 쓸 수 있다.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Heap (Priority Queue)**: "Top K · 상위 k개" 면 전체 정렬(n log n) 말고 크기 k 힙 — `heapq.nlargest(k, cnt, key=cnt.get)` O(n log k)
- **Bucket Sort**: 정렬 기준 값이 1..n 같은 작은 정수(빈도 등)면 비교 정렬 말고 그 값을 인덱스로 버킷에 — O(n)
- **Counting**: 빈도 세기는 `if in / else` 분기 말고 `Counter(nums)` 한 줄
