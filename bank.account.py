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