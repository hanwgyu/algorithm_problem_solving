from functools import lru_cache
from typing import List

# 문제 해설: 돌을 1,2,3개중 가져가는데, 가져간 돌들의 values 가 최대가 되어야 한다. 
# 두 선수가 자기가 이길 수 있게 플레이했을때 이기게 되는 선수는?

# minmax
# Alice는 + 점수, Bob은 - 점수를 가진다고 가정하자.
# 합친 점수를 기록하여 0, 마이너스, 양수에 따라 이기는 사람이 정해짐. DP
# O(N) / O(N)

# REMIND : 겁나 어려웡... 하나의 점수로 합치기 위해 dp를 빼가면서 계산하는 방법이 핵심인듯.
# 두개가 나오면 애매함..

class Solution:
    # Bottom-up DP — Time O(N), Space O(N)
    def stoneGameIII(self, stoneValue: List[int]) -> str:
        N = len(stoneValue)
        # dp[i] = i부터 시작할 때 현재 플레이어가 얻을 수 있는 최대 점수 차이
        dp = [0] * (N + 1)
        for i in range(N - 1, -1, -1):
            dp[i] = float('-inf')
            stone_score = 0
            for j in range(i, min(i + 3, N)):
                stone_score += stoneValue[j]
                dp[i] = max(dp[i], stone_score - dp[j + 1])

        if dp[0] > 0:
            return "Alice"
        if dp[0] < 0:
            return "Bob"
        return "Tie"

    # DFS + Memoization — Time O(N), Space O(N)
    # N이 크면 Python 재귀 깊이 제한에 걸릴 수 있음.
    def stoneGameIII(self, stoneValue: List[int]) -> str:
        N = len(stoneValue)

        @lru_cache(maxsize=None)
        def dfs(i: int) -> int:
            if i == N:
                return 0

            max_diff = float('-inf')
            stone_score = 0
            for j in range(i, min(i + 3, N)):
                stone_score += stoneValue[j]
                # 다음 턴은 상대방 관점이므로 상대방의 최대 점수 차이를 뺀다.
                max_diff = max(max_diff, stone_score - dfs(j + 1))
            return max_diff

        score_diff = dfs(0)
        if score_diff > 0:
            return "Alice"
        if score_diff < 0:
            return "Bob"
        return "Tie"

    # 기존 풀이
    def stoneGameIII(self, A: List[int]) -> str:
        N = len(A)
        dp = [0] * (N+1)
        for i in reversed(range(N)):
            dp[i] = max(sum(A[i:i+j+1])-dp[i+j+1] for j in (0,1,2) if i+j < N)
        return "Tie" if dp[0] == 0 else ("Alice" if dp[0] > 0 else "Bob")
            

    def stoneGameIII(self, A: List[int]) -> str:
        """
        답은 맞긴한데 시간 초과함.
        """
        N = len(A)
        
        @lru_cache(maxsize=None)
        def minmax(i: int, player: int) -> int:
            if i >= N:
                return 0
            if player == 0: #Alice
                return max(sum(A[i:i+x])+minmax(i+x, 1-player) for x in range(1, 4) if i+x <= N)
            else:
                return min(-sum(A[i:i+x])+minmax(i+x, 1-player) for x in range(1, 4) if i+x <= N)
        res = minmax(0, 0)
        return "Tie" if res == 0 else ("Alice" if res > 0 else "Bob")