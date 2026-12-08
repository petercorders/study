# 49. Group Anagrams

[LeetCode](https://leetcode.com/problems/group-anagrams/) · Medium · 2026-12-09

## 문제

문자열 배열에서 애너그램(같은 문자 구성, 순서만 다른 것)끼리 묶어서 그룹 리스트로 반환. 순서는 상관없음.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "group the anagrams together"
   - 💭 "묶어라" = 단어끼리 서로 비교(O(n²))가 아니라, 같은 그룹이면 똑같이 나오는 **대표값(키)** 을 만들어 거기에 모으면 됨
   - ➡️ 해시맵 `키 → 단어 리스트`. 한 번 순회로 끝
2. 👀 `"nat"` and `"tan"` are anagrams as they can be rearranged to form each other
   - 💭 애너그램 = 순서만 다르고 문자 구성이 같음 → 순서를 지운 값이 키. 순서를 지우는 방법은 둘: 정렬하거나, 개수를 세거나
   - ➡️ 정렬 키 `"".join(sorted(w))` 또는 카운트 키
3. 👀 `strs[i] consists of lowercase English letters.`
   - 💭 문자 종류가 26개로 고정 → 정렬 대신 26칸 카운팅 배열로 구성을 표현할 수 있음. 정렬 O(k log k) → 카운팅 O(k)
   - ➡️ `tuple(count)` 를 키로 (리스트는 해시가 안 돼서 튜플)
4. 👀 `1 <= strs.length <= 10^4` · `0 <= strs[i].length <= 100`
   - 💭 단어는 최대 100자로 짧음 → 정렬 키도 충분히 빠름. 카운트 키와 차이는 상수배 수준. 빈 문자열 `""` 도 들어옴
   - ➡️ 정렬 키로 풀어도 통과. 빈 문자열은 키 `""` / 0만 있는 튜플로 자연스럽게 한 그룹

> 🧭 내 풀이는: 주석의 "정렬한다음 dict key에 담고 values에 추가" 로 1 · 2번을 바로 잡음 — 방향 자체가 정답. `setdefault` 로 키 없을 때 분기도 없앰. 3번(소문자 26개 → 카운팅 키)까지는 안 갔는데, 4번 제약에서는 정렬 키가 실제로 더 빠를 때도 있어서 놓쳤다기보다 트레이드오프 선택 문제.

## 내 풀이

- 단어마다 정렬한 문자열을 키로, 해시맵에 `setdefault(key, []).append(word)`.
- 마지막에 `list(anagram_dict.values())` 반환.
- 예제 1 · 2 · 3 통과, 무작위 입력 20,000개를 카운트 키 풀이와 대조해서 불일치 0.

## 복잡도

n = 단어 수, k = 최대 단어 길이

- 시간: O(n·k log k) — 단어마다 정렬
- 공간: O(n·k) — 키 + 그룹에 담긴 단어

## 아쉬운 점

- 방향은 맞음(정규화 키 + 해시맵). 크게 고칠 건 없음.
- `setdefault(key, [])` 는 키가 이미 있어도 매번 빈 리스트를 새로 만듦 → `defaultdict(list)` 가 더 흔하고 의도가 바로 읽힘.
- 소문자만이라는 제약을 쓰면 키를 O(k) 로 만들 수 있음(아래). 다만 파이썬에선 `sorted` 가 C 로 돌아서 짧은 단어는 정렬 키가 더 빠름 — 단어 1만 개 기준 k=5 면 정렬 2.1ms vs 카운트 4.8ms, k=100 이면 정렬 50ms vs 카운트 27ms.

## 개선 풀이

26칸 카운트 튜플을 키로. 시간 O(n·k), 공간 O(n·k).

```python
from collections import defaultdict

class Solution:
    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
        groups = defaultdict(list)
        for w in strs:
            count = [0] * 26
            for ch in w:
                count[ord(ch) - ord("a")] += 1
            groups[tuple(count)].append(w)
        return list(groups.values())
```

대안: 내 풀이 그대로 `defaultdict(list)` + `groups["".join(sorted(w))].append(w)`. 문자 종류가 정해져 있지 않으면(유니코드 등) 정렬 키가 더 일반적.

<details>
<summary>돌려 본 케이스</summary>

| 입력 | 답 | 포인트 |
|---|---|---|
| `["eat","tea","tan","ate","nat","bat"]` | `[["eat","tea","ate"],["tan","nat"],["bat"]]` | 그룹 순서는 첫 등장 순(dict 순서 유지). 순서 무관이라 OK |
| `[""]` | `[[""]]` | 빈 문자열도 키 `""` 로 한 그룹 |
| `["a"]` | `[["a"]]` | |
| 무작위 20,000개 (`a`~`c`, 길이 0~4) | 카운트 키 풀이와 같음 | 불일치 0 |

</details>

## 배운 점

- "같은 것끼리 묶어라" 는 서로 비교가 아니라 "같은 그룹이면 같은 값이 나오는 키" 를 만드는 문제.
- 키 만드는 방법(정렬 · 카운팅)은 입력 제약(문자 종류 · 길이)을 보고 고름.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Hash Table**: "같은 그룹으로 묶어라(group)" 가 보이면 서로 비교하지 말고, 순서 등을 지워 정규화한 키 → `defaultdict(list)` 에 모으기
- **Hash Table**: 리스트는 키가 안 됨 — 카운트 배열 같은 키는 `tuple()` 로 바꿔서
- **String**: "lowercase English letters" 면 문자 구성은 26칸 카운트 배열로 O(k) — 정렬 O(k log k) 대신. 단, 짧은 문자열이면 파이썬 `sorted` 가 더 빠를 수 있음
