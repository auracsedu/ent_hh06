import pytest

from problem_02 import Matrix, fibonacci


def rows(m):
    assert isinstance(m, Matrix), f"결과가 Matrix 가 아닙니다: {m!r}"
    return m.rows


# ---- 만들기 ----


def test_rows와_shape():
    m = Matrix([[1, 2, 3], [4, 5, 6]])
    assert m.rows == [[1, 2, 3], [4, 5, 6]]
    assert m.shape() == (2, 3)


def test_깊은_복사():
    src = [[1, 2], [3, 4]]
    m = Matrix(src)
    src[0][0] = 99
    src.append([5, 6])
    assert m.rows == [[1, 2], [3, 4]], "각 행까지 새로 복사해야 원래 리스트를 바꿔도 행렬이 안 바뀝니다"


@pytest.mark.parametrize("bad", [[], [[]], [[1, 2], [3]], [[1], [2, 3]]])
def test_잘못된_모양은_ValueError(bad):
    with pytest.raises(ValueError):
        Matrix(bad)


def test_단위행렬():
    assert rows(Matrix.identity(1)) == [[1]]
    assert rows(Matrix.identity(3)) == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


# ---- 원소 읽고 쓰기 ----


def test_원소_읽기():
    m = Matrix([[1, 2], [3, 4]])
    assert (m[0, 0], m[0, 1], m[1, 0], m[1, 1]) == (1, 2, 3, 4)
    assert m[-1, -1] == 4


def test_원소_쓰기():
    m = Matrix([[1, 2], [3, 4]])
    m[1, 0] = 30
    assert m.rows == [[1, 2], [30, 4]]
    assert m[1, 0] == 30


def test_범위_밖():
    m = Matrix([[1, 2], [3, 4]])
    with pytest.raises(IndexError):
        m[2, 0]


# ---- 비교와 출력 ----


def test_같은지():
    a = Matrix([[1, 2], [3, 4]])
    assert (a == Matrix([[1, 2], [3, 4]])) is True
    assert (a == Matrix([[1, 2], [3, 5]])) is False
    assert (a == Matrix([[1, 2]])) is False
    assert (a == [[1, 2], [3, 4]]) is False
    assert a.__eq__([[1, 2], [3, 4]]) is NotImplemented


def test_repr():
    assert repr(Matrix([[1, 2], [3, 4]])) == "Matrix([[1, 2], [3, 4]])"
    assert repr(Matrix([[7]])) == "Matrix([[7]])"


@pytest.mark.parametrize(
    "rs, s",
    [([[1, 2], [3, 14]], " 1  2\n 3 14"), ([[-5, 0]], "-5  0"), ([[7]], "7"),
     ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], "1 0 0\n0 1 0\n0 0 1"), ([[100], [2]], "100\n  2")],
)
def test_str(rs, s):
    assert str(Matrix(rs)) == s, f"str 결과\n{str(Matrix(rs))}\n기대값\n{s}"


# ---- 계산 ----


def test_더하기():
    a, b = Matrix([[1, 2], [3, 4]]), Matrix([[5, 6], [7, 8]])
    assert rows(a + b) == [[6, 8], [10, 12]]
    with pytest.raises(ValueError):
        a + Matrix([[1, 2]])


def test_정수배():
    a = Matrix([[1, 2], [3, 4]])
    assert rows(a * 3) == [[3, 6], [9, 12]]
    assert rows(3 * a) == [[3, 6], [9, 12]]


def test_행렬곱():
    a, b = Matrix([[1, 2], [3, 4]]), Matrix([[5, 6], [7, 8]])
    assert rows(a @ b) == [[19, 22], [43, 50]]
    assert rows(b @ a) == [[23, 34], [31, 46]], "행렬곱은 순서를 바꾸면 결과가 다릅니다"
    assert rows(Matrix([[1, 2, 3]]) @ Matrix([[1], [1], [1]])) == [[6]]
    assert rows(Matrix([[1], [2]]) @ Matrix([[3, 4]])) == [[3, 4], [6, 8]]
    assert rows(Matrix([[1, 2, 3], [4, 5, 6]]) @ Matrix.identity(3)) == [[1, 2, 3], [4, 5, 6]]


def test_곱할_수_없는_크기():
    with pytest.raises(ValueError):
        Matrix([[1, 2]]) @ Matrix([[1, 2]])


def test_원래_행렬은_그대로():
    a, b = Matrix([[1, 2], [3, 4]]), Matrix([[5, 6], [7, 8]])
    a + b
    a * 2
    2 * a
    a @ b
    a ** 3
    assert a.rows == [[1, 2], [3, 4]] and b.rows == [[5, 6], [7, 8]]


def test_모르는_타입은_TypeError():
    a = Matrix([[1, 2], [3, 4]])
    with pytest.raises(TypeError):
        a + 1
    with pytest.raises(TypeError):
        a @ 2
    with pytest.raises(TypeError):
        a * a  # 행렬끼리의 곱은 * 가 아니라 @ 입니다
    assert a.__matmul__(2) is NotImplemented


# ---- 거듭제곱 ----


def test_거듭제곱_작은_수():
    a = Matrix([[1, 2], [3, 4]])
    assert rows(a ** 0) == [[1, 0], [0, 1]]
    assert rows(a ** 1) == [[1, 2], [3, 4]]
    assert a ** 2 == a @ a
    assert a ** 3 == a @ a @ a
    assert a ** 10 == a @ a @ a @ a @ a @ a @ a @ a @ a @ a


def test_거듭제곱_잘못된_경우():
    with pytest.raises(ValueError):
        Matrix([[1, 2]]) ** 2
    with pytest.raises(ValueError):
        Matrix([[1, 2], [3, 4]]) ** -1


@pytest.mark.timeout(5)
def test_거듭제곱은_빨라야_한다():
    k = 10 ** 18
    assert rows(Matrix([[1, 1], [0, 1]]) ** k) == [[1, k], [0, 1]], (
        "k 번 곱하면 끝나지 않습니다. 설명의 '빠른 거듭제곱' 을 쓰세요"
    )


# ---- 피보나치 ----


@pytest.mark.parametrize("n, f", [(0, 0), (1, 1), (2, 1), (10, 55), (20, 6765), (90, 2880067194370816120)])
def test_피보나치(n, f):
    assert fibonacci(n) == f


@pytest.mark.timeout(5)
def test_큰_피보나치():
    assert fibonacci(10 ** 5) % 10 ** 9 == 428746875
