# Segment Tree

## 기본 아이디어

길이 N인 배열에서 연속된 부분 구간의 최솟값을 반복해서 찾는다고 하자. 매번 그 구간을 훑으면 한 번에 최대 O(N)이 걸린다. Segment Tree는 자주 쓰이는 구간의 최솟값을 미리 계산해 두고, 조회할 때 필요한 구간의 결과만 합쳐 O(log N)에 답한다.

Merge Sort처럼 구간을 반씩 나누어 원소 하나까지 내려간다. 다시 올라올 때 왼쪽과 오른쪽 결과를 `min`으로 합치고 **각 구간의 결과를 트리에 남겨 다음 조회에서 재사용**한다.

### 트리 구조

구간을 반씩 나누고 각 노드에 구간 합, 최솟값, 최댓값 등을 저장한다. 아래 구현은 모두 Python `dict`를 사용한다.

- 구간은 오른쪽 끝을 제외한 `[start, end)`로 통일한다. 예를 들어 `[2, 5)`는 인덱스 2, 3, 4를 포함한다.
- 루트는 `1`, 왼쪽과 오른쪽 자식은 `2 * idx`, `2 * idx + 1`이다. 부모는 `idx // 2`다.
- `mid = (start + end) // 2`로 나누면 두 자식의 범위는 `[start, mid)`, `[mid, end)`다.

여기서 `idx`는 트리 노드의 번호이고, `start`와 `end`는 원본 데이터에서 그 노드가 담당하는 범위다. 예를 들어 루트가 `[0, 4)`이면 `tree[2]`는 원본 인덱스 0과 1을 합친 결과다.

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/a2506dc9-aad8-457a-af16-8afa9a65ae6b/Untitled.png)

## Complexity

| 구현 | 초기화 | 업데이트 | 조회 | 공간 |
| --- | --- | --- | --- | --- |
| 초기값이 주어진 구간 최솟값 트리 | O(N) | O(log N) | O(log N) | O(N) |
| 초기값이 모두 같은 동적 트리 + Lazy Propagation | O(1) | O(log N) | O(log N) | O(min(N, 1 + Q log N)) |

N은 전체 구간 길이, Q는 연산 횟수다. 시간은 딕셔너리 접근이 평균 O(1)일 때 기준이다. 첫 번째 구현은 모든 노드를 만들고, 두 번째 구현은 필요한 노드만 만든다.

## 구현 방법

