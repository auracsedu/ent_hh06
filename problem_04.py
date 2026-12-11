"""
문제 4. 은행 (상속과 덮어쓰기, 다형성, 이름으로 찾는 컨테이너)

보통 계좌 Account 는 완성되어 있습니다(고치지 마세요). 이것을 상속받는 계좌 두 종류와,
계좌들을 담는 은행 Bank 를 작성하세요.

Account (완성)
    Account(owner, balance=0)  예금주 owner, 잔액 balance
    deposit(amount)            amount 가 0 이하면 ValueError. 아니면 잔액에 더함
    withdraw(amount)           amount 가 0 이하면 ValueError. 잔액이 모자라면 False,
                               아니면 빼고 True
    month_end()                월말 처리. 보통 계좌는 아무 일도 없음
    str(a)                     "민지: 10,000원"
    a < b                      잔액 비교. 그래서 sorted, max 가 됩니다

(1) 적금 SavingsAccount(Account)
    SavingsAccount(owner, balance=0, percent=2)
                     부모의 __init__ 뒤에 월 이자율 percent(정수, %) 와 이번 달 출금
                     횟수 withdrawals(0) 를 덧붙입니다.
    withdraw(amount) 한 달에 한 번만 출금할 수 있습니다. 이번 달에 이미 출금했으면
                     아무것도 하지 않고 False. 아니면 부모의 withdraw 와 같고, 성공했을
                     때만 withdrawals 를 1 늘립니다.
    month_end()      잔액 * percent // 100 원의 이자를 더하고, withdrawals 를 0 으로.
    str(s)           부모의 결과 뒤에 " (적금 2%)" 꼴을 붙입니다. "민지: 10,000원 (적금 2%)"

(2) 마이너스 통장 MinusAccount(Account)
    MinusAccount(owner, balance=0, limit=0)
                     limit 까지 잔액이 음수가 될 수 있습니다. limit 이 음수면 ValueError.
    withdraw(amount) amount 가 0 이하면 ValueError. 빼고 나서 잔액이 -limit 보다 작아지면
                     아무것도 하지 않고 False. 아니면 빼고 True.
    month_end()      잔액이 음수면 빚(-잔액)의 5% 를 이자로 더 뺍니다. 빚 * 5 // 100 원.
    str(m)           "준호: -3,000원 (한도 10,000원)"

(3) 은행 Bank
    Bank()                  빈 은행. 계좌는 리스트 accounts 에 개설한 순서대로.
    open(account)           계좌를 맨 뒤에 넣습니다. 같은 예금주가 이미 있으면 ValueError.
    len(bank)               계좌 수
    for a in bank           개설한 순서로 계좌를 하나씩
    "민지" in bank          __contains__. 그 예금주의 계좌가 있으면 True
    bank["민지"]            __getitem__. 그 예금주의 계좌. 없으면 KeyError (번호가 아니라
                            이름으로 찾습니다)
    month_end()             모든 계좌의 month_end() 를 부릅니다.
    transfer(a, b, amount)  예금주 a 의 계좌에서 amount 를 출금해서, 성공하면 b 의 계좌에
                            입금하고 True. 출금이 거절되면 아무 일 없이 False.
                            없는 예금주면 KeyError.
    total()                 모든 잔액의 합 (int)
    ranking()               잔액이 많은 계좌부터 담은 새 리스트. 같으면 먼저 개설한 계좌가 앞.

예시
    bank = Bank()
    bank.open(Account("민지", 10000))
    bank.open(SavingsAccount("서연", 50000))
    bank.open(MinusAccount("준호", 0, limit=10000))
    len(bank), "서연" in bank, "철수" in bank      -> 3, True, False
    str(bank["서연"])                -> "서연: 50,000원 (적금 2%)"

    bank.transfer("준호", "민지", 3000)    -> True     # 준호는 0 원이지만 한도 안
    str(bank["준호"])                -> "준호: -3,000원 (한도 10,000원)"
    bank.transfer("준호", "민지", 8000)    -> False    # -11,000 은 한도 밖
    bank.transfer("서연", "민지", 1000)    -> True
    bank.transfer("서연", "민지", 1000)    -> False    # 적금은 한 달에 한 번
    bank.month_end()
    [a.balance for a in bank]        -> [14000, 49980, -3150]
    bank.transfer("서연", "민지", 1000)    -> True     # 새 달이니 다시 됩니다
    [a.owner for a in bank.ranking()]    -> ["서연", "민지", "준호"]
    bank.total()                     -> 60830

상속으로 생각하는 법: 다형성
    Bank.month_end 안에는 "적금이면 이자를 더하고, 마이너스 통장이면…" 같은 if 가 하나도
    필요 없습니다. 그냥 모든 계좌에 account.month_end() 를 부르면, 각 계좌가 자기
    클래스의 month_end 를 씁니다. transfer 도 마찬가지로 출금 규칙(한 달 한 번, 한도)을
    전혀 몰라도 account.withdraw(amount) 의 True/False 만 보면 됩니다.
    같은 이름의 메서드를 불렀는데 객체마다 다르게 동작하는 것을 다형성이라고 합니다.
    새 계좌 종류가 생겨도 Bank 는 고칠 필요가 없습니다.

    덮어쓰기에도 두 종류가 있습니다.
    - 부모 것을 쓰고 덧붙이기: SavingsAccount.withdraw 는 조건 하나를 더 검사한 뒤
      super().withdraw(amount) 를 부릅니다. __str__ 도 super().__str__() 에 덧붙입니다.
    - 부모 것을 버리기: MinusAccount.withdraw 는 부모의 "잔액이 모자라면 False" 규칙
      자체가 맞지 않으니 super() 를 부르지 않고 새로 씁니다.

힌트
    - 두 계좌의 __init__ 은 super().__init__(owner, balance) 로 시작합니다.
    - deposit, __lt__ 는 부모 것을 그대로 쓰니 다시 만들지 않습니다.
    - Bank 의 __getitem__, __contains__ 는 accounts 를 돌며 owner 를 비교합니다.
      open 에서 "이미 있는지" 는 방금 만든 in 을 쓰면 됩니다(self 에 대해 in).
    - ranking: sorted(..., reverse=True) 는 같은 값끼리의 원래 순서를 지켜 줍니다.
    - 테스트는 Bank 안에서 isinstance 나 type 으로 계좌 종류를 가르지 않았는지 확인합니다.
"""

