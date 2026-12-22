class Solution:
    def isValid(self, s: str) -> bool:
        stack = []
        shape_valid = "({["
        shape_dict = {'(' : ')','{':'}','[':']'}
        if len(s) <= 1:
            return False
        for shape in s:
            if shape in shape_valid:
                stack.append(shape)
            else:
                if not stack:
                    return False               
                if shape_dict[stack.pop()] != shape:
                    return False
        if stack:
            return False
        return True
