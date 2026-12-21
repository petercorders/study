class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        # 애너그램이 되려면 순서만 다를 뿐 종류와 갯수가 같아야한다.
        s_dict = dict()
        for s_word in s:            
            s_dict[s_word] = s_dict.get(s_word, 0) + 1
        
        for t_word in t:
            if t_word in s_dict:
                if s_dict[t_word] > 1:
                    s_dict[t_word] = s_dict[t_word] - 1
                elif s_dict[t_word] > 0:
                    s_dict.pop(t_word,None)
                else:
                    return False
            else:
                return False
        
        if s_dict:
            return False
        return True
