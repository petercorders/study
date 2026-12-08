class Solution:
    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
        ## 에너그램 그룹화
        ## 문자열을 정렬한다음 dict key에 담고 valudes에 추가하는 방식으로 한다음 values 리턴
        anagram_dict = {}
        for word in strs:
            sorted_word = "".join(sorted(word))
            anagram_dict.setdefault(sorted_word, []).append(word)
        
        return list(anagram_dict.values())
