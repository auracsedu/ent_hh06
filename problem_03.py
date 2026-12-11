"""
문제 3. 돈 (__hash__: 집합과 딕셔너리에 넣기, 통화가 다르면 계산 거부)

금액과 통화를 함께 갖는 돈 클래스 Money 를 작성하세요. 1500원과 1500달러는 다른
돈이라서, 통화가 다르면 더하거나 비교할 수 없어야 합니다.

    Money(amount, currency="KRW")
                    정수 금액 amount 와 통화 이름 currency 를 같은 이름의 속성에 둡니다.
                    amount 가 int 가 아니면 ValueError. (음수 금액은 괜찮습니다)
    repr(m)         "Money(1500, 'KRW')"
    str(m)          "1,500 KRW"   천 단위 쉼표. 음수는 "-1,500 KRW"
    m == n          금액과 통화가 모두 같으면 True. Money 가 아니면 NotImplemented
    hash(m)         __hash__. 같은(==) 돈은 같은 값. (아래 설명)
    m < n, m <= n   통화가 같으면 금액 비교. 통화가 다르면 TypeError 를 냅니다(raise).
                    Money 가 아니면 NotImplemented
    m + n, m - n    통화가 같으면 "새" Money. 통화가 다르면 ValueError.
                    Money 가 아니면 NotImplemented
    0 + m           __radd__. 정수 0 이면 같은 돈의 "새" Money. 그래야 sum() 이 됩니다
    -m              __neg__
    m * k, k * m    정수 k 배. 그 밖의 타입이면 NotImplemented
    bool(m)         금액이 0 이 아니면 True
    m.split(n)      n 명이 나눠 내는 금액. Money n 개의 리스트이고, 합하면 정확히 m.
                    서로 많아야 1 차이. 많이 내는 사람이 앞에. n 이 1 미만이면 ValueError.

그리고 함수 두 개
    total_by_currency(moneys)   통화별 합계 딕셔너리 {통화: Money}. 처음 나온 통화 순서.
    tally(moneys)               같은 돈이 몇 번 나왔는지 딕셔너리 {Money: 횟수}.
                                처음 나온 순서. (Money 를 딕셔너리 "키" 로 씁니다)

예시
    m = Money(1500)
    m.amount, m.currency     -> 1500, "KRW"
    repr(m), str(m)          -> "Money(1500, 'KRW')", "1,500 KRW"
    str(Money(-2500000))     -> "-2,500,000 KRW"
    Money(1500) == Money(1500, "KRW")    -> True
    Money(1500) == Money(1500, "USD")    -> False
    Money(1500) == 1500                  -> False
    len({Money(1500), Money(1500), Money(1500, "USD")})   -> 2
    Money(1000) < Money(1500)            -> True
    Money(1000) < Money(1500, "USD")     -> TypeError
    Money(1000) + Money(500)             -> Money(1500, 'KRW')
    Money(1000) + Money(5, "USD")        -> ValueError
    sum([Money(10, "USD"), Money(5, "USD")])     -> Money(15, 'USD')
    -Money(300)                          -> Money(-300, 'KRW')
    3 * Money(300)                       -> Money(900, 'KRW')
    Money(1000).split(3)     -> [Money(334, 'KRW'), Money(333, 'KRW'), Money(333, 'KRW')]
    Money(1000).split(4)     -> [Money(250, 'KRW')] * 4

    total_by_currency([Money(1000), Money(5, "USD"), Money(500)])
                             -> {"KRW": Money(1500, 'KRW'), "USD": Money(5, 'USD')}
    tally([Money(1000), Money(500), Money(1000), Money(1000, "USD")])
                             -> {Money(1000, 'KRW'): 2, Money(500, 'KRW'): 1, Money(1000, 'USD'): 1}

매직 메서드로 생각하는 법: __hash__
    집합과 딕셔너리는 원소를 빨리 찾으려고 hash(원소) 라는 정수로 "서랍 번호" 를 정해
    넣어 둡니다. 찾을 때는 hash 로 서랍을 연 다음 그 안에서 == 로 확인합니다.
    그래서 규칙이 하나 있습니다.

        a == b 이면 반드시 hash(a) == hash(b)   (같은 돈은 같은 서랍에)

    __eq__ 를 만들지 않은 클래스는 "같은 객체" 만 같다고 보고 hash 도 객체마다 달라서
    문제가 없습니다. 그런데 __eq__ 를 직접 만들면 파이썬은 이 규칙이 깨질까 봐
    __hash__ 를 None 으로 지워 버립니다. 그러면 {Money(1500)} 이 TypeError 가 됩니다.
    (수업의 Fraction 도 집합에 넣어 보면 TypeError 가 납니다. 확인해 보세요.)
    그래서 __eq__ 를 만들 때 __hash__ 도 같이 만들어 줍니다. 가장 쉬운 방법은
    __eq__ 에서 비교하는 값들을 튜플로 묶어 hash 를 부르는 것입니다.

    주의: 딕셔너리에 넣은 뒤 amount 를 바꾸면 서랍 번호가 달라져 다시는 못 찾습니다.
    그래서 키로 쓰는 객체는 만든 뒤 바꾸지 않습니다. 이 문제의 계산이 모두 "새" Money
    를 돌려주는 이유이기도 합니다.

비교에서 NotImplemented 와 TypeError
    Money 가 아닌 것과 비교하면 NotImplemented 를 돌려주라고 했는데, 통화가 다르면
    직접 TypeError 를 내라고 했습니다. 왜 다를까요? NotImplemented 는 "나는 이 상대를
    모른다, 상대에게 물어봐라" 는 뜻입니다. 통화가 다른 Money 는 모르는 상대가 아니라,
    알지만 비교하면 안 되는 상대입니다. 상대에게 물어봐도 같은 Money 클래스이니
    답이 바뀌지 않지요. 그래서 이유를 담은 에러를 바로 냅니다.

힌트
    - 천 단위 쉼표는 f"{amount:,}" 입니다.
    - 통화 검사가 +, -, <, <= 네 곳에 나옵니다. 작은 도우미 메서드를 만들어도 좋습니다.
    - split: divmod(amount, n) 의 몫과 나머지를 쓰면 됩니다. 나머지만큼의 사람이 1씩 더 냅니다.
    - total_by_currency, tally 는 "딕셔너리에 이미 있으면 더하기, 없으면 새로 넣기" 입니다.
"""

from typing import Dict, List


class Money:
    def __init__(self, amount: int, currency: str = "KRW") -> None:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def __str__(self) -> str:
        raise NotImplementedError

    def __eq__(self, other) -> bool:
        raise NotImplementedError

    def __hash__(self) -> int:
        raise NotImplementedError

    def __lt__(self, other) -> bool:
        raise NotImplementedError

    def __le__(self, other) -> bool:
        raise NotImplementedError

    def __add__(self, other) -> "Money":
        raise NotImplementedError

    def __sub__(self, other) -> "Money":
        raise NotImplementedError

    def __radd__(self, other) -> "Money":
        raise NotImplementedError

    def __neg__(self) -> "Money":
        raise NotImplementedError

    def __mul__(self, other) -> "Money":
        raise NotImplementedError

    def __rmul__(self, other) -> "Money":
        raise NotImplementedError

    def __bool__(self) -> bool:
        raise NotImplementedError

    def split(self, n: int) -> List["Money"]:
        raise NotImplementedError


def total_by_currency(moneys: List[Money]) -> Dict[str, Money]:
    raise NotImplementedError


def tally(moneys: List[Money]) -> Dict[Money, int]:
    raise NotImplementedError
