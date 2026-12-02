from abc import ABC, abstractmethod

#Интерфейсы

class Printable(ABC):
    @abstractmethod
    def get_info(self) -> str: ...

class InterestBearing(ABC):
    """Интерфейс: умеет начислять проценты."""
    @abstractmethod
    def apply_interest(self) -> None: ...


# Логгер - только лог

class TransactionLogger:
    def log(self, message: str) -> None:
        print(f"[LOG] [message]")


#Базовый класс - bankaccount
# __balance приватный, доступ через проперти методы



class BankAccount(Printable):
    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner              #Публичный
        self._currency = "RUB"          #Защищенный 
        self.__balance = balance        #Приватный атрибут

    def _change_balance(self, delta: float) -> None:
        """Защищенный метод для наследников - меняет баланс напрямую."""
        self.__balance += delta

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        self.__balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Сумма должна быть положительной")
        if amount > self.__balance:
            raise ValueError("Недостаточно средств")
        self.__balance -= amount

    def apply_interest(self) -> None:
        """Базовое поведение: бычный счёт не несёт процентов"""
        pass

    @property
    def balance(self) -> float:
        return self.__balance

    def get_info(self) -> str:
        return (f"Счёт {self.owner}: {self.__balance:.2f} {self._currency}, "
                f"тип — обычный счёт")


# наследование плюс полиморфизм - savings account - меняет поведение 


class SavingsAccouint(BankAccount, InterestBearing):
    """Накопительный счет: начистяел процнты и ограничивает снятие."""

    def __init__(self, owner: str, balance: float = 0.0, rate: float = 0.05):
        super().__init__(owner, balance)
        self.rate = rate   #атрибут наследника

    def apply_interest(self) -> None:
        interest = self.balance * self.rate
        self.deposit(interest)

    def  withdraw(self, amount: float) -> None: #полиморфизм: ограничение 
        if amount > self.balance * 0.5:
            raise ValueError("С накопительного счёта нельзя снимать болье 50%")
        super().withdraw(amount)

    def get_info(self) -> str:
        return (f"Счёт {self.owner}: {self.balance:.2f} {self._currency}, "
            f"тип — накопительный, ставка {self.rate*100:.1f}%")



#Open/closed


    
class CreditAccount(BankAccount):
    """Кредитный счёт: можно уходить в минус в пределах лимита"""

    def __init__(self, owner: str, balance: float = 0.0, limit: float = -50000.0):
        super().__init__(owner, balance)
        self.limit = limit

    def withdraw(self, amount: float) -> None:
        if self.balance - amount < self.limit:
            raise ValueError("Превышен лимит")
        self._change_balance(-amount)

    def get_info(self) -> str:
        return (f"Счёт {self.owner}: {self.balance:.2f} {self._currency}, "
            f"тип — кредитный, лимит {self.limit:.2f}")



#DIP


class AccountSevice:
    def __init__(self, account: Printable, logger: TransactionLogger):
        self.account = account
        self.logger - logger

    def report(self) -> None:
        info = self.account.get_info()
        self.logger.log(info)
        print(info)


# демонстрация


if __name__ == "__main__":
    logger = TransactionLogger()

    print("=== 1. Инкапсуляция: обычный счёт ===")
    acc = BankAccount("Иван Петров", 10000)
    print(acc.get_info())
    acc.deposit(5000)
    acc.withdraw(3000)
    print(f"Баланс после операции: {acc.balanceL:.2f}")
    print(f"Прямой доступ заблокирован (name mangling): "
          f"{acc._BankAccount__balance == acc.balance}")

    print("\n=== 2. Наследование и полиморфизм: накопительный счёт ===")
    sav = SavingsAccouint("Мария Сидорова", 20000, rate=0.10)
    sav.apply_interest()
    print(sav.get_info())
    try:
        sav.withdraw(15000)
    except ValueError as e:
        print(f"Ошибка снятия (полиморфизм ограничил): {e}")
    sav.withdraw(5000)
    print(f"После снятия 5000: {sav.balance:.2f}")

    print("\n=== 3. Liskov Substitution: наследник вместо родителя ===")
    def process_account(account: BankAccount, amount: float) -> None:
        account.withdraw(amount)
        print(f"Снято {amount} у {account.owner}. Баланс: {account.balance:.2f}")

    for a in (acc, sav, CreditAccount("Олег Козлов", 5000, limit=-10000)):
        process_account(a, 1000)  # единый код для всех типов

    print("\n=== 4. Open/Closed: кредитный счёт уходит в минус ===")
    credit = CreditAccount("Олег Козлов", 0, limit=-10000)
    credit.withdraw(7000)
    print(credit.get_info())
    try:
        credit.withdraw(5000)     # выйдет за лимит -10000
    except ValueError as e:
        print(f"Ошибка: {e}")

    print("\n=== 5. Dependency Inversion: сервис работает через абстракцию ===")
    for a in (acc, sav, credit):
        AccountSevice(account=a, logger=logger).report()