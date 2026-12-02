# 3. Longest Substring Without Repeating Characters

[LeetCode](https://leetcode.com/problems/longest-substring-without-repeating-characters/) · Medium · 2026-12-03

## 문제

중복 문자 없는 가장 긴 substring 의 길이 구하기. 연속 구간이어야 함(`"pwwkew"` 의 `"pwke"` 는 안 됨).

## 내 풀이

- 리스트에 현재 윈도우를 담고 문자를 하나씩 추가함.
- 중복 문자가 나오면 길이로 max 갱신 → 그 문자 index + 1 부터 잘라서 윈도우 유지(슬라이딩 윈도우).
- 처음엔 set 을 통째로 초기화하려 했는데, `"dvdf"` 처럼 중복 뒤쪽 문자까지 버려져서 틀림 → "중복 다음부터 남기기" 로 바꿈.
- 중복 없이 끝나는 경우(`"au"`)를 위해 루프 뒤에 max 한 번 더.

## 복잡도

- 시간: O(n·k) — `in` · `index()` · 슬라이싱이 윈도우 길이 k 만큼 돎 (k ≤ 문자 종류 수)
- 공간: O(k)

## 아쉬운 점

- 리스트 `in` · `index()` 는 선형 탐색. 해시맵/set 이면 O(1).
- `list(listSubstring[idx+1:])` — 슬라이싱이 이미 새 리스트라 `list()` 는 불필요한 복사.
- 윈도우를 리스트로 들고 다닐 필요 없음. left/right 포인터 두 개면 충분.

## 개선 풀이

해시맵에 문자별 마지막 index 를 저장하고, 중복이면 left 를 그 다음 칸으로 점프. O(n).

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}  # 문자 → 마지막 index
        left = best = 0
        for right, ch in enumerate(s):
            if ch in last and last[ch] >= left:  # 윈도우 안의 중복만
                left = last[ch] + 1
            last[ch] = right
            best = max(best, right - left + 1)
        return best
```

대안: set + 투 포인터 — 중복이 빠질 때까지 left 를 한 칸씩 당김. 이것도 O(n).

<details>
<summary>돌려 본 케이스</summary>

| 입력 | 답 | 포인트 |
|---|---|---|
| `"abcabcbb"` | 3 | 기본 |
| `"bbbbb"` | 1 | 전부 같은 문자 |
| `"pwwkew"` | 3 | substring 이지 subsequence 아님 |
| `""` | 0 | 빈 문자열 |
| `"dvdf"` | 3 | 초기화 방식이 틀리는 케이스 |
| `"abba"` | 2 | `last[ch] >= left` 빼면 3 나옴 |
| `"au"` | 2 | 루프 뒤 max 필요 |

내 풀이 · 개선 풀이 · 투 포인터 모두 위 케이스 + 랜덤 문자열 3,000개(브루트포스 비교) 통과.

</details>

## 배운 점

- 중복 나오면 처음부터가 아니라 중복 다음부터 → 이게 슬라이딩 윈도우.
- 해시맵 점프 방식은 윈도우 밖의 옛 index 를 걸러야 함(`"abba"`).
