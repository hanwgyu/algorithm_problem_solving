# 719. Find K-th Smallest Pair Distance
# https://leetcode.com/problems/find-k-th-smallest-pair-distance/


class Solution:
    def smallestDistancePair(self, nums: list[int], k: int) -> int:
        """
        Initial approach: keep the k smallest distances in a max-heap.
        Time O(N^2 log(k + 1)), space O(k).

        Sort, then binary search for the smallest D with at least k pairs
        whose distance is at most D. Both pointers move only forward.
        Time O(N log N + N log(10**6 + 1)), space O(N) for Python sorting.
        """
        N = len(nums)

        def check(val: int) -> int:
            """Count pairs with distance at most val."""
            lt, cnt = 0, 0
            for rt in range(N):
                while nums[rt] - nums[lt] > val:
                    lt += 1
                # Every index in [lt, rt) forms a valid pair with rt.
                cnt += rt - lt
            return cnt

        nums.sort()

        res = 0
        l, r = 0, 10**6
        while l <= r:
            m = (l + r) // 2
            if check(m) < k:
                l = m + 1
            else:
                res = m
                r = m - 1
        return res
