class Solution:
    def setZeroes(self, matrix: list[list[int]]) -> None:
        """
        Do not return anything, modify matrix in-place instead.
        """
        ## 행과 열을 0으로 변경해야함
        ## return은 하지말고 matrix를 고쳐야함
        ## 일단 0이 어느행렬에 있는지 알아야 진행가능
        ## 아니면 행이 0이 있는경우 재귀함수로 해결이 가능하지 않을까? 근데 중복을 하기가 너무 어렵다
        ## 체크를 한다?
        row_changed_set = set()

        for col_idx,col in enumerate(matrix):            
            checked_row_zero = False
            for row_idx,row in enumerate(col):
                if row == 0:
                    checked_row_zero = True
                    row_changed_set.add(row_idx)
            if checked_row_zero:
                matrix[col_idx] = [0] * len(col)

        for col_idx,col in enumerate(matrix):
            for row_changed in row_changed_set:
                matrix[col_idx][row_changed] = 0
