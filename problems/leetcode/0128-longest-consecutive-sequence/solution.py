class Solution:
    def longestConsecutive(self, nums: list[int]) -> int:
        # 최장 연속을 세는 변수가 하나 있고
        # 하나씩 돌면서 set에 담아서 있는지 다음이 있는지 없는지 판단을 해야하거나
        # 정렬을 한번 하고 
        num_set = set(nums)
        result_count = 0
        
        for num in num_set:            
            if (num - 1) not in num_set:
                current_num = num
                current_count = 1
                
                while (current_num + 1) in num_set:
                    current_num += 1
                    current_count += 1

                result_count = max(result_count, current_count)

        return result_count
