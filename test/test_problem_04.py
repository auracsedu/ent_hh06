import inspect

import pytest

from problem_04 import Account, Bank, MinusAccount, SavingsAccount


# ---- 적금 ----


def test_적금_만들기():
    s = SavingsAccount("서연", 50000)
    assert (s.owner, s.balance, s.percent, s.withdrawals) == ("서연", 50000, 2, 0)
    assert SavingsAccount("a", 0, percent=5).percent == 5
    assert SavingsAccount("a").balance == 0
    assert isinstance(s, Account)


def test_적금은_한_달에_한_번():
    s = SavingsAccount("서연", 50000)
    assert s.withdraw(1000) is True
    assert (s.balance, s.withdrawals) == (49000, 1)
    assert s.withdraw(1000) is False
    assert s.balance == 49000


def test_적금_실패한_출금은_세지_않는다():
    s = SavingsAccount("서연", 500)
    assert s.withdraw(1000) is False, "잔액이 모자라면 부모 규칙대로 False"
    assert s.withdrawals == 0
    assert s.withdraw(300) is True
    with pytest.raises(ValueError):
        SavingsAccount("a", 100).withdraw(0)


def test_적금_월말():
    s = SavingsAccount("서연", 50000)
    s.withdraw(1000)
    s.month_end()
    assert s.balance == 49980
    assert s.withdrawals == 0
    assert s.withdraw(1000) is True, "월말이 지나면 다시 출금할 수 있습니다"


def test_적금_이자는_버림():
    s = SavingsAccount("a", 199, percent=3)
    s.month_end()
    assert s.balance == 204  # 199 * 3 // 100 = 5


def test_적금_str():
    assert str(SavingsAccount("서연", 50000)) == "서연: 50,000원 (적금 2%)"
    assert str(SavingsAccount("a", 0, 7)) == "a: 0원 (적금 7%)"


# ---- 마이너스 통장 ----


def test_마이너스_만들기():
    m = MinusAccount("준호", 0, limit=10000)
    assert (m.owner, m.balance, m.limit) == ("준호", 0, 10000)
    assert MinusAccount("a").limit == 0
    with pytest.raises(ValueError):
        MinusAccount("a", 0, limit=-1)


def test_마이너스_출금():
    m = MinusAccount("준호", 0, limit=10000)
    assert m.withdraw(3000) is True
    assert m.balance == -3000
    assert m.withdraw(8000) is False
    assert m.balance == -3000
    assert m.withdraw(7000) is True, "딱 -limit 까지는 됩니다"
    assert m.balance == -10000
    with pytest.raises(ValueError):
        m.withdraw(-5)


def test_한도_0은_보통_계좌와_같다():
    m = MinusAccount("a", 100)
    assert m.withdraw(101) is False
    assert m.withdraw(100) is True
    assert m.balance == 0


def test_마이너스_월말():
    m = MinusAccount("준호", 0, limit=10000)
    m.withdraw(3000)
    m.month_end()
    assert m.balance == -3150
    p = MinusAccount("a", 500, limit=100)
    p.month_end()
    assert p.balance == 500, "잔액이 음수가 아니면 이자가 없습니다"


def test_마이너스_str():
    m = MinusAccount("준호", -3000, limit=10000)
    assert str(m) == "준호: -3,000원 (한도 10,000원)"


# ---- 물려받은 것 ----


def test_입금과_비교는_물려받는다():
    s = SavingsAccount("a", 100)
    s.deposit(50)
    assert s.balance == 150
    assert MinusAccount("b", -5, limit=10) < s
    for cls in (SavingsAccount, MinusAccount):
        for name in ("deposit", "__lt__", "__repr__"):
            assert name not in cls.__dict__, f"{cls.__name__} 에 {name} 를 다시 쓰지 않습니다"


@pytest.mark.parametrize("cls", [SavingsAccount, MinusAccount])
def test_super_init을_쓴다(cls):
    assert "super().__init__" in inspect.getsource(cls.__init__)


