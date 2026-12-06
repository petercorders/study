# 13. Roman to Integer

[LeetCode](https://leetcode.com/problems/roman-to-integer/) · Easy · 2026-12-05

## 문제

로마 숫자 문자열(1~3999)을 정수로 바꾸기. 작은 기호가 큰 기호 앞에 오면 빼기(`IV` = 4, `CM` = 900).

## 생각의 흐름

👀 문제에서 볼 곳 → 💭 그래서 든 생각 → ➡️ 접근 결정

1. 👀 `1 <= s.length <= 15` · "It is guaranteed that s is a valid roman numeral in the range [1, 3999]."
   - 💭 입력이 짧고 항상 올바름 → 성능 · 잘못된 입력 걱정 없음
   - ➡️ 한 번 훑는 O(n), 입력 검사는 안 해도 됨
2. 👀 "Roman numerals are usually written largest to smallest from left to right."
   - 💭 기본은 그냥 다 더하기. 순서가 뒤집힌 곳만 따로 처리하면 됨
   - ➡️ 기호 → 값 해시맵으로 더해 나가기
3. 👀 "I can be placed before V (5) and X (10) to make 4 and 9." (X · C 도 같은 문장)
   - 💭 빼는 경우 = 작은 기호 **오른쪽에 더 큰 기호** 가 올 때. 판단하려면 다음 문자를 알아야 함
   - ➡️ `i + 1` 과 비교하거나, 오른쪽 → 왼쪽으로 돌면서 직전에 더한 값보다 작으면 빼기

> 🧭 내 풀이는: 주석의 "작은 숫자가 앞에 오는지 확인해서 빼야 해" 로 3번까지 정확히 옴. 다만 직전 문자를 들고 다니는 방향을 골라 첫 문자 분기 · 루프 뒤 처리가 붙음 — "다음 문자가 필요" → "뒤에서부터 돌면 상태가 필요 없다" 까지 한 걸음 더 갔어야 했음.

## 내 풀이

- 기호 → 값 해시맵을 두고, 직전 문자(`beforeS`)를 들고 다니면서 지금 문자와 비교함.
- 직전 값 ≥ 지금 값이면 직전 값을 더하고, 작으면 뺌(`IV` 의 `I`).
- 첫 문자는 `beforeS == ""` 분기로 넘기고, 마지막 문자는 루프 뒤에서 한 번 더 더함.
- 1~3999 전부 표준 변환과 대조해서 맞음.

## 복잡도

- 시간: O(n) — 문자열 한 번 순회
- 공간: O(1) — 기호 7개짜리 해시맵

## 아쉬운 점

- 첫 문자용 `beforeS == ""` 분기 + 루프 뒤 처리가 따로 있음. 다음 문자(`i+1`)와 비교하거나 오른쪽→왼쪽으로 돌면 둘 다 없앨 수 있음.
- `roman.get()` 대신 `roman[...]` 가 나음. 이상한 문자가 들어오면 지금은 `None` 비교로 `TypeError` 가 나는데, `[]` 면 `KeyError: 'A'` 로 원인이 바로 보임.
- 같은 값을 `roman.get(beforeS)` 로 여러 번 조회함. 변수에 한 번 담으면 읽기 편함.

## 개선 풀이

오른쪽에서 왼쪽으로 돌면서 지금까지 본 가장 큰 값보다 작으면 뺌. 분기 하나로 끝.

```python
class Solution:
    def romanToInt(self, s: str) -> int:
        roman = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total = prev = 0
        for ch in reversed(s):
            v = roman[ch]
            if v < prev:  # 오른쪽에 더 큰 게 있으면 빼기 (IV 의 I)
                total -= v
            else:
                total += v
                prev = v
        return total
```

대안: 왼쪽→오른쪽으로 돌면서 `i + 1 < len(s) and roman[s[i]] < roman[s[i + 1]]` 이면 빼기.

<details>
<summary>돌려 본 케이스</summary>

| 입력 | 답 | 포인트 |
|---|---|---|
| `"III"` | 3 | 더하기만 |
| `"LVIII"` | 58 | 큰 → 작은 순서 |
| `"MCMXCIV"` | 1994 | 빼기 3번 (`CM` · `XC` · `IV`) |
| `"MMMCMXCIX"` | 3999 | 최댓값 |
| `"IA"` | — | 내 풀이 `TypeError`, 개선 풀이 `KeyError: 'A'` |

내 풀이 · 개선 풀이 모두 1~3999 전부 표준 변환(자릿수 룩업 테이블)과 대조해서 통과.

</details>

## 배운 점

- 로마 숫자는 "오른쪽에 더 큰 게 있으면 빼기" 하나로 정리됨 → 뒤에서부터 돌면 직전 상태 관리가 필요 없음.
- 입력이 확실한 dict 조회는 `[]` 로. `.get()` 은 없을 수 있는 키에만.

## 다음에 이 유형 보면

- **Hash Table**: 기호 ↔ 값처럼 정해진 대응은 if 분기 말고 표(dict · (값, 기호) 리스트)에 넣고 조회만
- **String**: 문자 뜻이 오른쪽 문자에 달려 있으면(`IV`) 뒤에서부터 돌며 직전 값과 비교 — 첫 문자 · 루프 뒤 분기가 사라짐
