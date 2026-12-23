# 1047. Remove All Adjacent Duplicates In String

[LeetCode](https://leetcode.com/problems/remove-all-adjacent-duplicates-in-string/) · Easy · 2026-12-23

## 문제

소문자 문자열 `s` 에서 붙어 있는 같은 글자 2개를 지우는 일을 더 못 할 때까지 반복한 결과를 반환.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "We repeatedly make **duplicate removals** on `s` until we no longer can."
   - 💭 한 번 훑고 끝이 아님. Example 1 `"abbaca"` 는 `bb` 를 지우면 `"aaca"` → 떨어져 있던 `aa` 가 새로 붙음
   - ➡️ 지운 뒤에 새로 붙는 쌍까지 처리할 방법이 필요
2. 👀 `1 <= s.length <= 10^5`
   - 💭 지울 때마다 처음부터 다시 훑으면 최악 O(n²) → 10^5 에서는 무리. 새로 붙는 건 **지운 자리 바로 왼쪽 글자**와 다음 글자뿐
   - ➡️ 남은 글자를 스택에 쌓고 top 과만 비교. 같으면 `pop`, 다르면 `append`. `pop` 하면 그 왼쪽 글자가 top 이 되니 새로 붙은 쌍도 다음 비교에서 걸림
3. 👀 "It can be proven that the answer is **unique**."
   - 💭 어느 쌍부터 지워도 결과가 같음
   - ➡️ 왼쪽부터 한 번만 돌면서 보이는 대로 지워도 됨

> 🧭 내 풀이는: 주석 "list 에서 하나씩 보면서 -1이 같으면 pop" 이 2번의 결론 그대로. 접근은 끝까지 맞음. 빠진 건 이유 — 왜 `-1` 만 봐도 되는지. "pop 하면 새로 붙는 글자가 다시 -1 에 온다" 까지 적으면 완벽.

## 내 풀이

- 글자를 하나씩 보면서 리스트 끝(`[-1]`)과 같으면 `pop`, 다르면 `append`. 이름만 안 붙였지 스택 정석 풀이.
- 잘한 점: 빈 리스트 확인을 `[-1]` 앞에 둠. 결과도 `+=` 로 이어 붙이지 않고 `"".join` 으로 마지막에 한 번만 합침.
- 성장한 점: 바로 전 [20번](https://petercorders.github.io/study/p/leetcode/0020-valid-parentheses/)에서 처음 쓴 스택을 같은 틀(top 비교 → `pop` / `append`)로 바로 적용. 이번엔 접근도 주석으로 먼저 적음.
- 예제 1~2 통과, 무작위 30,000개를 "인접 중복을 하나씩 지우기" 완전탐색과 비교해 불일치 0.

## 복잡도

- 시간: O(n) — 글자마다 `append` · `pop` 최대 한 번씩
- 공간: O(n) — 지울 게 없으면 전부 스택에 쌓임

## 아쉬운 점

로직은 고칠 것 없음. 이름만.

- `duplicate_list` 에 남는 건 중복이 아니라 **안 지워진 글자**. `stack` 이면 역할이 바로 보임.
- `word` 는 한 글자니까 `ch`. [2351번](https://petercorders.github.io/study/p/leetcode/2351-first-letter-to-appear-twice/)에서도 나온 습관.

## 개선 풀이

로직은 그대로, 이름과 주석만 다듬기.

```python
class Solution:
    def removeDuplicates(self, s: str) -> str:
        stack = []  # 지금까지 안 지워진 글자
        for ch in s:
            if stack and stack[-1] == ch:
                stack.pop()  # 왼쪽 글자가 다시 top → 새로 붙는 쌍도 다음에 걸림
            else:
                stack.append(ch)
        return "".join(stack)
```

- 대안(투 포인터): 배열 앞쪽을 덮어쓰면서 쓰기 위치를 스택 top 처럼 사용. 파이썬은 문자열을 못 고쳐서 어차피 `list(s)` 가 필요 → 이득 거의 없음, 개념만.

<details>
<summary>실측: 스택 vs 반복해서 다시 훑기 (Python 3.11, 가운데부터 연쇄로 다 지워지는 입력)</summary>

| 길이 | 내 풀이 (스택) | 다시 훑기 |
|---|---|---|
| 5,000 | 0.10ms | 679ms |
| 10,000 | 0.21ms | 2,130ms |
| 20,000 | 0.41ms | 8,205ms |

</details>

## 배운 점

- 스택은 괄호 짝뿐 아니라 "지우면 양옆이 새로 붙는" 문제에도 씀. `pop` 하면 직전 상태로 돌아가서 다시 훑을 필요가 없음.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Stack**: "repeatedly" 가 나오고, 지우면 양옆이 새로 붙는 연쇄 제거면 스택 top 과 비교 — 지울 때마다 처음부터 다시 훑으면 O(n²)
