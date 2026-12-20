from functools import lru_cache
from math import isqrt


class Solution:
    def winnerSquareGame(self, n: int) -> bool:
        """Bottom-up DP. Time O(n sqrt(n)), space O(n)."""
        # dp[i]는 돌이 i개 남았을 때 현재 차례인 사람이 이길 수 있는지 나타낸다.
        dp = [False] * (n + 1)  # 돌이 0개면 움직일 수 없어 패배한다.
        squares = [i * i for i in range(1, isqrt(n) + 1)]

        for i in range(1, n + 1):
            for s in squares:
                if s > i:
                    break
                # 상대에게 패배 상태를 넘기는 수가 하나라도 있으면 이긴다.
                if not dp[i - s]:
                    dp[i] = True
                    break
        return dp[n]

    def winnerSquareGameTopDown(self, n: int) -> bool:
        """Top-down DP. 큰 입력에서는 재귀 깊이 제한에 주의한다."""
        @lru_cache(maxsize=None)
        def win(remaining: int) -> bool:
            if remaining == 0:
                return False
            return not all(
                win(remaining - j * j)
                for j in range(isqrt(remaining), 0, -1)
            )

        return win(n)
