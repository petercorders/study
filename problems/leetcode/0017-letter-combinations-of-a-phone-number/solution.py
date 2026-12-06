class Solution:
    def letterCombinations(self, digits: str) -> list[str]:
        ## 원래 있던 곳에서 추가를 계속 해야해
        ## 근데 매핑이 필요하니까 dict은 있어야겠다.
        digit_list = []
        digit_dict = { "2" : "abc", "3" : "def", "4" : "ghi", "5" : "jkl", "6" : "mno", "7" : "pqrs", "8" : "tuv", "9" : "wxzy"}
        for digit in digits:
            temp_list = []
            word = digit_dict.get(digit)
            if len(digit_list) == 0:
                for spell in word:
                    digit_list.append(spell)
            else:                                
                for digit in digit_list:
                    for spell in word:
                        temp_list.append(digit+spell)
                
                digit_list = temp_list

        return digit_list      
