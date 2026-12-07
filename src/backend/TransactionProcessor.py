import sys
from FileManager import FileManager
from UserAccountManager import UserAccountsManager
from GameCollectionManager import GameCollectionManager
from AvailableGamesManager import AvailableGamesManager
import Codes as Code

# helper class structure for daily transaction data
class Transaction:
    def __init__(self, transaction):
        self.transaction = transaction[3:]
        self.code = transaction[:2]

    # override string operator to the transaction without the code
    def __str__(self):
        return f"{self.transaction}"

    # getter for the transactions defined code
    def get_code(self):
        return f"{self.code}"

# the main class that handles the backend transaction processing combining 
# the different classes used in the process
class TransactionProcessor:
    def __init__(self, data_path=Code.DATA_PATH):
        self.logger = FailedTransactionLogger()
        self.file_manager = FileManager(data_path)
        self.user_account_manager = UserAccountsManager()
        self.game_collection_manager = GameCollectionManager()
        self.available_games_manager = AvailableGamesManager()

    # helper method to run transaction processor
    def run(self):
        self.load_files()
        self.process_daily_transaction_file()
        self.write_files()

    # loads the data from the transaction, old accounts, games, and games collection file
    # before processing the daily transactions
    def load_files(self):
        for line in self.file_manager.read_file(Code.CURRENT_ACCOUNT_FILE):
            self.user_account_manager.load_account(line)

        for line in self.file_manager.read_file(Code.GAMES_COLLECTION_FILE):
            self.game_collection_manager.load_collection(line)

        for line in self.file_manager.read_file(Code.AVAILABLE_GAMES_FILE):
            self.available_games_manager.load_game(line)

    # writes to respected files after daily transactions have been processed
    def write_files(self):
        self.file_manager.write_file(Code.CURRENT_ACCOUNT_FILE, 
                                     self.user_account_manager.get_accounts())
        self.file_manager.write_file(Code.GAMES_COLLECTION_FILE, 
                                     self.game_collection_manager.get_collestions())
        self.file_manager.write_file(Code.AVAILABLE_GAMES_FILE, 
                                     self.available_games_manager.get_games())
        
    # processes data in daily transaction file
    def process_daily_transaction_file(self):
        for line in self.file_manager.read_file(Code.MERGED_DAILY_TRANSACTION_FILE):
            self.process_transactions(Transaction(line))

    # help method to process transaction
    def process_transactions(self, transaction):
        try:
            if transaction.get_code() == Code.CODE_END_OF_SESSION:
                pass
            elif transaction.get_code() == Code.CODE_CREATE:
                # processes transactions with the create code
                username = str(transaction)[:Code.USERNAME_WIDTH]
                if self.user_account_manager.get_account(username) is not None:
                    self.logger.log_failure(transaction, f"Account '{username.strip()}' already exists")
                    return
                self.user_account_manager.load_account(str(transaction))

            elif transaction.get_code() == Code.CODE_DELETE:
                # processes transactions with delete code by username
                transaction = str(transaction)
                username = transaction[:Code.USERNAME_WIDTH]
                account = self.user_account_manager.get_account(username)
                if account is None:
                    self.logger.log_failure(transaction, f"Account '{username.strip()}' does not exist")
                    return
                self.user_account_manager.remove_account(account)

            elif transaction.get_code() == Code.CODE_SELL:
                # processes transactions with sell code by
                # loading a new game with the inputted information
                self.available_games_manager.load_game(str(transaction))

            elif transaction.get_code() == Code.CODE_BUY:
                # processes transactions with buy code by
                # adding game to users collection
                self.game_collection_manager.load_collection(str(transaction))

            elif transaction.get_code() == Code.CODE_REFUND:
                # processess transaction with refund code by obtaining
                # the buyer, seller, and refund amount in the logged transaction
                transaction = str(transaction)
                offset = 0
                buyer = transaction[offset:offset + Code.USERNAME_WIDTH]
                offset += Code.USERNAME_WIDTH + 1
                seller = transaction[offset:offset + Code.USERNAME_WIDTH]
                offset += Code.USERNAME_WIDTH + 1
                refund_amount = float(transaction[offset:offset + Code.CREDIT_WIDTH])

                buyer_account = self.user_account_manager.get_account(buyer)
                seller_account = self.user_account_manager.get_account(seller)
                if buyer_account is None or seller_account is None:
                    self.logger.log_failure(transaction, "Buyer or seller account not found for refund")
                    return

                buyer_credit = float(buyer_account.get_credits()) + refund_amount
                formatted = f"{buyer_credit:.2f}".rjust(Code.CREDIT_WIDTH,"0")
                buyer_account.set_credits(formatted)

                seller_credit = float(seller_account.get_credits()) - refund_amount
                formatted = f"{seller_credit:.2f}".rjust(Code.CREDIT_WIDTH,"0")
                seller_account.set_credits(formatted)

            elif transaction.get_code() == Code.CODE_ADD_CREDIT:
                # processes transactions with add credit code
                transaction = str(transaction)
                offset = 0
                username = transaction[offset:offset + Code.USERNAME_WIDTH]
                offset += Code.USERNAME_WIDTH + 1 + Code.TYPE_WIDTH + 1
                added_credits = float(transaction[offset:offset + Code.CREDIT_WIDTH])

                account = self.user_account_manager.get_account(username)
                if account is None:
                    self.logger.log_failure(transaction, f"Account '{username.strip()}' not found")
                    return

                new_credit_amount = float(account.get_credits()) + added_credits
                formatted = f"{new_credit_amount:.2f}".rjust(Code.CREDIT_WIDTH,"0")
                account.set_credits(formatted)

            else:
                # error should show up for untracked transaction code
                self.logger.log_failure(transaction, f"Unknown transaction code '{transaction.get_code()}'")

        except (ValueError, IndexError) as e:
            self.logger.log_failure(transaction, f"Malformed transaction data ({e})")


# manager class that handles logging/outputting errors that occur
class FailedTransactionLogger:
    def __init__(self):
        self.failed_transactions = []

    # logs the failure with the related transaction and reason
    def log_failure(self, transaction, reason):
        error_message = f"{Code.ERROR_PREFIX}Transaction '{transaction}' failed - Reason: {reason}"
        self.failed_transactions.append(error_message)
        print(error_message)

    # logs fatal errors with the related error type and reason
    def log_fatal_error(self, error_type, reason, filename):
        error_message = f"{Code.ERROR_PREFIX}{error_type} - {reason} (File: '{filename}')"
        self.failed_transactions.append(error_message)
        print(error_message)
        sys.exit(1)
