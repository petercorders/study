class Solution:
    def intToRoman(self, num: int) -> str:
        ##숫자를 문자로 변경해야하는 문제
        ## 몫과 나머지를 이용해서 문제를 풀어야할거 같다
        ## 제일 높은숫자 부터 나눈 뒤 1이상이거나 4또는 9로 시작하지 않는지를 봐야할거 같은데
        result_word = ""
        roman = {
            1000: "M",
            500: "D",
            100: "C",
            50: "L",
            10: "X",
            5: "V",
            1: "I",
        }

        for roman_num, spell in roman.items():
            minusNumber = 0
            if roman_num == 1:
                result_word += spell * num
                break
            if num // roman_num > 0:
                result_word += spell * (num // roman_num)
                minusNumber += (roman_num * (num // roman_num))
            
            compareNumber = 0
            if roman_num > 100:
                compareNumber = 100
            elif roman_num > 10:
                compareNumber = 10
            else:
                compareNumber = 1
        
            if num % roman_num >= roman_num - compareNumber:
                result_word += (roman.get(compareNumber)+spell)
                minusNumber += roman_num - compareNumber
        
            num -= minusNumber
            if num == 0:
                break

        return result_word
