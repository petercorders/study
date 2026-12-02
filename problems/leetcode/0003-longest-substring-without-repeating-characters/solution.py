class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        ##set을 하나 만들어서 있다면 length로 사이즈 파악후 set 초기화 for문 다 끝나면 사이즈 파악 초기화를 하면 안되네 
        ##어떻게 이전 거를 가져오지? set으로 하면 안되고 list로 넣어야 하나?
        ##list로 인덱스 가져와서 그 이후의 것
        count = 0
        listSubstring = list()
        for word in s:
            if word in listSubstring:
                count = max(count, len(listSubstring))
                idx = listSubstring.index(word)
                listSubstring = list(listSubstring[idx+1:])
                listSubstring.append(word)
                               
            else:
                listSubstring.append(word)
        count = max(count, len(listSubstring))
        return count        
