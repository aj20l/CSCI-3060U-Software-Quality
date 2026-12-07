import Codes as Code

# helper class containig relevent data to an account
class Account:
    def __init__(self, username, privilege, credits):
        self.username = username
        self.privilege = privilege
        self.credits = credits

    # override string operator to return the relative information of the account
    def __str__(self):
        return f"{self.username.ljust(Code.USERNAME_WIDTH, " ")} {self.privilege.ljust(Code.TYPE_WIDTH, " ")} {self.credits.ljust(Code.CREDIT_WIDTH, " ")}"

    # getter for the username of the account
    def get_username(self):
        return self.username

    # getter for the accounts current credit balance of the account
    def get_credits(self):
        return self.credits

    # setter to alter the current credit balance of the account
    def set_credits(self, credits):
        self.credits = credits

# manager class for user related data processing
class UserAccountsManager:
    def __init__(self):
        self.current_accounts = []

    # slices a transactions input data to obtain needed data to load an account
    def load_account(self, data):
        offset = 0
        username = data[offset:offset + Code.USERNAME_WIDTH]
        offset += Code.USERNAME_WIDTH + 1
        privilege = data[offset:offset + Code.TYPE_WIDTH]
        offset += Code.TYPE_WIDTH + 1
        credits = data[offset:offset + Code.CREDIT_WIDTH]

        self.current_accounts.append(Account(username, privilege, credits))

    # returns an account bases of if it matches the user being searched
    def get_account(self, username):
        for account in self.current_accounts:
            if account.get_username() == username:
                return account

    # returns the list of current accounts
    def get_accounts(self):
        return self.current_accounts

    # removes an account from the matched account
    def remove_account(self, r_account):
        for index, account in enumerate(self.current_accounts):
            if account == r_account:
                self.current_accounts.pop(index)