from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, name, account_number, balance=0):
        self.__balance = balance
        self.account_number = account_number
        self.name = name

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, value):
        self.__balance = value

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = " ".join(value.strip().upper().split())

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

class SavingsAccount(BaseAccount):
    def __init__(self, name, account_number, interest_rate, balance=0):
        super().__init__(name, account_number, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            raise ValueError("Số dư không đủ!")

        self._set_balance(self.balance - total)
        return fee

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest

class CreditAccount(BaseAccount):
    def __init__(self, name, account_number, credit_limit, balance=0):
        super().__init__(name, account_number, balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if self.balance - amount < -self.credit_limit:
            raise ValueError(
                "Vượt quá hạn mức thấu chi cho phép"
            )

        self._set_balance(self.balance - amount)

class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            return amount * 0.01
        return 0

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass

class VNPayGateway:
    def execute_pay(self, account, amount):
        print(
            f"[VNPay] Kết nối tài khoản {account.account_number}"
        )


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Viettel Money] Kết nối tài khoản {account.account_number}"
        )

def process_payment(gateway, account, amount):
    try:
        gateway.execute_pay(account, amount)
        account.withdraw(amount)

        print("Thanh toán thành công!")
        print(f"Số dư mới: {account.balance:,.0f} VND")

    except AttributeError:
        print(
            "Cổng thanh toán không hợp lệ hoặc chưa được tích hợp"
        )

    except Exception as e:
        print("Lỗi:", e)

def print_menu():
    print("\n===== VIETCOMBANK DIGIBANK PRO =====")
    print("1. Mở tài khoản mới")
    print("2. Xem thông tin & MRO")
    print("3. Nạp / Rút tiền")
    print("4. Áp dụng lãi suất")
    print("5. So sánh & Gộp tài khoản")
    print("6. Thanh toán hóa đơn")
    print("7. Thoát")

def choose_account(accounts):
    if not accounts:
        return None

    print("\n--- DANH SÁCH TÀI KHOẢN ---")

    for i, acc in enumerate(accounts, start=1):
        print(
            f"{i}. {acc.account_number} - "
            f"{acc.name} - "
            f"{acc.balance:,.0f} VND"
        )

    try:
        idx = int(input("Chọn tài khoản: "))
        return accounts[idx - 1]
    except:
        return None

def open_account(accounts):
    print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
    print("1. Savings")
    print("2. Credit")
    print("3. Hybrid")

    choice = input("Chọn: ")

    acc_num = input(
        "Nhập số tài khoản 10 chữ số: "
    ).strip()

    if not BaseAccount.validate_account_number(acc_num):
        print("Số tài khoản không hợp lệ!")
        return None

    name = input("Nhập tên: ")

    try:
        if choice == "1":
            rate = float(input("Lãi suất: "))
            acc = SavingsAccount(name, acc_num, rate)

        elif choice == "2":
            limit = float(input("Hạn mức tín dụng: "))
            acc = CreditAccount(name, acc_num, limit)

        elif choice == "3":
            rate = float(input("Lãi suất: "))
            acc = HybridAccount(name, acc_num, rate)

        else:
            print("Lựa chọn không hợp lệ")
            return None

        accounts.append(acc)

        print("\nMở tài khoản thành công!")
        print("Chủ tài khoản:", acc.name)

        return acc

    except ValueError:
        print("Dữ liệu không hợp lệ")
        return None

def show_account_info(current_account):
    if current_account is None:
        print("Chưa có tài khoản.")
        return

    print("\n--- THÔNG TIN TÀI KHOẢN ---")
    print("Loại:", type(current_account).__name__)
    print("Ngân hàng:", current_account.bank_name)
    print("Số TK:", current_account.account_number)
    print("Chủ TK:", current_account.name)
    print(f"Số dư: {current_account.balance:,.0f} VND")

    print("\nMRO:")

    for cls in type(current_account).__mro__:
        print(cls.__name__)

def transaction(current_account):
    if current_account is None:
        print("Chưa có tài khoản.")
        return

    print("\n1. Nạp tiền")
    print("2. Rút tiền")

    action = input("Chọn: ")

    try:
        amount = float(
            input("Nhập số tiền: ").replace(",", "")
        )

        if action == "1":
            current_account.deposit(amount)

            if isinstance(
                current_account,
                DigitalPremiumMixin
            ):
                cashback = current_account.cashback_reward(
                    amount
                )

                if cashback:
                    current_account.deposit(cashback)

                    print(
                        f"Hoàn tiền: "
                        f"{cashback:,.0f} VND"
                    )

            print("Nạp thành công!")

        elif action == "2":
            if isinstance(
                current_account,
                SavingsAccount
            ):
                fee = current_account.withdraw(amount)

                print(
                    f"Phí phạt: {fee:,.0f} VND"
                )
            else:
                current_account.withdraw(amount)

            print("Rút thành công!")

        print(
            f"Số dư hiện tại: "
            f"{current_account.balance:,.0f} VND"
        )

    except Exception as e:
        print("Lỗi:", e)

def apply_interest(current_account):
    if current_account is None:
        print("Chưa có tài khoản.")
        return

    if not isinstance(current_account, SavingsAccount):
        print(
            "Tài khoản hiện tại không hỗ trợ tính lãi."
        )
        return

    interest = current_account.apply_interest()

    print(
        f"Lãi nhận được: {interest:,.0f} VND"
    )
    print(
        f"Số dư mới: {current_account.balance:,.0f} VND"
    )

def compare_accounts(accounts, current_account):
    if len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản.")
        return

    other = choose_account(accounts)

    if other is None or other == current_account:
        return

    print("\n--- KẾT QUẢ ---")

    if current_account < other:
        print(
            "Tài khoản hiện tại nhỏ hơn "
            "tài khoản đối ứng."
        )
    else:
        print(
            "Tài khoản hiện tại không nhỏ hơn "
            "tài khoản đối ứng."
        )

    print(
        f"Tổng số dư: "
        f"{current_account + other:,.0f} VND"
    )

def bill_payment(current_account):
    if current_account is None:
        print("Chưa có tài khoản.")
        return

    print("\n1. VNPay")
    print("2. Viettel Money")

    choice = input("Chọn cổng: ")

    amount = float(
        input("Nhập số tiền hóa đơn: ")
        .replace(",", "")
    )

    if choice == "1":
        gateway = VNPayGateway()

    elif choice == "2":
        gateway = ViettelMoneyGateway()

    else:
        gateway = object()

    process_payment(
        gateway,
        current_account,
        amount
    )

def main():
    accounts = []
    current_account = None

    while True:
        print_menu()

        choice = input(
            "\nChọn chức năng (1-7): "
        ).strip()

        if choice == "1":
            acc = open_account(accounts)

            if acc:
                current_account = acc

        elif choice == "2":
            show_account_info(current_account)

        elif choice == "3":
            transaction(current_account)

        elif choice == "4":
            apply_interest(current_account)

        elif choice == "5":
            compare_accounts(
                accounts,
                current_account
            )

        elif choice == "6":
            bill_payment(current_account)

        elif choice == "7":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ.")

if __name__ == "__main__":
    main()