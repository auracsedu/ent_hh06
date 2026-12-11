import pytest

from problem_03 import Money, tally, total_by_currency


def am(m, currency=None):
    assert isinstance(m, Money), f"결과가 Money 가 아닙니다: {m!r}"
    if currency is not None:
        assert m.currency == currency, f"통화가 {m.currency!r}, 기대값 {currency!r}"
    return m.amount


# ---- 만들기와 출력 ----


def test_속성():
    m = Money(1500)
    assert (m.amount, m.currency) == (1500, "KRW")
    assert Money(5, "USD").currency == "USD"
    assert Money(-300).amount == -300


def test_정수가_아니면_ValueError():
    with pytest.raises(ValueError):
        Money(1.5)
    with pytest.raises(ValueError):
        Money("1500")


def test_repr과_str():
    assert repr(Money(1500)) == "Money(1500, 'KRW')"
    assert repr(Money(5, "USD")) == "Money(5, 'USD')"
    assert str(Money(1500)) == "1,500 KRW"
    assert str(Money(-2500000)) == "-2,500,000 KRW"
    assert str(Money(0, "USD")) == "0 USD"
    assert eval(repr(Money(7, "JPY"))) == Money(7, "JPY")


# ---- 같은지와 해시 ----


def test_같은지():
    assert (Money(1500) == Money(1500, "KRW")) is True
    assert (Money(1500) == Money(1500, "USD")) is False
    assert (Money(1500) == Money(1501)) is False
    assert (Money(1500) == 1500) is False
    assert Money(1500).__eq__(1500) is NotImplemented


def test_hash가_있다():
    assert Money.__hash__ is not None, "__eq__ 를 만들면 __hash__ 가 지워집니다. 직접 만드세요"
    assert isinstance(hash(Money(1500)), int)


def test_같은_돈은_같은_hash():
    assert hash(Money(1500)) == hash(Money(1500, "KRW"))
    assert hash(Money(5, "USD")) == hash(Money(5, "USD"))


def test_집합에_넣기():
    s = {Money(1500), Money(1500), Money(1500, "USD"), Money(500)}
    assert len(s) == 3
    assert Money(1500) in s
    assert Money(1500, "JPY") not in s


def test_딕셔너리_키로_쓰기():
    prices = {Money(1500): "커피", Money(5, "USD"): "coffee"}
    assert prices[Money(1500)] == "커피", "다른 객체라도 같은 돈이면 같은 키입니다"
    assert prices[Money(5, "USD")] == "coffee"
    assert Money(1500, "USD") not in prices


# ---- 크기 비교 ----


def test_크기_비교():
    assert (Money(1000) < Money(1500)) is True
    assert (Money(1500) <= Money(1500)) is True
    assert (Money(1500) > Money(1000)) is True
    assert (Money(1500) < Money(1500)) is False
    assert max([Money(3), Money(10), Money(7)]) == Money(10)
    assert sorted([Money(3, "USD"), Money(1, "USD")]) == [Money(1, "USD"), Money(3, "USD")]


def test_통화가_다르면_비교하지_않는다():
    with pytest.raises(TypeError):
        Money(1000) < Money(1500, "USD")
    with pytest.raises(TypeError):
        Money(1000) <= Money(1500, "USD")
    with pytest.raises(TypeError):
        sorted([Money(1), Money(1, "USD")])


def test_모르는_타입과_비교():
    with pytest.raises(TypeError):
        Money(1000) < 1500
    assert Money(1000).__lt__(1500) is NotImplemented
    assert Money(1000).__le__(1500) is NotImplemented


# ---- 계산 ----


def test_더하기_빼기():
    assert am(Money(1000) + Money(500), "KRW") == 1500
    assert am(Money(10, "USD") - Money(15, "USD"), "USD") == -5


def test_통화가_다르면_ValueError():
    with pytest.raises(ValueError):
        Money(1000) + Money(5, "USD")
    with pytest.raises(ValueError):
        Money(1000) - Money(5, "USD")


def test_sum():
    assert am(sum([Money(10, "USD"), Money(5, "USD")]), "USD") == 15
    assert am(sum([Money(7)]), "KRW") == 7
    with pytest.raises(TypeError):
        5 + Money(1)
    with pytest.raises(ValueError):
        sum([Money(1), Money(1, "USD")])


def test_부호와_곱하기():
    assert am(-Money(300), "KRW") == -300
    assert am(Money(300) * 3, "KRW") == 900
    assert am(3 * Money(300, "USD"), "USD") == 900
    with pytest.raises(TypeError):
        Money(300) * 1.5
    with pytest.raises(TypeError):
        Money(300) * Money(2)
    with pytest.raises(TypeError):
        Money(300) + 300


def test_원래_돈은_그대로():
    a, b = Money(1000), Money(500)
    a + b
    a - b
    -a
    a * 2
    2 * a
    0 + a
    a.split(3)
    assert (a.amount, b.amount) == (1000, 500)
    assert (0 + a) is not a


def test_bool():
    assert bool(Money(0)) is False
    assert bool(Money(-1)) is True
    assert bool(Money(5, "USD")) is True


# ---- 나눠 내기 ----


@pytest.mark.parametrize(
    "amount, n, parts",
    [(1000, 3, [334, 333, 333]), (1000, 4, [250, 250, 250, 250]), (10, 4, [3, 3, 2, 2]),
     (2, 5, [1, 1, 0, 0, 0]), (7, 1, [7])],
)
def test_split(amount, n, parts):
    result = Money(amount, "USD").split(n)
    assert [am(m, "USD") for m in result] == parts


def test_split_합은_원래_금액():
    m = Money(123457)
    parts = m.split(7)
    assert len(parts) == 7
    assert sum(parts) == m
    assert max(parts).amount - min(parts).amount <= 1


def test_split_잘못된_인원():
    with pytest.raises(ValueError):
        Money(1000).split(0)


# ---- 함수 두 개 ----


def test_통화별_합계():
    r = total_by_currency([Money(1000), Money(5, "USD"), Money(500)])
    assert r == {"KRW": Money(1500), "USD": Money(5, "USD")}
    assert list(r) == ["KRW", "USD"], "처음 나온 통화 순서입니다"
    assert total_by_currency([]) == {}


def test_통화별_합계는_원래_돈을_바꾸지_않는다():
    a = Money(1000)
    total_by_currency([a, Money(500)])
    assert a.amount == 1000


def test_tally():
    r = tally([Money(1000), Money(500), Money(1000), Money(1000, "USD")])
    assert r == {Money(1000): 2, Money(500): 1, Money(1000, "USD"): 1}
    assert list(r) == [Money(1000), Money(500), Money(1000, "USD")]
    assert tally([]) == {}
