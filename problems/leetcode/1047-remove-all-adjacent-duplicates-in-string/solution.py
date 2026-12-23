class Solution:
    def removeDuplicates(self, s: str) -> str:
        # list 에서 하나씩 보면서 -1이 같으면 pop
        duplicate_list = list()
        for word in s:            
            if duplicate_list and duplicate_list[-1] == word:
                duplicate_list.pop()
            else:
                duplicate_list.append(word)
        
        return "".join(duplicate_list)