def test_적금_출금은_부모_것을_쓴다():
    assert "super().withdraw" in inspect.getsource(SavingsAccount.withdraw)


@pytest.mark.parametrize("cls", [SavingsAccount, MinusAccount])
def test_str은_부모_것을_쓴다(cls):
    assert "super().__str__()" in inspect.getsource(cls.__str__)


def test_보통_계좌는_그대로():
    a = Account("민지", 100)
    assert a.withdraw(200) is False
    a.month_end()
    assert a.balance == 100


# ---- 은행 ----


def make_bank():
    bank = Bank()
    bank.open(Account("민지", 10000))
    bank.open(SavingsAccount("서연", 50000))
    bank.open(MinusAccount("준호", 0, limit=10000))
    return bank


def test_빈_은행():
    bank = Bank()
    assert len(bank) == 0
    assert bank.accounts == []
    assert list(bank) == []
    assert bank.total() == 0
    assert bank.ranking() == []
    assert len(Bank()) == 0


def test_개설과_찾기():
    bank = make_bank()
    assert len(bank) == 3
    assert [a.owner for a in bank] == ["민지", "서연", "준호"]
    assert "서연" in bank
    assert "철수" not in bank
    assert isinstance(bank["서연"], SavingsAccount)
    assert bank["민지"].balance == 10000
    with pytest.raises(KeyError):
        bank["철수"]


def test_같은_예금주는_한_번만():
    bank = make_bank()
    with pytest.raises(ValueError):
        bank.open(Account("민지", 1))
    assert len(bank) == 3


def test_이체():
    bank = make_bank()
    assert bank.transfer("준호", "민지", 3000) is True
    assert (bank["준호"].balance, bank["민지"].balance) == (-3000, 13000)
    assert bank.transfer("준호", "민지", 8000) is False
    assert (bank["준호"].balance, bank["민지"].balance) == (-3000, 13000)
    assert bank.transfer("서연", "민지", 1000) is True
    assert bank.transfer("서연", "민지", 1000) is False
    assert bank["민지"].balance == 14000


def test_없는_예금주에게_이체하면_KeyError이고_돈은_그대로():
    bank = make_bank()
    with pytest.raises(KeyError):
        bank.transfer("민지", "철수", 100)
    assert bank["민지"].balance == 10000
    with pytest.raises(KeyError):
        bank.transfer("철수", "민지", 100)


def test_월말과_순위():
    bank = make_bank()
    bank.transfer("준호", "민지", 3000)
    bank.transfer("서연", "민지", 1000)
    bank.month_end()
    assert [a.balance for a in bank] == [14000, 49980, -3150]
    assert bank.transfer("서연", "민지", 1000) is True
    assert [a.owner for a in bank.ranking()] == ["서연", "민지", "준호"]
    assert bank.total() == 60830
    assert [a.owner for a in bank] == ["민지", "서연", "준호"], "ranking 은 새 리스트입니다"


def test_순위_동점은_먼저_개설한_계좌():
    bank = Bank()
    bank.open(Account("가", 5))
    bank.open(Account("나", 7))
    bank.open(Account("다", 5))
    assert [a.owner for a in bank.ranking()] == ["나", "가", "다"]


def test_새_계좌_종류도_은행은_그대로_쓴다():
    class Piggy(Account):
        def month_end(self):
            self.balance += 1

        def withdraw(self, amount):
            return False

    bank = make_bank()
    bank.open(Piggy("돼지", 0))
    bank.month_end()
    assert bank["돼지"].balance == 1
    assert bank.transfer("돼지", "민지", 1) is False


@pytest.mark.parametrize("name", ["month_end", "transfer"])
def test_은행은_계좌_종류를_가르지_않는다(name):
    src = inspect.getsource(getattr(Bank, name))
    assert "isinstance" not in src and "type(" not in src, (
        f"Bank.{name} 은 계좌 종류를 묻지 않고 메서드를 부르기만 합니다 (다형성)"
    )