from typing import List


# ---- 아래 Account 는 완성된 코드입니다. 고치지 마세요. ----
class Account:
    def __init__(self, owner: str, balance: int = 0) -> None:
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("입금액은 0보다 커야 합니다")
        self.balance += amount

    def withdraw(self, amount: int) -> bool:
        if amount <= 0:
            raise ValueError("출금액은 0보다 커야 합니다")
        if amount > self.balance:
            return False
        self.balance -= amount
        return True

    def month_end(self) -> None:
        pass  # 보통 계좌는 월말에 할 일이 없습니다

    def __str__(self) -> str:
        return f"{self.owner}: {self.balance:,}원"

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.owner!r}, {self.balance})"

    def __lt__(self, other) -> bool:
        if isinstance(other, Account):
            return self.balance < other.balance
        return NotImplemented


# ---- 여기서부터 작성하세요. ----
class SavingsAccount(Account):
    def __init__(self, owner: str, balance: int = 0, percent: int = 2) -> None:
        raise NotImplementedError

    def withdraw(self, amount: int) -> bool:
        raise NotImplementedError

    def month_end(self) -> None:
        raise NotImplementedError

    def __str__(self) -> str:
        raise NotImplementedError


class MinusAccount(Account):
    def __init__(self, owner: str, balance: int = 0, limit: int = 0) -> None:
        raise NotImplementedError

    def withdraw(self, amount: int) -> bool:
        raise NotImplementedError

    def month_end(self) -> None:
        raise NotImplementedError

    def __str__(self) -> str:
        raise NotImplementedError


class Bank:
    def __init__(self) -> None:
        raise NotImplementedError

    def open(self, account: Account) -> None:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    def __contains__(self, owner: str) -> bool:
        raise NotImplementedError

    def __getitem__(self, owner: str) -> Account:
        raise NotImplementedError

    def month_end(self) -> None:
        raise NotImplementedError

    def transfer(self, src: str, dst: str, amount: int) -> bool:
        raise NotImplementedError

    def total(self) -> int:
        raise NotImplementedError

    def ranking(self) -> List[Account]:
        raise NotImplementedError
