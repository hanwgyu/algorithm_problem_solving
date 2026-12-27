# 480. Sliding Window Median
# https://leetcode.com/problems/sliding-window-median/

import heapq
from collections import defaultdict


class MedianHeap:
    def __init__(self, k: int):
        self.min_heap, self.max_heap = [], []
        self.delayed = defaultdict(int)  # Pending deletions keyed by original value
        self.min_cnt, self.max_cnt = 0, 0  # Valid elements only
        self.k = k

    def _push(self, heap, n):
        if heap is self.max_heap:
            heapq.heappush(heap, -n)
            self.max_cnt += 1
        else:
            heapq.heappush(heap, n)
            self.min_cnt += 1

    def _prune(self, heap):
        sign = -1 if heap is self.max_heap else 1

        while heap and self.delayed[sign * heap[0]]:
            n = sign * heapq.heappop(heap)
            self.delayed[n] -= 1

            if self.delayed[n] == 0:
                del self.delayed[n]

    def _delete(self, heap, n):
        self.delayed[n] += 1

        if heap is self.max_heap:
            self.max_cnt -= 1
        else:
            self.min_cnt -= 1

        self._prune(heap)

    def _rebalance(self):
        if self.min_cnt > self.max_cnt + 1:
            n = heapq.heappop(self.min_heap)
            self.min_cnt -= 1
            self._push(self.max_heap, n)
            self._prune(self.min_heap)

        elif self.max_cnt > self.min_cnt:
            n = -heapq.heappop(self.max_heap)
            self.max_cnt -= 1
            self._push(self.min_heap, n)
            self._prune(self.max_heap)

    def insert(self, n):
        if not self.min_heap or n >= self.min_heap[0]:
            self._push(self.min_heap, n)
        else:
            self._push(self.max_heap, n)

        self._rebalance()

    def delete(self, n):
        if n >= self.min_heap[0]:
            self._delete(self.min_heap, n)
        else:
            self._delete(self.max_heap, n)

        self._rebalance()

    def median(self):
        if self.k % 2 == 0:
            return (-self.max_heap[0] + self.min_heap[0]) / 2
        else:
            return self.min_heap[0]


class Solution:
    def medianSlidingWindow(self, nums: list[int], k: int) -> list[float]:
        """
        Two heaps + lazy deletion.
        The max heap holds the lower half and the min heap holds the upper half.
        For odd k, the min heap has one extra valid element.
        For even k, both heaps have the same number of valid elements.

        Worst case: O(N log N) time, O(N) space due to delayed deletions.
        """
        N = len(nums)
        h = MedianHeap(k)
        for i in range(k):
            h.insert(nums[i])
        res = [h.median()]

        for j in range(k, N):
            h.insert(nums[j])
            h.delete(nums[j - k])
            res.append(h.median())
        return res
