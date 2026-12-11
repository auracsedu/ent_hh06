import random

import pytest

from problem_05 import IntervalSet


def check_promises(s):
    iv = s.intervals
    assert isinstance(iv, list), "intervals 는 리스트입니다"
    for x in iv:
        assert isinstance(x, tuple) and len(x) == 2, f"구간은 (시작, 끝) 튜플입니다: {x!r}"
    assert iv == sorted(iv), f"(약속 1) 정렬되어 있어야 합니다: {iv}"
    for a, b in iv:
        assert a < b, f"(약속 2) 빈 구간이 있습니다: {(a, b)}"
    for (a1, b1), (a2, b2) in zip(iv, iv[1:]):
        assert b1 < a2, f"(약속 3) 겹치거나 맞닿은 구간이 있습니다: {(a1, b1)}, {(a2, b2)}"


def make(*pairs):
    s = IntervalSet()
    for a, b in pairs:
        s.add(a, b)
    return s


# ---- add ----


def test_빈_집합():
    s = IntervalSet()
    assert s.intervals == []
    assert len(s) == 0
    assert list(s) == []
    assert bool(s) is False


def test_add_떨어진_구간():
    s = make((5, 8), (1, 3))
    assert s.intervals == [(1, 3), (5, 8)]


def test_add_맞닿으면_합친다():
    s = make((1, 3), (5, 8), (3, 5))
    assert s.intervals == [(1, 8)]
    assert make((1, 3), (3, 4)).intervals == [(1, 4)]
    assert make((3, 4), (1, 3)).intervals == [(1, 4)]


def test_add_여러_구간을_한꺼번에_흡수():
    s = make((1, 2), (4, 5), (7, 8), (10, 11))
    s.add(2, 9)
    assert s.intervals == [(1, 9), (10, 11)]


def test_add_안에_들어가는_구간():
    s = make((1, 10))
    s.add(3, 4)
    assert s.intervals == [(1, 10)]
    s.add(0, 20)
    assert s.intervals == [(0, 20)]


def test_add_빈_구간과_잘못된_구간():
    s = make((1, 3))
    s.add(5, 5)
    assert s.intervals == [(1, 3)]
    with pytest.raises(ValueError):
        s.add(5, 4)
    assert s.intervals == [(1, 3)]


def test_음수도_된다():
    s = make((-5, -2), (-2, 1))
    assert s.intervals == [(-5, 1)]
    assert -5 in s and 1 not in s


# ---- remove ----


def test_remove_가운데를_빼면_둘로_쪼개진다():
    s = make((1, 8), (10, 12))
    s.remove(4, 6)
    assert s.intervals == [(1, 4), (6, 8), (10, 12)]


def test_remove_여러_구간에_걸침():
    s = make((1, 4), (6, 8), (10, 12))
    s.remove(2, 11)
    assert s.intervals == [(1, 2), (11, 12)]


def test_remove_통째로():
    s = make((1, 4), (6, 8))
    s.remove(1, 4)
    assert s.intervals == [(6, 8)]
    s.remove(0, 100)
    assert s.intervals == []


def test_remove_없는_부분():
    s = make((1, 4))
    s.remove(4, 10)
    s.remove(-3, 1)
    s.remove(2, 2)
    assert s.intervals == [(1, 4)]
    with pytest.raises(ValueError):
        s.remove(3, 1)


# ---- in, len, for, 출력 ----


def test_in_len_for():
    s = make((1, 4), (6, 8), (10, 12))
    assert len(s) == 7
    assert list(s) == [1, 2, 3, 6, 7, 10, 11]
    assert (5 in s, 6 in s, 1 in s, 4 in s, 12 in s) == (False, True, True, False, False)
    assert bool(s) is True
    assert sum(s) == 40


def test_len은_구간_수가_아니다():
    assert len(make((0, 1000))) == 1000


def test_repr과_str():
    s = make((1, 4), (6, 8), (10, 12))
    assert repr(s) == "IntervalSet([(1, 4), (6, 8), (10, 12)])"
    assert str(s) == "[1, 4) ∪ [6, 8) ∪ [10, 12)"
    assert str(make((0, 1))) == "[0, 1)"
    assert str(IntervalSet()) == "∅"
    assert repr(IntervalSet()) == "IntervalSet([])"


def test_같은지():
    assert (make((1, 3), (3, 5)) == make((1, 5))) is True, "같은 정수들이면 같은 집합입니다"
    assert (make((1, 3)) == make((1, 4))) is False
    assert (IntervalSet() == IntervalSet()) is True
    assert (make((1, 3)) == [(1, 3)]) is False
    assert IntervalSet().__eq__([]) is NotImplemented


# ---- 집합 연산 ----


def ab():
    return make((0, 10)), make((5, 15), (20, 25))


def test_합집합():
    a, b = ab()
    assert (a | b).intervals == [(0, 15), (20, 25)]


def test_교집합():
    a, b = ab()
    assert (a & b).intervals == [(5, 10)]
    assert (make((0, 5)) & make((5, 9))).intervals == [], "맞닿기만 하면 공통 정수가 없습니다"


def test_차집합():
    a, b = ab()
    assert (a - b).intervals == [(0, 5)]
    assert (b - a).intervals == [(10, 15), (20, 25)]


def test_부분집합():
    a, b = ab()
    assert ((a & b) <= a) is True
    assert (a <= b) is False
    assert (IntervalSet() <= a) is True
    assert (a <= a) is True
    assert (make((2, 3), (6, 7)) <= make((0, 10))) is True


def test_연산은_원래_집합을_바꾸지_않는다():
    a, b = ab()
    for r in (a | b, a & b, a - b, b - a):
        assert r is not a and r is not b
    a <= b
    assert a.intervals == [(0, 10)]
    assert b.intervals == [(5, 15), (20, 25)]


def test_모르는_타입():
    a = make((0, 3))
    for op in ("__or__", "__and__", "__sub__", "__le__"):
        assert getattr(a, op)({1, 2}) is NotImplemented, f"{op} 는 IntervalSet 이 아니면 NotImplemented"
    with pytest.raises(TypeError):
        a | [(1, 2)]


# ---- 무작위로 파이썬 set 과 맞춰 보기 ----


def random_ops(rng, n_ops):
    s, model = IntervalSet(), set()
    for _ in range(n_ops):
        a = rng.randint(-20, 40)
        b = a + rng.randint(0, 12)
        if rng.random() < 0.6:
            s.add(a, b)
            model |= set(range(a, b))
        else:
            s.remove(a, b)
            model -= set(range(a, b))
        check_promises(s)
    return s, model


@pytest.mark.parametrize("seed", range(30))
def test_무작위_넣고_빼기(seed):
    rng = random.Random(seed)
    s, model = random_ops(rng, 25)
    assert list(s) == sorted(model)
    assert len(s) == len(model)
    for x in range(-25, 55):
        assert (x in s) == (x in model), f"{x} in s 가 틀렸습니다. intervals={s.intervals}"


@pytest.mark.parametrize("seed", range(30))
def test_무작위_집합_연산(seed):
    rng = random.Random(1000 + seed)
    s, ms = random_ops(rng, 8)
    t, mt = random_ops(rng, 8)
    for r, m, name in ((s | t, ms | mt, "|"), (s & t, ms & mt, "&"), (s - t, ms - mt, "-")):
        check_promises(r)
        assert list(r) == sorted(m), f"s {name} t 가 틀렸습니다. s={s.intervals}, t={t.intervals}"
    assert (s <= t) is (ms <= mt)
    assert ((s & t) <= s) is True
