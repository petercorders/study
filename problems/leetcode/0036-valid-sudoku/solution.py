class Solution:
    def isValidSudoku(self, board: list[list[str]]) -> bool:
        ## 가능한지 가능하지 않은지를 판단해야 하는 문제
        ## 각 행, 열이 중복이지 않은지 3X3까지 중복이 아닌지 봐야하는 문제
        ## 데이터 구조를 어떻게 해야할까? - dict?
        ## [0][0] - [0][8], [0][0] - [8][0], [0][0], [2][2]

        for ver_idx , vertical in enumerate(board):
            for hor_idx, horiziontal in enumerate(vertical):
                if board[ver_idx][hor_idx] == ".": continue
                for idx in range(9):
                    if idx ==  hor_idx: continue
                    if board[ver_idx][idx] == board[ver_idx][hor_idx]:
                        return False
                for idx in range(9):
                    if idx ==  ver_idx: continue
                    if board[idx][hor_idx] == board[ver_idx][hor_idx]:
                        return False

                start_ver = (ver_idx // 3) * 3
                start_hor = (hor_idx // 3) * 3

                for ver_seq in range(start_ver,start_ver+3):
                    for hor_seq in range(start_hor,start_hor+3):
                        if ver_idx == ver_seq and hor_idx ==  hor_seq: continue
                        if board[ver_idx][hor_idx] == board[ver_seq][hor_seq]:
                            return False

        return True
