class Solution:
    def topKFrequent(self, nums: list[int], k: int) -> list[int]:
        numsDict = dict()
        for num in nums:
            if num in numsDict:
                numsDict[num] += 1
            else:
                 numsDict[num] = 1
        
        return sorted(numsDict, key=numsDict.get, reverse=True)[:k]
