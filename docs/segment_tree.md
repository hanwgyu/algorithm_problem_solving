# Segment Tree

- Array가 주어질 때 특정 범위의 연속된 Subarray의 min값을 빠르게 구할 수 있음.
- 아이디어: 일종의 merge sort.
- range를 반씩 쪼개서 미리 2N-1 공간에 저장해놓고, 찾을 때도 반씩 쪼개가면서 찾음.

## Complexity
- Build: O(N) / O(N)
- Query: O(logN)
- Update: O(logN)

## 구현 방법
- 트리를 array로 구현
    - 자세한 링크: https://www.notion.so/Segment-Tree-f9b8cb797a6d4c7e95eaf02167bc586a?pvs=21
- Node라는 객체 생성해서 풀기
    - https://leetcode.com/problems/range-sum-query-mutable/discuss/75784/Python%3A-Well-commented-solution-using-Segment-Trees
- array인데 더 쉬운 구현
    - https://www.geeksforgeeks.org/segment-tree-efficient-implementation/

- **중요** Dynamic Segment Tree : build를 한번에 하지 않고, update 요청이 올때마다 노드를 구성함.
  - https://leetcode.com/problems/range-module/description/ 이 문제 보기

## 자세히

**Segment Tree**

https://www.youtube.com/watch?v=ZBHKZF5w4YU

- Array가 주어질때 특정 범위의 연속된 Subarray의 min값을 빠르게 구할수 있음. (O(logN))

Array로 구현.  O(N) 공간이 필요함.

### 트리 구조

- Array 원소들이 Tree의 Leaf가 되고, 위로 올라가면서 노드들은 Leaf들을 합친 특정 구역의 min값을 표현함.
- 반씩 나눠서 모든 원소를 Leaf로 설정함. 그 위로 올라가면서 연산 (min)값을 각 노드에 저장. 각 노드가 표현하는 범위는 Leaf에서부터 올라오면서 합치면 알 수 있다.

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/a2506dc9-aad8-457a-af16-8afa9a65ae6b/Untitled.png)

### **값 찾기 (특정 범위의 최솟값을 찾을때 )**

1. Totally Overlap : 트리 노드의 범위([1,4])가 찾고자하는 구역([1,5])에 완전히 속하면 **해당 노드의 값을 가지고** 리턴. 바로 올라가서 계산
2. Partially Overlap : 트리 노드의 범위([1,5])와 찾고자하는 구역([1,4])이 **일부가 겹치면 트리노드의 왼쪽, 오른쪽 자식을 모두 내려가서** 다시 찾음
3. No Overlap : 현재 노드의 값으로는 도움이 안됨. float('inf') 리턴하고 위로 올라감.

각 구역에서 min값을 계산하면서 올라와서 최종적으로 Root에서 min값을 계산.

postorder로 돌고, min 값을 계산함.

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/b38c114c-7075-489f-a678-ec089d55e349/Untitled.png)

### 1. **생성할때**

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/64bd5c74-6a2c-4b70-82b4-b68660dbabda/Untitled.png)

- (N x 2 - 1) 개의 원소가 필요하고(N 을 1로 줄이는 것과 동일하기때문), Array로 구현한다.
- tree의 root부터 순차적으로 array에 저장하는 방식.
- Child, parent 의 위치 구하기
    - child : 2i+1, 2i+2 가 left, right child가 됨.
    - parent : (i-1)//2가 parent가 됨.
- postorder로 dfs를 돌면서 가장 leaf의 값부터 채운 후, 위로 올라오면서 min값을 계산해 저장해나아감.

```python
def build(low: int, high: int, pos: int):
    """
    low~high 까지가 array내 인덱스 범위를 표현함.
    pos 는 segtree 내 인덱스.
    low==high일때 해당 pos에 값을 저장.
    """
    if low == high:
        segtree[pos] = array[low]
        return
    mid = (low+high)//2
    build(low, mid, 2*pos+1)
    build(mid+1, high, 2*pos+2)
    segtree[pos] = min(segtree[2*pos+1], segtree[2*pos+2])

```

```python
N = len(array)
segtree = [0 for _ in range(4*N)]
build(0, N-1, 0)
```

### 2. 값 찾기 함수

```python
def find(low: int, high: int, pos: int, target_low: int, target_high: int) -> int:
    # total overlap (target 범위 (target_low~target_high)가 tree 원소의 범위(low~high)를 포함함. 그냥 그대로 쓰면됨.)
    if low <= target_low and target_high <= high:
        return segtree[pos]
    # No overlap (tree 원소의 범위와 target 범위가 완전히 어긋남. 그냥 무한대를 리턴.)
    elif target_high < low or high < target_low:
        return float('inf')
   # Partial overlap (일부 겹침. left, right child로 이동한 후 min을 리턴.)
    mid = (low+high) // 2
    return min(find(low, mid, 2*pos+1, target_low, target_high), find(mid+1, high, 2*pos+2, target_low, target_high))
```

```python
find(0, N-1, 0, target_low, target_high)
```

### 3. 업데이트

- array의 값이 업데이트 되면, 해당 index를 포함하는 모든 tree의 node도 업데이트 필요.
- 트리 생성과 동일하게 구현, 예외처리만 추가함.
- log(N)만큼 걸림.

