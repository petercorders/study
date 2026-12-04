class Solution:
    def romanToInt(self, s: str) -> int:
        ## 문자열을 숫자로 치환하는 경우
        ## 새로운 문자가 오기 전까지 비교해서 더하거나 그냥 더하면 될거 같음
        ## 작은숫자가 앞에 오는지 확인해서 오는경우 빼야해

        beforeS = ""
        resultSum = 0
        roman = {"I" : 1, "V" : 5, "X":10, "L" : 50, "C" : 100, "D" : 500, "M": 1000}
        for spell in s:
            if beforeS == "":
                beforeS = spell                
            elif roman.get(beforeS) >= roman.get(spell):
                resultSum += roman.get(beforeS)           
                beforeS = spell     
            else:
                resultSum -= roman.get(beforeS)
                beforeS = spell
        resultSum += roman.get(beforeS)

        return resultSum        
