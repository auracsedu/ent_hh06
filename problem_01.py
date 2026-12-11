"""
문제 1. 벡터 (출력, 비교, 컨테이너, 사칙연산을 한 클래스에)

수업 문제 4(분수)에서 만든 매직 메서드를, 원소가 여러 개인 객체에 모두 붙여 봅니다.
n차원 벡터를 나타내는 클래스 Vector 를 작성하세요.

    Vector(*components)  성분을 몇 개든 받습니다. Vector(1, 2, 3) 은 3차원 벡터.
                         성분은 튜플로 속성 components 에 둡니다.
                         성분이 하나도 없으면 ValueError.

(1) 출력
    repr(v)       "Vector(1, 2, 3)"      그대로 실행하면 같은 벡터가 되는 꼴
    str(v)        "(1, 2, 3)"            1차원이면 "(5)"  (튜플의 "(5,)" 가 아닙니다)

(2) 컨테이너처럼
    len(v)        차원(성분 수)
    v[i]          i 번째 성분. 음수 i 도 튜플처럼. 범위 밖이면 IndexError
    v[a:b]        슬라이스면 그 성분들로 만든 "새" Vector. 비면 ValueError (저절로 납니다)
    for x in v    성분을 하나씩.  그래서 x, y = Vector(3, 4) 같은 풀어 쓰기도 됩니다

(3) 비교와 참거짓
    v == w        other 가 Vector 면 성분이 모두 같을 때 True. 차원이 다르면 False.
                  Vector 가 아니면 NotImplemented
    bool(v)       성분이 하나라도 0이 아니면 True. 영벡터면 False

(4) 계산 (모두 "새" Vector 를 돌려주고 self, other 는 바꾸지 않습니다)
    v + w, v - w  성분끼리. 차원이 다르면 ValueError. other 가 Vector 가 아니면 NotImplemented
    -v            __neg__. 모든 성분의 부호를 바꾼 벡터
    v * k         k 가 int 나 float 이면 스칼라배 (새 Vector)
    v * w         w 가 Vector 면 내적 (그냥 수). 차원이 다르면 ValueError
    k * v         __rmul__. 스칼라배만 (Vector * Vector 는 왼쪽의 __mul__ 이 처리하니까)
                  그 밖의 타입이면 둘 다 NotImplemented
    abs(v)        __abs__. 길이 (float).  abs(Vector(3, 4)) -> 5.0

예시
    v = Vector(1, 2, 3)
    v.components             -> (1, 2, 3)
    repr(v), str(v)          -> "Vector(1, 2, 3)", "(1, 2, 3)"
    len(v), v[0], v[-1]      -> 3, 1, 3
    v[1:]                    -> Vector(2, 3)
    list(v)                  -> [1, 2, 3]
    x, y = Vector(3, 4)                       # x = 3, y = 4
    v == Vector(1, 2, 3)     -> True
    v == Vector(1, 2)        -> False
    v == (1, 2, 3)           -> False         # 튜플은 벡터가 아닙니다
    bool(Vector(0, 0))       -> False

    w = Vector(4, 5, 6)
    v + w                    -> Vector(5, 7, 9)
    w - v                    -> Vector(3, 3, 3)
    -v                       -> Vector(-1, -2, -3)
    v * 2                    -> Vector(2, 4, 6)
    2 * v                    -> Vector(2, 4, 6)
    v * 0.5                  -> Vector(0.5, 1.0, 1.5)
    v * w                    -> 32            # 1*4 + 2*5 + 3*6
    abs(Vector(3, 4))        -> 5.0
    v + Vector(1, 2)         -> ValueError
    v + 1                    -> TypeError
    Vector()                 -> ValueError

매직 메서드로 생각하는 법
    수업에서 본 것을 한 곳에 모은 문제입니다. 새로 나오는 것은 셋뿐입니다.
    - -v 는 v.__neg__(), abs(v) 는 v.__abs__() 입니다. 인자가 self 하나뿐인 연산입니다.
    - v[1:] 를 쓰면 __getitem__ 에 정수 대신 slice 객체가 들어옵니다.
      isinstance(i, slice) 로 갈라서, 튜플을 같은 slice 로 자르고 Vector 로 감싸면 됩니다.
    - v * w 처럼 같은 * 라도 other 의 타입에 따라 결과의 종류(벡터/수)가 달라집니다.

    __iter__ 를 만들면 list(v), sum(v), x, y = v, zip(v, w) 가 모두 됩니다. 나머지
    메서드 안에서도 for 나 zip 으로 성분을 꺼내 쓰면 코드가 짧아집니다.

힌트
    - 인자를 몇 개든 받는 것은 def __init__(self, *components) 입니다. components 는
      이미 튜플입니다.
    - repr 은 ", ".join(...) 으로 성분을 이어 붙이면 str 과 거의 같은 모양이 됩니다.
      repr(x) 로 이어 붙이면 실수도 정확히 나옵니다.
    - 새 벡터는 Vector(*리스트) 로 만듭니다. * 를 빠뜨리면 성분이 하나인 벡터가 됩니다.
    - 차원 검사는 계산 전에. "차원이 다르면 ValueError" 가 세 군데(+, -, 내적) 나오니
      작은 도우미 메서드를 만들어도 좋습니다.
    - 스칼라인지는 isinstance(k, (int, float)) 로 확인합니다.
"""

import math


class Vector:
    def __init__(self, *components) -> None:
        raise NotImplementedError

    # (1) 출력
    def __repr__(self) -> str:
        raise NotImplementedError

    def __str__(self) -> str:
        raise NotImplementedError

    # (2) 컨테이너처럼
    def __len__(self) -> int:
        raise NotImplementedError

    def __getitem__(self, i):
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    # (3) 비교와 참거짓
    def __eq__(self, other) -> bool:
        raise NotImplementedError

    def __bool__(self) -> bool:
        raise NotImplementedError

    # (4) 계산
    def __add__(self, other) -> "Vector":
        raise NotImplementedError

    def __sub__(self, other) -> "Vector":
        raise NotImplementedError

    def __neg__(self) -> "Vector":
        raise NotImplementedError

    def __mul__(self, other):
        raise NotImplementedError

    def __rmul__(self, other) -> "Vector":
        raise NotImplementedError

    def __abs__(self) -> float:
        raise NotImplementedError
