import math

import pytest

from problem_01 import Vector


def comps(v):
    assert isinstance(v, Vector), f"결과가 Vector 가 아닙니다: {v!r}"
    return tuple(v.components)


# ---- 만들기와 출력 ----


def test_components는_튜플():
    v = Vector(1, 2, 3)
    assert v.components == (1, 2, 3)
    assert isinstance(v.components, tuple)


def test_성분이_없으면_ValueError():
    with pytest.raises(ValueError):
        Vector()


def test_repr():
    assert repr(Vector(1, 2, 3)) == "Vector(1, 2, 3)"
    assert repr(Vector(5)) == "Vector(5)"
    assert repr(Vector(0.5, -1)) == "Vector(0.5, -1)"
    assert str([Vector(1, 2)]) == "[Vector(1, 2)]"


def test_repr을_실행하면_같은_벡터():
    v = Vector(1, -2, 3)
    assert eval(repr(v)).components == (1, -2, 3)


def test_str():
    assert str(Vector(1, 2, 3)) == "(1, 2, 3)"
    assert str(Vector(5)) == "(5)", "1차원은 (5) 입니다. 튜플의 (5,) 가 아닙니다"
    assert f"{Vector(-1, 0)}" == "(-1, 0)"


# ---- 컨테이너처럼 ----


def test_len과_인덱스():
    v = Vector(1, 2, 3)
    assert len(v) == 3
    assert (v[0], v[1], v[-1]) == (1, 2, 3)
    with pytest.raises(IndexError):
        v[3]


def test_슬라이스는_새_벡터():
    v = Vector(1, 2, 3)
    assert comps(v[1:]) == (2, 3)
    assert comps(v[::-1]) == (3, 2, 1)
    with pytest.raises(ValueError):
        v[5:]


def test_반복():
    v = Vector(1, 2, 3)
    assert list(v) == [1, 2, 3]
    assert sum(v) == 6
    x, y = Vector(3, 4)
    assert (x, y) == (3, 4)
    assert "__iter__" in Vector.__dict__, "__iter__ 를 직접 만드세요"


# ---- 비교와 참거짓 ----


def test_같은지():
    v = Vector(1, 2, 3)
    assert (v == Vector(1, 2, 3)) is True
    assert (v == Vector(1, 2, 4)) is False
    assert (v == Vector(1, 2)) is False, "차원이 다르면 False (에러가 아닙니다)"
    assert (v != Vector(1, 2, 4)) is True


def test_다른_타입():
    v = Vector(1, 2, 3)
    assert (v == (1, 2, 3)) is False
    assert (v == [1, 2, 3]) is False
    assert v.__eq__((1, 2, 3)) is NotImplemented


def test_bool():
    assert bool(Vector(0, 0)) is False
    assert bool(Vector(0, 0.0, 0)) is False
    assert bool(Vector(0, 1)) is True
    assert bool(Vector(-3)) is True


# ---- 계산 ----


def test_더하기_빼기():
    v, w = Vector(1, 2, 3), Vector(4, 5, 6)
    assert comps(v + w) == (5, 7, 9)
    assert comps(w - v) == (3, 3, 3)
    assert comps(v - v) == (0, 0, 0)


def test_차원이_다르면_ValueError():
    v = Vector(1, 2, 3)
    with pytest.raises(ValueError):
        v + Vector(1, 2)
    with pytest.raises(ValueError):
        v - Vector(1, 2, 3, 4)
    with pytest.raises(ValueError):
        v * Vector(1, 2)


def test_부호_바꾸기():
    assert comps(-Vector(1, -2, 3)) == (-1, 2, -3)


def test_스칼라배():
    v = Vector(1, 2, 3)
    assert comps(v * 2) == (2, 4, 6)
    assert comps(2 * v) == (2, 4, 6), "2 * v 는 __rmul__ 이 처리합니다"
    assert comps(v * 0.5) == (0.5, 1.0, 1.5)
    assert comps(0.5 * v) == (0.5, 1.0, 1.5)


def test_내적():
    v, w = Vector(1, 2, 3), Vector(4, 5, 6)
    r = v * w
    assert not isinstance(r, Vector), "벡터 * 벡터 는 내적(수)입니다"
    assert r == 32
    assert Vector(1, 0) * Vector(0, 1) == 0


def test_길이():
    assert abs(Vector(3, 4)) == pytest.approx(5.0)
    assert isinstance(abs(Vector(3, 4)), float)
    assert abs(Vector(1, 1, 1, 1)) == pytest.approx(2.0)
    assert abs(Vector(0, 0)) == 0


def test_원래_벡터는_그대로():
    v, w = Vector(1, 2, 3), Vector(4, 5, 6)
    v + w
    v - w
    -v
    v * 3
    3 * v
    v * w
    assert v.components == (1, 2, 3) and w.components == (4, 5, 6)


def test_모르는_타입은_TypeError():
    v = Vector(1, 2)
    with pytest.raises(TypeError):
        v + 1
    with pytest.raises(TypeError):
        1 + v
    with pytest.raises(TypeError):
        v * "a"
    with pytest.raises(TypeError):
        "a" * v
    assert v.__add__(1) is NotImplemented
    assert v.__rmul__("a") is NotImplemented


def test_조합():
    a, b = Vector(1, 2), Vector(3, 4)
    assert comps(2 * a - b) == (-1, 0)
    assert comps(-(a + b) * 2) == (-8, -12)
    assert abs(b - a) == pytest.approx(math.sqrt(8))
