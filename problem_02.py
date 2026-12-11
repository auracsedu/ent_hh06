"""
문제 2. 행렬 (m[i, j], @ 행렬곱, ** 빠른 거듭제곱)

정수 행렬을 나타내는 클래스 Matrix 를 작성하세요.

    Matrix(rows)         행 리스트의 리스트. [[1, 2], [3, 4]] 는 2x2 행렬.
                         속성 rows 에 "깊은 복사" 해 둡니다(바깥 리스트도, 각 행도 새로).
                         행이 없거나, 빈 행이 있거나, 행 길이가 서로 다르면 ValueError.
    shape()              (행 수, 열 수) 튜플
    Matrix.identity(n)   n x n 단위행렬 (클래스 메서드)

    m[i, j]              __getitem__. i 행 j 열 원소. 키는 (i, j) 튜플로 들어옵니다.
    m[i, j] = x          __setitem__. 그 원소를 x 로 바꿉니다.
    m == n               rows 가 같으면 True. Matrix 가 아니면 NotImplemented.
    repr(m)              "Matrix([[1, 2], [3, 4]])"
    str(m)               행마다 한 줄. 모든 원소를 가장 긴 원소의 폭에 맞춰 오른쪽
                         정렬하고 칸 사이는 공백 하나.
                             Matrix([[1, 2], [3, 14]])   ->   " 1  2\\n 3 14"
                             Matrix([[-5, 0]])           ->   "-5  0"

    m + n                같은 크기끼리 원소별 합. 크기가 다르면 ValueError.
    m * k, k * m         정수 k 배.
    m @ n                __matmul__. 행렬곱. m 의 열 수와 n 의 행 수가 다르면 ValueError.
    m ** k               __pow__. 정사각행렬의 k 제곱 (k 는 0 이상의 정수). m ** 0 은
                         단위행렬. 정사각행렬이 아니거나 k 가 음수면 ValueError.
                         **k 가 10**18 처럼 커도 바로 끝나야 합니다.** (아래 설명)
    계산 결과는 모두 "새" Matrix 이고 self, other 는 바꾸지 않습니다. 계산 상대가 맞는
    타입이 아니면 NotImplemented 를 돌려줍니다.

그리고 함수 하나
    fibonacci(n)         피보나치 수 F(n). F(0) = 0, F(1) = 1, F(n) = F(n-1) + F(n-2).
                         Matrix([[1, 1], [1, 0]]) ** n 의 [0, 1] 원소가 F(n) 입니다.

예시
    m = Matrix([[1, 2], [3, 4]])
    m.shape()                -> (2, 2)
    m[1, 0]                  -> 3
    m[1, 0] = 30
    m                        -> Matrix([[1, 2], [30, 4]])
    Matrix.identity(2)       -> Matrix([[1, 0], [0, 1]])

    a = Matrix([[1, 2], [3, 4]])
    b = Matrix([[5, 6], [7, 8]])
    a + b                    -> Matrix([[6, 8], [10, 12]])
    3 * a                    -> Matrix([[3, 6], [9, 12]])
    a @ b                    -> Matrix([[19, 22], [43, 50]])
    Matrix([[1, 2, 3]]) @ Matrix([[1], [1], [1]])    -> Matrix([[6]])
    a ** 0                   -> Matrix([[1, 0], [0, 1]])
    a ** 3 == a @ a @ a      -> True
    Matrix([[1, 1], [0, 1]]) ** (10 ** 18)    -> Matrix([[1, 1000000000000000000], [0, 1]])
    fibonacci(10)            -> 55
    print(Matrix([[1, 2], [3, 14]]))
         1  2
         3 14

매직 메서드로 생각하는 법
    (1) m[1, 0] 이라고 쓰면 파이썬은 m.__getitem__((1, 0)) 을 부릅니다. 대괄호 안의
        쉼표가 튜플을 만들기 때문입니다. 그래서 i, j = key 로 풀어 쓰면 됩니다.
        m[1, 0] = 30 은 m.__setitem__((1, 0), 30) 입니다.
    (2) @ 는 행렬곱 전용 연산자입니다. a @ b 는 a.__matmul__(b). numpy 도 이 연산자를
        씁니다. * 는 이 문제에서 정수배에만 씁니다.
    (3) a ** k 는 a.__pow__(k) 입니다.

빠른 거듭제곱
    a ** k 를 "a 를 k 번 곱하기" 로 만들면 k = 10**18 에서 영원히 끝나지 않습니다.
    대신 이렇게 생각합니다.
        a**13 = a**8 @ a**4 @ a**1          (13 = 8 + 4 + 1, 이진수 1101)
    a, a**2, a**4, a**8, ... 은 직전 것을 제곱하면 나옵니다. k 를 2로 나눠 가며
        k 가 홀수면  결과에 지금의 a**(2의 거듭제곱) 을 곱하고
        a**(2의 거듭제곱) 은 제곱하고
        k 는 k // 2
    를 k 가 0 이 될 때까지 반복하면 곱셈은 약 2 * log2(k) 번, 10**18 이어도 120번
    정도입니다. 수 거듭제곱 pow(a, k) 도 파이썬 안에서 이렇게 계산합니다.

힌트
    - 깊은 복사는 [list(r) for r in rows] 한 줄입니다. 바깥만 복사하면 밖에서 원래
      리스트의 행을 바꿀 때 행렬도 같이 바뀝니다.
    - @ 의 결과 (i, j) 원소는 sum(a[i, t] * b[t, j] for t in ...) 입니다.
    - __pow__ 안에서 결과를 identity 로 시작하고 @ 를 쓰면 됩니다. 이미 만든 메서드를
      쓰세요.
    - str 의 폭: 모든 원소를 str 로 바꿔 가장 긴 길이를 구하고 str.rjust(폭) 으로 맞춥니다.
"""

from typing import List, Tuple


class Matrix:
    def __init__(self, rows: List[List[int]]) -> None:
        raise NotImplementedError

    def shape(self) -> Tuple[int, int]:
        raise NotImplementedError

    @classmethod
    def identity(cls, n: int) -> "Matrix":
        raise NotImplementedError

    def __getitem__(self, key):
        raise NotImplementedError

    def __setitem__(self, key, value) -> None:
        raise NotImplementedError

    def __eq__(self, other) -> bool:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def __str__(self) -> str:
        raise NotImplementedError

    def __add__(self, other) -> "Matrix":
        raise NotImplementedError

    def __mul__(self, other) -> "Matrix":
        raise NotImplementedError

    def __rmul__(self, other) -> "Matrix":
        raise NotImplementedError

    def __matmul__(self, other) -> "Matrix":
        raise NotImplementedError

    def __pow__(self, k) -> "Matrix":
        raise NotImplementedError


def fibonacci(n: int) -> int:
    raise NotImplementedError
