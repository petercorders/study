class Solution:
    def repeatedCharacter(self, s: str) -> str:
        # 처음 중복된 문자열을 찾는 문제
        # 문자열 중에서 맨 처음 중복 되는 것을 찾은 뒤 return
        repeated_set = set()
        for word in s:
            if word in repeated_set:
                return word
            else:
                repeated_set.add(word)