- **딕셔너리로 전체 트리 생성** — 초기값이 주어지면 DFS로 모든 구간의 결과를 계산하고 노드 번호를 키로 저장한다.
- **Dynamic Segment Tree** — [Range Module](https://leetcode.com/problems/range-module/description/)처럼 좌표 범위가 크고 초기 상태가 같으면 전체 트리를 미리 만들 필요가 없다. 필요한 노드만 저장하고 나머지는 기본값으로 해석한다.
- 노드 번호 대신 왼쪽과 오른쪽 자식을 직접 참조하는 [Node 객체 구현](https://leetcode.com/problems/range-sum-query-mutable/discuss/75784/Python%3A-Well-commented-solution-using-Segment-Trees)도 가능하다.

## 1. Point Set + Range Min

### 생성하기 (Build)

초기값이 주어지면 리프에 각 값을 저장하고, 부모에 두 자식의 최솟값을 저장한다. 한 값을 바꿀 때는 그 위치를 포함하는 경로만 다시 계산한다.

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/64bd5c74-6a2c-4b70-82b4-b68660dbabda/Untitled.png)

예를 들어 `values = [5, 2, 7, 4]`이면 다음 순서로 만든다.

1. 루트 `[0, 4)`에서 시작해 구간을 반씩 나눈다. `end - start == 1`이면 리프이므로 `tree[idx] = values[start]`를 저장한다.
2. 왼쪽 구간 `[0, 2)`에는 `min(5, 2) = 2`, 오른쪽 구간 `[2, 4)`에는 `min(7, 4) = 4`를 저장한다.
3. 루트에는 `min(2, 4) = 2`를 저장한다. 두 자식을 처리한 뒤 부모를 계산하는 순서가 **후위 순회(Postorder DFS)**다.

리프 N개와 내부 노드 N−1개를 합치면 총 **2N−1개**다. 각 노드를 한 번씩 방문하므로 생성 시간과 공간은 모두 O(N)이다. 딕셔너리에는 실제 노드 번호만 저장하므로 번호 사이에 빈칸이 있어도 된다.

### 값 찾기 (Range Min Query)

조회 구간을 `[left, right)`, 현재 노드의 구간을 `[start, end)`라고 하자. **조회 구간이 현재 노드 전체를 포함할 때** 저장된 값을 그대로 쓸 수 있다. 반대로 현재 노드가 조회 구간보다 넓으면 범위 밖의 값이 최솟값일 수 있으므로 더 내려가야 한다.

| 조회 구간과 현재 노드의 관계 | 처리 |
| --- | --- |
| 겹치지 않음 | `min` 결과에 영향을 주지 않는 `inf` 반환 |
| 조회 구간이 현재 노드를 완전히 포함 | `tree[idx]` 반환 |
| 일부만 겹침 | 양쪽 자식의 조회 결과 중 작은 값 반환 |

![Untitled](https://s3-us-west-2.amazonaws.com/secure.notion-static.com/b38c114c-7075-489f-a678-ec089d55e349/Untitled.png)

예를 들어 위 트리에서 `query(1, 4)`를 실행하면 다음과 같다.

1. **Partial overlap** — 루트 `[0, 4)`와 왼쪽 자식 `[0, 2)`는 일부만 겹치므로 각각 두 자식을 조회한다.
2. **No overlap** — `[0, 1)`은 제외한다. `right <= start or end <= left`이면 `inf`를 반환한다.
3. **Full overlap** — `[1, 2)`와 `[2, 4)`는 `left <= start and end <= right`를 만족하므로 각각 2와 4를 바로 반환한다. 특히 `[2, 4)`의 두 리프는 방문하지 않는다.

재귀에서 돌아오면서 `min(min(inf, 2), 4) = 2`를 계산한다. 각 깊이에서 조회 구간의 양쪽 경계에 걸친 노드만 더 탐색하므로 O(log N)이 걸린다.

### 값 하나 변경하기 (Point Set)

`update(1, 8)`은 원본 인덱스 1의 값을 2에서 8로 바꾼다.

1. 루트에서 `pos < mid`이면 왼쪽, 그 외에는 오른쪽으로 내려간다.
2. 리프 `[1, 2)`의 값을 8로 덮어쓴다.
3. 올라오면서 `[0, 2)`는 `min(5, 8) = 5`, 루트는 `min(5, 4) = 4`로 갱신한다.

오른쪽 구간 `[2, 4)`에는 변경된 인덱스가 없으므로 저장된 4를 재사용한다. 리프에서 루트까지 한 경로만 갱신하므로 O(log N)이 걸린다.

### 전체 코드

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
        # No overlap — 결과에 영향을 주지 않는 항등값 반환
        if right <= start or end <= left:
            return inf

        # Full overlap — 조회 범위가 현재 구간 전체를 포함하므로 저장된 값 반환
        if left <= start and end <= right:
            return self.tree[idx]

        # Partial overlap — 두 자식의 조회 결과를 결합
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

### [715. Range Module](https://leetcode.com/problems/range-module/) 기본구현

```py
class SegmentTree:
    def __init__(self):
        self.tree = {}
        self.lazy = {}

    def update(self, query_start, query_end, val):
        self._update(query_start, query_end, 1, 10**9, 1, val)

    def _update(self, query_start, query_end, root_start, root_end, idx, val):
        # no overlap
        if root_end <= query_start or query_end <= root_start:
            return
        # leaf node
        if root_end - root_start == 1:
            self.tree[idx] = val
            return

        # full overlap + half overlap
        # full overlap의 경우에도 child를 전부 업데이트해야함.

        mid = (root_start+root_end)//2
        self._update(query_start, query_end, root_start, mid, 2*idx, val)
        self._update(query_start, query_end, mid, root_end, 2*idx+1, val)
        self.tree[idx] = self.tree.get(2*idx, False) and self.tree.get(2*idx+1, False) 

    def query(self, query_start, query_end) -> bool:
        return self._query(query_start, query_end, 1, 10**9, 1)

    def _query(self, query_start, query_end, root_start, root_end, idx) -> bool:
        # no overlap
        if root_end <= query_start or query_end <= root_start:
            return True
        # fully overlap
        if query_start <= root_start and root_end <= query_end:
            return self.tree.get(idx, False)

        # partial overlap
        mid = (root_start+root_end)//2
        l = self._query(query_start, query_end, root_start, mid, 2*idx)
        r = self._query(query_start, query_end, mid, root_end, 2*idx+1)
        return l and r


class RangeModule:

    def __init__(self):
        self.tree = SegmentTree()

    def addRange(self, left, right):
        self.tree.update(left, right, True)

    def removeRange(self, left, right):
        self.tree.update(left, right, False)

    def queryRange(self, left, right):
        return self.tree.query(left, right)
```


## 2. Dynamic Segment Tree + Lazy Propagation

### 왜 갱신을 미룰까?

앞의 단일 위치 업데이트로 긴 구간을 하나씩 고치면 같은 부모를 여러 번 계산한다. 한 번의 순회로 처리해도 모든 리프를 바꾸면 최대 O(N)이 걸린다. 구간 합을 저장하는 경우 길이 8인 구간의 모든 값에 3을 더하면 합이 24만큼 증가한다는 사실을 자식에 내려가지 않고도 알 수 있다.

Lazy Propagation은 **현재 노드의 결과를 즉시 갱신하고, 자식에게 전달하는 작업만 미룬다.** 나중에 구간 일부를 조회하거나 수정할 때 밀린 연산을 전달한다. 이렇게 하면 구간 업데이트도 O(log N)에 처리할 수 있다.

### [715. Range Module](https://leetcode.com/problems/range-module/) — Range Set + AND

- `tree[idx]`는 구간 전체가 등록되어야 `True`다. 미생성 구간은 `False`, 조회 범위 밖은 AND 결과에 영향을 주지 않는 `True`를 반환한다.
- **Full overlap**에서 업데이트하면 `tree`와 `lazy`를 등록(`True`) 또는 삭제(`False`)로 덮어쓴다. 조회는 `tree`만 읽는다.
- **Partial overlap**이면 자식에게 기존 `lazy`를 전달한다. 업데이트 후에는 두 자식의 AND로 부모를 갱신한다.

```python
class SegmentTree:
    def __init__(self):
        self.tree = {}
        self.lazy = {}

    def update(self, query_start, query_end, val):
        self._update(query_start, query_end, 1, 10**9, 1, val)

    def _update(self, query_start, query_end, root_start, root_end, idx, val):
        # no overlap
        if root_end <= query_start or query_end <= root_start:
            return

        # fully overlap
        if query_start <= root_start and root_end <= query_end:
            self.tree[idx] = val
            self.lazy[idx] = val
            return

        # half overlap
        self._push_down(idx)
        mid = (root_start+root_end)//2
        self._update(query_start, query_end, root_start, mid, 2*idx, val)
        self._update(query_start, query_end, mid, root_end, 2*idx+1, val)
        self.tree[idx] = self.tree.get(2*idx, False) and self.tree.get(2*idx+1, False) 

    def query(self, query_start, query_end) -> bool:
        return self._query(query_start, query_end, 1, 10**9, 1)

    def _query(self, query_start, query_end, root_start, root_end, idx) -> bool:
        # no overlap
        if root_end <= query_start or query_end <= root_start:
            return True
        # fully overlap
        if query_start <= root_start and root_end <= query_end:
            return self.tree.get(idx, False)

        # partial overlap
        self._push_down(idx)
        mid = (root_start+root_end)//2
        l = self._query(query_start, query_end, root_start, mid, 2*idx)
        r = self._query(query_start, query_end, mid, root_end, 2*idx+1)
        return l and r

    def _push_down(self, idx):
        # root_start - root end의 바로 아래 자식에게 propagate
        if idx not in self.lazy:
            return

        val = self.lazy[idx]
        self.lazy[2*idx] = self.lazy[2*idx+1] = val
        self.tree[2*idx] = self.tree[2*idx+1] = val
        del self.lazy[idx]

class RangeModule:

    def __init__(self):
        self.tree = SegmentTree()

    def addRange(self, left, right):
        self.tree.update(left, right, True)

    def removeRange(self, left, right):
        self.tree.update(left, right, False)

    def queryRange(self, left, right):
        return self.tree.query(left, right)
```

## 3. Lazy Propagation 단계별 예제

여기서는 **Range Add + Range Sum**으로 전파 과정을 살펴본다. 위 Range Module은 등록 상태를 덮어쓰고, 아래 예제는 증가량을 누적한다. 아래 코드 조각은 각 단계의 상태를 보여 주는 예시다. 그림의 첫 숫자는 딕셔너리의 키인 `idx`다. **tree는 구간 합이고, lazy는 자식에게 전달할 원소당 증가량**이다. 그림에서 lazy를 생략한 노드는 전달할 값이 없다.

| 현재 노드와 요청 구간의 관계 | Update | Query |
| --- | --- | --- |
| No overlap | 그대로 종료 | 합의 항등값 0 반환 |
| Full overlap | `_apply`로 현재 합과 lazy 갱신 후 종료 | 저장된 합을 바로 반환 |
| Partial overlap | Push Down → 자식 갱신 → Pull Up | Push Down → 자식 조회 → 결과 합산 |

### ① Full overlap — 루트에 증가량 누적

```python
st = SegmentTree(8)
st.update(0, 8, 3)
assert st.tree == {1: 24}
assert st.lazy == {1: 3}
```

`left <= start and end <= right`이므로 요청 범위가 루트 전체를 포함한다. `_apply`는 합에 `8 * 3 = 24`를 더하고, 나중에 자식에게 전달할 값으로 3을 기록한다. 자식은 아직 딕셔너리에 없다.

```mermaid
flowchart TD
    A["1 · [0, 8) · tree = 24 · lazy = 3"]
    A --> B["2 · [0, 4) · 미생성"]
    A --> C["3 · [4, 8) · 미생성"]
```

같은 구간에 다시 2를 더해도 자식에 내려갈 필요가 없다.

```python
st.update(0, 8, 2)
assert st.tree == {1: 40}  # 24 + 8 * 2
assert st.lazy == {1: 5}   # 3 + 2
```

이제 원소 8개는 모두 5다. 루트의 합 40에는 두 번의 갱신이 이미 포함되어 있다.

### ② Partial overlap — 자식에 내려가기 전 Push Down

이번에는 `st.update(0, 4, 2)`를 호출한다. 아래 ②~④는 이 **한 번의 호출** 안에서 일어나는 과정이다.

루트의 왼쪽 절반만 바뀌므로 먼저 `_push_down`으로 기존 증가량 5를 전달한다. `self.lazy.pop(1)`로 부모의 기록을 꺼내고 양쪽 자식에 각각 `_apply`를 호출한다.

```mermaid
flowchart TD
    A["1 · [0, 8) · tree = 40"]
    A --> B["2 · [0, 4) · tree = 20 · lazy = 5"]
    A --> C["3 · [4, 8) · tree = 20 · lazy = 5"]
```

**오른쪽도 갱신하는 이유는?** 기존의 5는 양쪽 모두에 적용된 값이다. 오른쪽에 전달하지 않고 부모의 기록을 지우면 나중에 오른쪽 합을 0으로 읽게 된다. 이번에 새로 더할 2만 왼쪽에 한정된다.

### ③ 자식에서 Full overlap과 No overlap 처리

- 왼쪽 `[0, 4)`는 Full overlap이다. 합은 `20 + 4 * 2 = 28`, lazy는 `5 + 2 = 7`이 된다. 손자에게는 아직 전달하지 않는다.
- 오른쪽 `[4, 8)`는 No overlap이다. `right <= start`가 성립하므로 합 20과 lazy 5를 그대로 둔다.

```mermaid
flowchart TD
    A["1 · [0, 8) · tree = 40 (재계산 전)"]
    A --> B["2 · [0, 4) · tree = 28 · lazy = 7"]
    A --> C["3 · [4, 8) · tree = 20 · lazy = 5"]
```

### ④ Pull Up — 재귀에서 돌아오며 부모 합 갱신

두 자식의 합을 더해 루트를 `28 + 20 = 48`로 바꾼다. 자식들의 합에 각 증가량이 반영되어 있으므로 lazy를 다시 더하면 중복 계산된다.

```mermaid
flowchart TD
    A["1 · [0, 8) · tree = 48"]
    A --> B["2 · [0, 4) · tree = 28 · lazy = 7"]
    A --> C["3 · [4, 8) · tree = 20 · lazy = 5"]
```

```python
st.update(0, 4, 2)  # ②~④ 실행 후 [7, 7, 7, 7, 5, 5, 5, 5]
assert st.tree == {1: 48, 2: 28, 3: 20}
assert st.lazy == {2: 7, 3: 5}
```

### ⑤ Query — 언제 lazy를 전파할까?

**왼쪽 전체를 조회하면** 노드 2에서 Full overlap이 된다. 이미 합 28을 알고 있으므로 lazy 7은 그대로 둔다. 오른쪽은 겹치지 않아 0을 반환한다.

```python
assert st.query(0, 4) == 28
assert st.lazy == {2: 7, 3: 5}
```

**왼쪽의 절반만 조회하면** 노드 2에서 Partial overlap이 된다. 이때 `_push_down`이 lazy 7을 두 손자에게 전달한다. 각 손자의 구간 길이가 2이므로 합은 각각 14다.

```mermaid
flowchart TD
    A["1 · [0, 8) · tree = 48"]
    A --> B["2 · [0, 4) · tree = 28"]
    A --> C["3 · [4, 8) · tree = 20 · lazy = 5"]
    B --> D["4 · [0, 2) · tree = 14 · lazy = 7"]
    B --> E["5 · [2, 4) · tree = 14 · lazy = 7"]
```

```python
assert st.query(0, 2) == 14
assert st.tree == {1: 48, 2: 28, 3: 20, 4: 14, 5: 14}
assert st.lazy == {3: 5, 4: 7, 5: 7}
```

조회 결과에는 노드 4의 합 14만 포함된다. **조회 중에도 딕셔너리의 내용은 바뀔 수 있다.** 기존 증가량을 아래로 옮겼을 뿐 각 원소의 값은 그대로이므로 부모 합을 다시 계산할 필요는 없다.

## 참고 자료

- https://www.notion.so/Segment-Tree-f9b8cb797a6d4c7e95eaf02167bc586a?pvs=21
- https://leetcode.com/problems/range-sum-query-mutable/discuss/75784/Python%3A-Well-commented-solution-using-Segment-Trees
- https://www.geeksforgeeks.org/segment-tree-efficient-implementation/
- https://www.youtube.com/watch?v=ZBHKZF5w4YU
