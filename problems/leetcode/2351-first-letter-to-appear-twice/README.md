# 2351. First Letter to Appear Twice

[LeetCode](https://leetcode.com/problems/first-letter-to-appear-twice/) · Easy · 2026-12-22

## 문제

소문자 문자열 `s` 에서 두 번째 등장이 가장 빠른 글자를 반환.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "A letter `a` appears twice before another letter `b` if the second occurrence of `a` is before the second occurrence of `b`."
   - 💭 "first" 의 기준은 첫 등장이 아니라 **두 번째 등장** 순서. `"abccbaacz"` 에서 `a` 가 제일 먼저 나오지만 답은 `c`
   - ➡️ 왼쪽부터 보면서 "본 적 있나?" 를 `set` 으로 확인. 처음 걸린 자리가 가장 앞선 두 번째 등장이라 그 글자가 바로 답 → 즉시 `return`
2. 👀 "`s` will contain at least one letter that appears twice."
   - 💭 중복이 무조건 있음 → 루프 안에서 반드시 `return`
   - ➡️ 못 찾은 경우의 처리는 없어도 됨
3. 👀 "`s` consists of lowercase English letters."
   - 💭 나올 수 있는 글자가 26개뿐 → 늦어도 27번째 글자에서는 중복. 기록할 것도 글자마다 "봤다 / 안 봤다" 하나
   - ➡️ `set` 으로 충분하고, 26비트 정수 하나(비트마스크)로도 됨

> 🧭 내 풀이는: 주석의 "맨 처음 중복 되는 것을 찾은 뒤 return" 이 1번이고, 2번도 코드와 맞음(루프 뒤 `return` 없음). 놓친 건 3번 — 소문자 26개라는 제약을 안 씀. 주석에 "맨 처음 = 두 번째 등장이 가장 빠른 것" 까지 적으면 기준이 더 분명함.

## 내 풀이

- 앞에서부터 보면서 `set` 에 이미 있으면 그 글자를 반환, 없으면 추가.
- 잘한 점: 같은 날 푼 [217번](https://petercorders.github.io/study/p/leetcode/0217-contains-duplicate/)과 같은 패턴("본 적 있나" → `set`, 찾는 즉시 `return`)을 바로 알아봄. 반환값만 `True` 에서 글자로 바뀜.
- 예제 1~2 통과, 무작위 20,000개를 "두 번째 등장 index 가 최소인 글자" 를 직접 구한 값과 비교해 불일치 0.

## 복잡도

- 시간: O(n) — 한 번 순회, `set` 확인 · 추가는 평균 O(1)
- 공간: O(1) — `set` 에 들어가는 글자가 최대 26개

## 아쉬운 점

- 변수 이름 `word` 는 단어로 읽힘. 한 글자니까 `ch`.
- `return` 뒤 `else` 는 없어도 됨 (217번과 같은 습관).
- 중복이 없는 입력이면 `None` 이 나와서 타입 힌트 `-> str` 과 안 맞음. 여기선 문제가 중복을 보장해서 괜찮음.

## 개선 풀이

26개 글자의 "봤다" 표시를 정수 하나의 비트로 — 태그에 Bit Manipulation 이 있는 이유.

```python
class Solution:
    def repeatedCharacter(self, s: str) -> str:
        seen = 0
        for ch in s:
            bit = 1 << (ord(ch) - ord("a"))  # a → 0번 비트, z → 25번 비트
            if seen & bit:                   # 이미 켜져 있으면 두 번째 등장
                return ch
            seen |= bit                      # 봤다고 표시
```

- 배열 대안: `seen = [False] * 26` 에 `ord(ch) - ord("a")` 를 인덱스로 표시.
- 빅오는 셋 다 시간 O(n) · 공간 O(1) 로 같음. 파이썬에선 `set` 이 오히려 빨라서 원래 풀이로 충분하고, 비트마스크는 기법 연습용.

<details>
<summary>실측 (Python 3.11, 27번째 글자에서 처음 중복, 1회 호출)</summary>

| 내 풀이 (`set`) | 배열 26칸 | 비트마스크 |
|---|---|---|
| 0.70µs | 0.83µs | 1.29µs |

</details>

## 배운 점

- "first" 가 나오면 무엇의 순서인지 먼저 확인. 첫 등장 순서로 풀면 예제 1에서 `c` 대신 `a` 가 나옴.
- 입력 종류가 26개로 정해져 있으면 `set` 도 공간 O(1).

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Bit Manipulation**: "lowercase English letters" + "있다 / 없다" 만 기록하면 되면 `set` 대신 정수 하나로 — 확인 `seen & bit`, 추가 `seen |= bit`
- **String**: "first ~" 를 찾으라면 첫 등장 순서인지 두 번째 등장 순서인지부터 확인 — 두 번째 등장 기준이면 왼쪽부터 보다가 처음 걸린 글자가 답
