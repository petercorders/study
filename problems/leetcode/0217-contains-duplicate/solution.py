class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        # 중복 문제의 경우 set을 이용   
        
        contain_num = set()
        for num in nums:
            if num in contain_num:
                return True
            else:
                contain_num.add(num)
        return False
