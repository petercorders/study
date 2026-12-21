# 242. Valid Anagram

[LeetCode](https://leetcode.com/problems/valid-anagram/) · Easy · 2026-12-22

## 문제

두 문자열 `s`, `t` 가 서로 애너그램(글자 구성은 같고 순서만 다름)이면 `True`, 아니면 `False`.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "return `true` if `t` is an anagram of `s`"
   - 💭 애너그램 = 순서는 상관없고 글자 종류와 개수가 같음 → 위치는 버리고 개수만 비교하면 됨
   - ➡️ `dict` 하나에 `s` 로 더하고 `t` 로 빼기. 전부 0 이면 애너그램
2. 👀 `1 <= s.length, t.length <= 5 * 10^4`
   - 💭 `s.length`, `t.length` 를 따로 적음 = 두 길이가 다를 수 있음. 길이가 다르면 개수가 같을 수 없으니 세어 볼 필요도 없음
   - ➡️ 길이부터 비교. 길이가 같으면 남는 글자가 있을 때 모자란 글자도 꼭 있음 → 빼다가 음수가 되는지만 보면 끝
3. 👀 "`s` and `t` consist of lowercase English letters." · Follow up: "What if the inputs contain Unicode characters?"
   - 💭 소문자뿐이면 26칸 배열로도 셀 수 있음. 유니코드가 들어오면 `ord(ch) - ord("a")` 가 26칸을 벗어남
   - ➡️ 글자 자체를 키로 쓰는 `dict` 면 Follow up 까지 코드 수정 없이 통과

> 🧭 내 풀이는: 주석의 "순서만 다를 뿐 종류와 갯수가 같아야한다" 가 바로 1번. `dict` 로 세서 3번 Follow up 도 이미 해결됨. 놓친 건 2번 — 길이를 먼저 안 봐서 "남은 글자가 있나" 를 `pop` 과 마지막 `if s_dict` 로 따로 챙겨야 했음.

## 내 풀이

- `s` 의 글자 개수를 `dict` 에 세고, `t` 를 돌면서 하나씩 뺌. 마지막 하나면 `pop`, 없는 글자면 바로 `False`.
- 다 돌고 `dict` 에 남은 게 있으면 `False`, 비었으면 `True`.
- 잘한 점: 코드보다 애너그램의 정의를 주석으로 먼저 적음. [49번](https://petercorders.github.io/study/p/leetcode/0049-group-anagrams/)과 같은 "애너그램 = 구성이 같다" 를 이번엔 정렬 말고 개수로 품.
- 성장한 점: [347번](https://petercorders.github.io/study/p/leetcode/0347-top-k-frequent-elements/)에서 아쉬웠던 `if in / else` 세기를 `dict.get(x, 0) + 1` 한 줄로 씀.
- 예제 1~2 통과, 무작위 30,000개를 `Counter(s) == Counter(t)` 와 비교해 불일치 0.

## 복잡도

n = 문자열 길이, k = 글자 종류 수

- 시간: O(n) — `s` 한 번, `t` 한 번
- 공간: O(k) — 소문자만이면 최대 26개

## 아쉬운 점

- 안쪽 `else: return False` 는 절대 안 탐 — 1 이면 바로 `pop` 해서 `dict` 에 0 이 남지 않음(무작위 30,000개에서 실행 0번). [중간 점검](https://petercorders.github.io/study/reports/2026-12-12-midterm/)의 "특수 분기 없애기" 와 같은 습관.
- 길이 체크가 없음. `t` 가 한 글자 짧기만 해도 끝까지 다 세고 나서야 `False`.
- 마지막 `if s_dict: return False` / `return True` 는 `return not s_dict` 한 줄.

## 개선 풀이

길이부터 비교하고, 빼다가 음수면 `False`. `pop` 도 마지막 확인도 없어지고 `t` 쪽 분기는 하나만 남음.

```python
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        count = {}
        for ch in s:
            count[ch] = count.get(ch, 0) + 1
        for ch in t:
            count[ch] = count.get(ch, 0) - 1
            if count[ch] < 0:  # t 에 더 많은 글자
                return False
        return True
```

- 한 줄 대안: `return Counter(s) == Counter(t)` — O(n). 실전에선 이게 제일 짧고 빠름.
- 정렬 대안: `return sorted(s) == sorted(t)` — O(n log n).
- 배열 대안: 소문자만이면 `[0] * 26` 에 더하고 빼기. 유니코드가 들어오면 못 씀(한글을 넣으면 `IndexError`).

<details>
<summary>실측 (Python 3.11, n = 50,000, 15회 중 최소)</summary>

| 입력 | 내 풀이 | 길이 체크 + 음수 | `Counter` | 정렬 | 배열 26칸 |
|---|---|---|---|---|---|
| 애너그램 | 3.3ms | 3.1ms | 1.7ms | 6.6ms | 3.0ms |
| `t` 가 한 글자 짧음 | 3.3ms | 0.0001ms | 1.8ms | 6.5ms | 0.0001ms |

- 배열은 길이 체크를 넣은 버전. `Counter` · 정렬도 앞에 길이 체크를 붙이면 둘째 줄은 똑같이 바로 끝남.

</details>

## 배운 점

- 길이 체크 한 줄이 시간만 줄이는 게 아니라 뒤쪽 분기까지 없애 줌.
- 0 이 되면 지울지, 0 으로 둘지 하나만 정하기. 지우기로 했으면 0 을 확인하는 분기는 필요 없음.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Hash Table**: "두 문자열 · 배열의 구성이 같나" 면 길이부터 비교 → `dict` 하나에 한쪽은 더하고 한쪽은 빼다가 음수면 바로 `False`
- **String**: Follow up 에 "Unicode" 가 나오면 26칸 배열은 탈락 — 글자를 그대로 키로 쓰는 `dict` · `Counter` 로
