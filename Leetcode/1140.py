from functools import lru_cache
from typing import List

# alice 가 가지게되는 최대의 돌 갯수를 리턴.
# 내 현상황에서 모든 케이스를 고려해 계산
# Remind: lru_cache

class Solution:
    # 1. Score Difference + DFS — Time O(N^3), Space O(N^2)
    def stoneGameII(self, piles: List[int]) -> int:
        N = len(piles)

        @lru_cache(None)
        def dfs(i, m):
            """현재 플레이어가 얻을 수 있는 최대 점수 차이."""
            if i == N:
                return 0

            best = float('-inf')
            taken = 0
            for j in range(i, min(i + 2 * m, N)):
                taken += piles[j]
                x = j - i + 1
                best = max(best, taken - dfs(j + 1, max(m, x)))
            return best

        # Alice + Bob = total, Alice - Bob = dfs(0, 1)
        return (sum(piles) + dfs(0, 1)) // 2

    # 2. Suffix Sum + DFS — Time O(N^3), Space O(N^2)
    def stoneGameII(self, piles: List[int]) -> int:
        N = len(piles)
        suffix = [0] * (N + 1)
        for i in range(N - 1, -1, -1):
            suffix[i] = suffix[i + 1] + piles[i]

        @lru_cache(None)
        def dfs(i, m):
            """현재 플레이어가 남은 돌에서 얻을 수 있는 최대 점수."""
            if N - i <= 2 * m:
                return suffix[i]

            # 남은 돌의 총합에서 상대방이 가져갈 총점을 뺀다.
            best = 0
            for x in range(1, 2 * m + 1):
                best = max(best, suffix[i] - dfs(i + x, max(m, x)))
            return best

        return dfs(0, 1)

    # 기존 풀이
    def stoneGameII(self, A: List[int]) -> int:
        @lru_cache(maxsize=None)
        def minmax(i: int, m: int, player: int) -> int:
            """
                player : (0: Alice, 1: Bob)
            """
            N = len(A)
            if i >= N:
                return 0
            if player == 0:
                return max(sum(A[i:i+x])+minmax(i+x, max(m,x), 1-player) for x in range(1, 2*m+1) if i+x <= N)
            else:
                return min(minmax(i+x, max(m,x), 1-player) for x in range(1, 2*m+1) if i+x <= N)

        return minmax(0, 1, 0)