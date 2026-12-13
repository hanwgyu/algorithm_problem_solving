# Segment Tree

구간을 반씩 나누고 각 노드에 구간 합, 최솟값, 최댓값 등을 저장한다. 아래 구현은 모두 Python `dict`를 사용한다.

- 구간은 오른쪽 끝을 제외한 `[start, end)`로 통일한다. 예를 들어 `[2, 5)`는 인덱스 2, 3, 4를 포함한다.
- 루트는 `1`, 왼쪽과 오른쪽 자식은 `2 * idx`, `2 * idx + 1`이다. 부모는 `idx // 2`다.
- `mid = (start + end) // 2`로 나누면 두 자식의 범위는 `[start, mid)`, `[mid, end)`다.

| 구현 | 초기화 | 업데이트 | 조회 | 공간 |
| --- | --- | --- | --- | --- |
| 초기값이 주어진 구간 최솟값 트리 | O(N) | O(log N) | O(log N) | O(N) |
| 초기값이 모두 같은 동적 트리 + Lazy Propagation | O(1) | O(log N) | O(log N) | O(min(N, 1 + Q log N)) |

N은 전체 구간 길이, Q는 연산 횟수다. 시간은 딕셔너리 접근이 평균 O(1)일 때 기준이다. 첫 번째 구현은 모든 노드를 만들고, 두 번째 구현은 필요한 노드만 만든다.

## 1. Point Set + Range Min

초기값이 주어지면 리프에 각 값을 저장하고, 부모에 두 자식의 최솟값을 저장한다. 한 값을 바꿀 때는 그 위치를 포함하는 경로만 다시 계산한다.

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/a2506dc9-aad8-457a-af16-8afa9a65ae6b/Untitled.png)

| 조회 구간과 현재 노드의 관계 | 처리 |
| --- | --- |
| 겹치지 않음 | `min` 결과에 영향을 주지 않는 `inf` 반환 |
| 조회 구간이 현재 노드를 완전히 포함 | `tree[idx]` 반환 |
| 일부만 겹침 | 양쪽 자식의 조회 결과 중 작은 값 반환 |

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/b38c114c-7075-489f-a678-ec089d55e349/Untitled.png)

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/64bd5c74-6a2c-4b70-82b4-b68660dbabda/Untitled.png)

```python
from math import inf


class MinSegmentTree:
    def __init__(self, values):
        if not values:
            raise ValueError("values must be nonempty")
        self.n = len(values)
        self.tree = {}
        self._build(1, 0, self.n, values)

    def _build(self, idx, start, end, values):
        if end - start == 1:
            self.tree[idx] = values[start]
            return

        mid = (start + end) // 2
        self._build(2 * idx, start, mid, values)
        self._build(2 * idx + 1, mid, end, values)
        self._pull(idx)

    def _pull(self, idx):
        self.tree[idx] = min(self.tree[2 * idx], self.tree[2 * idx + 1])

    def update(self, pos, val):
        if not 0 <= pos < self.n:
            raise IndexError(pos)
        self._update(1, 0, self.n, pos, val)

    def _update(self, idx, start, end, pos, val):
        if end - start == 1:
            self.tree[idx] = val
            return

        mid = (start + end) // 2
        if pos < mid:
            self._update(2 * idx, start, mid, pos, val)
        else:
            self._update(2 * idx + 1, mid, end, pos, val)
        self._pull(idx)

    def query(self, left, right):
        return self._query(1, 0, self.n, left, right)

    def _query(self, idx, start, end, left, right):
        if right <= start or end <= left:
            return inf
        if left <= start and end <= right:
            return self.tree[idx]

        mid = (start + end) // 2
        return min(
            self._query(2 * idx, start, mid, left, right),
            self._query(2 * idx + 1, mid, end, left, right),
        )


st = MinSegmentTree([5, 2, 7, 4])
assert st.query(1, 4) == 2
st.update(1, 8)
assert st.query(1, 4) == 4
```

## 2. Dynamic Segment Tree + Lazy Propagation

기본 템플릿은 **Range Add + Range Sum**이다. 길이 N인 구간 전체가 0으로 시작하므로 빈 딕셔너리 두 개로 시작할 수 있다.

- `tree[idx]`는 현재 구간의 합이다. 아직 생성되지 않은 노드는 `.get(idx, 0)`으로 읽는다.
- `lazy[idx]`는 현재 합에 이미 반영했지만 자식에게 아직 전달하지 않은 **원소당 증가량**이다.
- `_apply`는 구간 전체가 포함될 때 합을 갱신하고 자식에게 전달할 값을 기록한다.
- `_push_down`은 일부만 겹쳐 자식으로 내려가기 전에 부모의 기록을 꺼내 양쪽 자식에 적용한다. 조회 중에도 노드가 생길 수 있다.
- 업데이트 후에는 두 자식의 값을 합쳐 부모를 갱신한다. 조회 후에는 부모의 합이 그대로이므로 이 과정이 필요 없다.

