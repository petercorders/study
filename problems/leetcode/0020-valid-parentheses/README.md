# 20. Valid Parentheses

[LeetCode](https://leetcode.com/problems/valid-parentheses/) · Easy · 2026-12-23

## 문제

괄호 `()[]{}` 로만 된 문자열 `s` 에서 모든 괄호가 종류와 순서에 맞게 닫히면 `True`, 아니면 `False`.

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 "Open brackets must be closed by the same type of brackets."
   - 💭 닫는 괄호가 나올 때마다 "이게 어떤 여는 괄호의 짝인가" 를 바로 알아야 함
   - ➡️ 짝을 `dict` 로 적어 두기: `(` → `)`, `{` → `}`, `[` → `]`
2. 👀 "Open brackets must be closed in the correct order." · Example 5: `s = "([)]"` → `false`
   - 💭 `([)]` 는 종류별 개수가 다 맞는데도 `false` → 개수만 세면 틀림. **가장 최근에 연 괄호가 먼저 닫혀야** 함
   - ➡️ 마지막에 넣은 걸 먼저 꺼내는(LIFO) 스택. 열면 `append`, 닫으면 `pop` 해서 짝 비교
3. 👀 "Every close bracket has a corresponding open bracket of the same type."
   - 💭 닫는데 열린 게 없으면(`)`) 실패. 반대로 열어 놓고 안 닫은 것(`(`)도 1번 문장 위반
   - ➡️ `pop` 하기 전에 스택이 비었는지 확인 + 다 돌고 나서 스택이 비었는지 확인
4. 👀 `1 <= s.length <= 10^4`
   - 💭 길이 1 도 들어옴. 괄호는 둘씩 짝이라 1 뿐 아니라 홀수 길이는 전부 `false`
   - ➡️ `len(s) % 2` 면 바로 `return False` (없어도 답은 맞음, 빨리 끝내기용)

> 🧭 내 풀이는: 1~3번을 전부 해냄. 스택을 고른 것도, 빈 스택 확인 두 군데도 맞음. 4번은 절반 — `len(s) <= 1` 로 길이 1 만 걸렀고, "홀수면 전부" 까지는 안 감. 주석이 없으니 "최근에 연 것부터 닫힌다 → 스택" 한 줄만 남기면 완벽.

## 내 풀이

- 여는 괄호는 스택에 넣고, 닫는 괄호가 나오면 `pop` 해서 `shape_dict` 로 짝을 비교.
- 잘한 점: 실패하는 경우 세 가지를 모두 챙김 — 닫는데 스택이 빔 `)`, 짝이 안 맞음 `(]`, 끝났는데 남음 `(`.
- 성장한 점: 스택을 처음 쓴 문제. 12-15 자료구조 정리의 "최근 것부터 꺼내기, 괄호 짝 → 스택" 을 바로 코드로 옮김.
- 예제 5개 통과. 길이 8 이하의 모든 괄호 문자열(약 200만 개)과 무작위 30,000개를 "`()` `[]` `{}` 를 계속 지워서 빈 문자열이 되나" 와 비교해 불일치 0.

## 복잡도

- 시간: O(n) — 괄호마다 `append` · `pop` 최대 한 번씩
- 공간: O(n) — `((((` 처럼 여는 괄호만 있으면 전부 스택에 쌓임

## 아쉬운 점

정석 풀이라 로직은 고칠 것 없음. 아래는 다듬기.

- `len(s) <= 1` 은 `len(s) % 2` 로 넓힐 수 있음. 길이 3, 5 도 바로 걸러짐.
- 여는 괄호 목록이 `shape_valid` 와 `shape_dict` 키에 두 번 있음. `if shape in shape_dict` 면 하나로 됨.
- 마지막 `if stack: return False` / `return True` 는 `return not stack` 한 줄. [242번](https://petercorders.github.io/study/p/leetcode/0242-valid-anagram/)의 `if s_dict` 와 같은 습관.

## 개선 풀이

여는 괄호 대신 **앞으로 나와야 할 닫는 괄호**를 스택에 넣기. 닫을 때는 꺼낸 값과 같은지만 보면 됨.

```python
class Solution:
    def isValid(self, s: str) -> bool:
        if len(s) % 2:
            return False
        pair = {"(": ")", "{": "}", "[": "]"}
        stack = []
        for ch in s:
            if ch in pair:
                stack.append(pair[ch])  # 기대하는 닫는 괄호
            elif not stack or stack.pop() != ch:
                return False
        return not stack
```

- 흔한 형태: `dict` 를 `{")": "(", ...}` 로 뒤집고 여는 괄호를 그대로 넣은 뒤 `stack.pop() != pair[ch]` 로 비교. 빅오는 똑같음.

## 배운 점

- 순서까지 맞아야 하는 짝은 개수로 못 품. "가장 최근 것부터" 가 보이면 스택.
- 스택은 비었는지를 두 번 봄 — 꺼내기 전, 다 끝난 뒤.

## 다음에 이 유형 보면

<!-- 한 줄 = `- **유형**: 체크포인트` (1~3개). 유형은 태그 이름 그대로 → 사이트 '유형별 노트' 에 모이고, 같은 유형에 같은 문장이면 한 줄로 합쳐진다. -->

- **Stack**: "짝 맞추기 · 가장 최근 것부터 처리" 가 보이면 스택 — 나중에 연 게 먼저 닫히는지(LIFO) 예제로 확인
- **Stack**: `pop` 하기 전에 비었는지, 다 돌고 나서 비었는지 두 번 확인 — 끝에 남아 있으면 짝을 못 찾은 것
