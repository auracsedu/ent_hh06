"""
[도전] 문제 5. 구간 집합 (집합 연산자 |, &, -, <=, 그리고 "항상 지키는 약속")

정수 구간들을 모아 둔 집합 IntervalSet 을 작성하세요. 강의실 예약표, 지도에서 칠해진
칸, 다운로드가 끝난 바이트 범위처럼 "어디부터 어디까지" 를 여러 개 기억할 때 씁니다.

구간 [a, b) 는 a 이상 b 미만의 정수 a, a+1, ..., b-1 입니다. (range(a, b) 와 같습니다.)
IntervalSet 은 구간들을 리스트 intervals 에 (시작, 끝) 튜플로 둡니다. 이 리스트는
언제나 아래 약속을 지킵니다.

    (약속 1) 시작 순서로 정렬되어 있다.
    (약속 2) 모든 구간은 비어 있지 않다. (시작 < 끝)
    (약속 3) 어느 두 구간도 겹치거나 맞닿지 않는다.
             [1, 3) 과 [3, 5) 처럼 맞닿으면 [1, 5) 하나로 합쳐 둔다.

그래서 같은 정수들을 담은 IntervalSet 은 intervals 도 언제나 똑같습니다.

    IntervalSet()        빈 집합. intervals 는 []
    add(a, b)            [a, b) 의 정수를 모두 넣습니다. 겹치거나 맞닿는 구간은 합칩니다.
    remove(a, b)         [a, b) 의 정수를 모두 뺍니다. 구간 하나가 둘로 쪼개질 수 있습니다.
                         add 와 remove 모두 a == b 면 아무 일도 없고, a > b 면 ValueError.
    x in s               __contains__. 정수 x 가 들어 있으면 True
    len(s)               __len__. 들어 있는 정수의 개수 (구간 수가 아닙니다)
    for x in s           __iter__. 들어 있는 정수를 작은 것부터 하나씩
    s == t               intervals 가 같으면 True. IntervalSet 이 아니면 NotImplemented
    s | t                합집합      (모두 "새" IntervalSet 을 돌려주고
    s & t                교집합       s 와 t 는 바꾸지 않습니다.
    s - t                차집합       상대가 IntervalSet 이 아니면 NotImplemented)
    s <= t               부분집합이면 True
    repr(s)              "IntervalSet([(1, 5), (7, 9)])"
    str(s)               "[1, 5) ∪ [7, 9)"   빈 집합은 "∅"

예시
    s = IntervalSet()
    s.add(1, 3)
    s.add(5, 8)
    s.intervals              -> [(1, 3), (5, 8)]
    s.add(3, 5)                                     # 맞닿은 두 구간을 이어 붙임
    s.intervals              -> [(1, 8)]
    s.add(10, 12)
    s.remove(4, 6)                                  # [1, 8) 이 둘로 쪼개짐
    s.intervals              -> [(1, 4), (6, 8), (10, 12)]
    str(s)                   -> "[1, 4) ∪ [6, 8) ∪ [10, 12)"
    len(s)                   -> 7                   # 1 2 3 6 7 10 11
    list(s)                  -> [1, 2, 3, 6, 7, 10, 11]
    5 in s, 6 in s           -> False, True
    bool(IntervalSet())      -> False               # __len__ 이 0 이면 거짓

    a = IntervalSet(); a.add(0, 10)
    b = IntervalSet(); b.add(5, 15); b.add(20, 25)
    (a | b).intervals        -> [(0, 15), (20, 25)]
    (a & b).intervals        -> [(5, 10)]
    (a - b).intervals        -> [(0, 5)]
    (b - a).intervals        -> [(10, 15), (20, 25)]
    (a & b) <= a             -> True
    a <= b                   -> False

생각하는 법: 약속(불변식)
    클래스의 속성이 "언제나" 지키는 조건을 불변식(invariant)이라고 합니다. 이 문제에서는
    위의 세 약속입니다. 메서드마다 이렇게 생각하면 됩니다.

        메서드가 시작될 때 약속이 지켜져 있다고 믿고,
        메서드가 끝날 때 약속이 다시 지켜지도록 만든다.

    예를 들어 __contains__, __len__, __eq__ 는 약속 덕분에 아주 간단해집니다. 구간이
    겹치지 않으니 길이를 그냥 더하면 되고, 같은 정수들이면 intervals 가 똑같으니
    리스트끼리 == 하면 됩니다. 대신 add 와 remove 는 약속을 다시 세우는 일을 맡습니다.
    약속을 지키는 일은 intervals 를 바꾸는 두 메서드에만 맡기고, 나머지 메서드는 이
    둘을 불러서 씁니다. 예를 들어 합집합은 "s 를 복사한 뒤 t 의 구간을 하나씩 add" 입니다.

    |, &, -, <= 는 파이썬의 set 이 쓰는 기호와 같습니다. 각각 __or__, __and__,
    __sub__, __le__ 입니다.

힌트
    - add: 새 구간과 겹치거나 맞닿는 기존 구간은 모두 새 구간에 흡수시키고(시작은 더
      작은 쪽, 끝은 더 큰 쪽), 나머지는 그대로 둔 뒤 정렬합니다. 두 구간 [s, e) 와 [a, b)
      가 "떨어져 있다" 는 조건을 먼저 쓰면 쉽습니다.
    - remove: 기존 구간마다 [a, b) 에 걸리는 부분을 잘라 냅니다. 왼쪽 조각과 오른쪽 조각이
      남을 수 있습니다. 남은 조각이 비어 있지 않을 때만 넣습니다.
    - 교집합: 두 구간 [s1, e1) 과 [s2, e2) 의 겹치는 부분은 [max(s1, s2), min(e1, e2)) 입니다.
      a - (a - b) 로 계산해도 됩니다.
    - 부분집합: s - t 가 비어 있으면 s <= t 입니다.
    - __iter__ 는 구간마다 range 를 돌면 됩니다. yield 를 써도 됩니다.
    - 테스트는 모든 메서드가 끝난 뒤 세 약속이 지켜졌는지 확인합니다.
"""

from typing import List, Tuple


class IntervalSet:
    def __init__(self) -> None:
        raise NotImplementedError

    def add(self, a: int, b: int) -> None:
        raise NotImplementedError

    def remove(self, a: int, b: int) -> None:
        raise NotImplementedError

    def __contains__(self, x: int) -> bool:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    def __eq__(self, other) -> bool:
        raise NotImplementedError

    def __or__(self, other) -> "IntervalSet":
        raise NotImplementedError

    def __sub__(self, other) -> "IntervalSet":
        raise NotImplementedError

    def __and__(self, other) -> "IntervalSet":
        raise NotImplementedError

    def __le__(self, other) -> bool:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def __str__(self) -> str:
        raise NotImplementedError