예를 들어 `update(0, 8, 3)`을 호출하면 루트에만 `tree[1] = 24`, `lazy[1] = 3`이 저장된다. 이후 `query(0, 4)`를 호출하면 두 자식에 각각 합 12와 증가량 3을 기록하고 루트의 lazy를 지운다. 루트의 합은 24로 유지된다.

### 템플릿

문제에 따라 **①~⑤**만 바꾼다. 입력은 정수이고 `0 <= left <= right <= n`이라고 가정한다.

```python
from math import inf
from operator import add, and_


class SegmentTree:
    DEFAULT = 0       # ① 생성되지 않은 구간의 값 (등록 여부는 False)
    IDENTITY = 0      # ② 겹치지 않을 때 반환값 (Min: inf, Max: -inf, AND: True)
    merge = staticmethod(add)  # ③ 자식 결과 결합 (add, min, max, and_)

    def __init__(self, n):
        self.n = n
        self.tree = {}
        self.lazy = {}

    def update(self, left, right, val):
        if left < right:
            self._update(1, 0, self.n, left, right, val)

    def query(self, left, right):
        if left >= right:
            return self.IDENTITY
        return self._query(1, 0, self.n, left, right)

    def _value(self, idx):
        return self.tree.get(idx, self.DEFAULT)

    def _apply(self, idx, start, end, val):
        # ④ 현재 구간 갱신 (Add + Sum은 원소마다 val씩 더함)
        self.tree[idx] = self._value(idx) + (end - start) * val

        if end - start > 1:
            # ⑤ 미전파 연산 결합 (Add는 누적, Set은 val로 덮어쓰기)
            self.lazy[idx] = self.lazy.get(idx, 0) + val

    def _push_down(self, idx, start, end):
        if idx not in self.lazy:  # 0과 False도 유효한 Set 값
            return

        val = self.lazy.pop(idx)
        mid = (start + end) // 2
        self._apply(2 * idx, start, mid, val)
        self._apply(2 * idx + 1, mid, end, val)

    def _update(self, idx, start, end, left, right, val):
        if right <= start or end <= left:
            return
        if left <= start and end <= right:
            self._apply(idx, start, end, val)
            return

        self._push_down(idx, start, end)
        mid = (start + end) // 2
        self._update(2 * idx, start, mid, left, right, val)
        self._update(2 * idx + 1, mid, end, left, right, val)
        self.tree[idx] = self.merge(self._value(2 * idx), self._value(2 * idx + 1))

    def _query(self, idx, start, end, left, right):
        if right <= start or end <= left:
            return self.IDENTITY
        if left <= start and end <= right:
            return self._value(idx)

        self._push_down(idx, start, end)
        mid = (start + end) // 2
        return self.merge(
            self._query(2 * idx, start, mid, left, right),
            self._query(2 * idx + 1, mid, end, left, right),
        )


st = SegmentTree(8)
st.update(0, 4, 3)  # [3, 3, 3, 3, 0, 0, 0, 0]
st.update(2, 6, 2)  # [3, 3, 5, 5, 2, 2, 0, 0]
assert st.query(0, 8) == 20
assert st.query(2, 4) == 10
assert st.query(3, 6) == 9
```

### 문제별 변경해야 하는 부분

③은 `staticmethod(...)` 안의 함수다. ④와 ⑤는 각각 `self.tree[idx] =`, `self.lazy[idx] =` 오른쪽에 넣을 표현식이다.

| 연산 | ① DEFAULT | ② IDENTITY | ③ merge | ④ 현재 구간 갱신 | ⑤ lazy 갱신 |
| --- | --- | --- | --- | --- | --- |
| Add + Sum | `0` | `0` | `add` | `self._value(idx) + (end - start) * val` | `self.lazy.get(idx, 0) + val` |
| Add + Min | `0` | `inf` | `min` | `self._value(idx) + val` | `self.lazy.get(idx, 0) + val` |
| Add + Max | `0` | `-inf` | `max` | `self._value(idx) + val` | `self.lazy.get(idx, 0) + val` |
| Set + Sum | `0` | `0` | `add` | `(end - start) * val` | `val` |
| Set + AND | `False` | `True` | `and_` | `val` | `val` |

[Range Module](https://leetcode.com/problems/range-module/description/)은 마지막 행에 해당한다. 미등록 구간은 `False`지만 조회 범위 밖은 AND 결과에 영향을 주지 않도록 `True`를 반환한다.

## 참고 자료

- https://www.notion.so/Segment-Tree-f9b8cb797a6d4c7e95eaf02167bc586a?pvs=21
- https://leetcode.com/problems/range-sum-query-mutable/discuss/75784/Python%3A-Well-commented-solution-using-Segment-Trees
- https://www.geeksforgeeks.org/segment-tree-efficient-implementation/
- https://www.youtube.com/watch?v=ZBHKZF5w4YU