```python
def update(self, index: int, val: int) -> None:
        self.nums[index] = val
        def updateInTree(low, high, pos, index):
            if index < low or high < index:
                return
            if low == high:
                self.segment_tree[pos] = self.nums[low]
                return 
            mid = (low+high) // 2
            updateInTree(low, mid, 2*pos+1, index)
            updateInTree(mid+1, high, 2*pos+2, index)
            self.segment_tree[pos] = self.segment_tree[2*pos+1] + self.segment_tree[2*pos+2]
        updateInTree()
```



---
## Lazy Propogation

느리게 갱신되는 세그먼트 트리(Segment Tree with Lazy Propagation)는 특정 구간 [left, right] 전체에 값을 더하거나 변경하는 작업을 O(\(\log \) N)에 처리하기 위한 기법입니다.
일반 세그먼트 트리로 구간 전체를 수정하려면 리프 노드까지 전부 내려가야 하므로 O(N)이 걸리지만, Lazy Propagation은 당장 필요하지 않은 업데이트를 lazy 배열에 미뤄두었다가 나중에 그 노드를 방문할 때만 자식에게 물려주는 방식을 사용합니다.



핵심 동작 원리

1. lazy 배열 추가: tree와 똑같은 크기(4 * N)의 lazy 배열을 만들어 각 노드에 밀린 업데이트 값을 저장합니다.
2. 전파(_push) 함수: 어떤 노드에 방문했을 때 lazy[node] != 0이면 다음 두 가지를 수행합니다.
  - 현재 노드의 tree[node]에 (구간 길이) * lazy[node]만큼 반영합니다.
  - 리프 노드가 아니라면 왼쪽/오른쪽 자식 노드의 lazy에 값을 넘겨주고, 자신의 lazy[node]는 0으로 초기화합니다.
3. 구간 업데이트(_update_range): 현재 노드의 구간이 업데이트하려는 범위에 완전히 포함되면, 더 이상 아래로 내려가지 않고 현재 노드에 값을 반영한 뒤 자식들에게 lazy만 남기고 즉시 종료합니다.

```py
class LazySegmentTree:
    def __init__(self, arr):
        self.n = len(arr)
        self.arr = arr
        self.tree = [0] * (4 * self.n)
        self.lazy = [0] * (4 * self.n)  # 밀린 업데이트를 저장할 배열
        self._build(1, 0, self.n - 1)

    def _build(self, node, start, end):
        # postorder
        if start == end:
            self.tree[node] = self.arr[start]
            return
        mid = (start + end) // 2
        self._build(node * 2, start, mid)
        self._build(node * 2 + 1, mid + 1, end)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

    # 밀린 업데이트(lazy)를 현재 노드에 반영하고 자식에게 물려주는 함수
    def _push(self, node, start, end):
        if self.lazy[node] != 0:
            # 1. 현재 노드의 구간 길이만큼 값 반영
            self.tree[node] += (end - start + 1) * self.lazy[node]
            
            # 2. 리프 노드가 아니면 자식 노드의 lazy로 전파
            if start != end:
                self.lazy[node * 2] += self.lazy[node]
                self.lazy[node * 2 + 1] += self.lazy[node]
                
            # 3. 현재 노드의 lazy 초기화
            self.lazy[node] = 0

    # 구간 업데이트: [left, right] 구간의 모든 원소에 val을 더함 -> O(log N)
    def update_range(self, left, right, val):
        self._update_range(1, 0, self.n - 1, left, right, val)

    def _update_range(self, node, start, end, left, right, val):
        # 방문한 노드에 밀린 작업이 있다면 먼저 처리
        self._push(node, start, end)

        # 범위를 완전히 벗어난 경우
        if right < start or end < left:
            return

        # 범위에 완전히 포함되는 경우: 여기서 멈추고 lazy만 남김!
        if left <= start and end <= right:
            self.tree[node] += (end - start + 1) * val
            if start != end:
                self.lazy[node * 2] += val
                self.lazy[node * 2 + 1] += val
            return

        mid = (start + end) // 2
        self._update_range(node * 2, start, mid, left, right, val)
        self._update_range(node * 2 + 1, mid + 1, end, left, right, val)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

    # 구간 합 조회: [left, right] 구간의 합 반환 -> O(log N)
    def query(self, left, right):
        return self._query(1, 0, self.n - 1, left, right)

    def _query(self, node, start, end, left, right):
        # 조회할 때도 밀린 작업이 있다면 먼저 처리해야 정확한 값이 나옴
        self._push(node, start, end)

        if right < start or end < left:
            return 0
        if left <= start and end <= right:
            return self.tree[node]

        mid = (start + end) // 2
        return (self._query(node * 2, start, mid, left, right) +
                self._query(node * 2 + 1, mid + 1, end, left, right))

# 사용 예시
arr = [1, 2, 3, 4, 5]
seg = LazySegmentTree(arr)

print(seg.query(0, 4))      # 전체 합: 15
seg.update_range(1, 3, 10)  # 인덱스 1~3([2, 3, 4])에 각각 10씩 더함 -> [1, 12, 13, 14, 5]
print(seg.query(0, 4))      # 전체 합: 45
print(seg.query(2, 4))      # 13 + 14 + 5 = 32

```
