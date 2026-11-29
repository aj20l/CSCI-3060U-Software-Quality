import pytest

from TransactionProcessor import FailedTransactionLogger
import Codes as Code

class TestFailedTransactionLogger:
    def test__init__(self):
        logger = FailedTransactionLogger()
        assert logger.failed_transactions == []

    def test_log_failure(self, capsys):
        transaction = "04 Celeste                   seller01        buyer01         050.00"
        reason = "Insufficient funds"
        expected = f"{Code.ERROR_PREFIX}Transaction '{transaction}' failed - Reason: {reason}"

        logger = FailedTransactionLogger()
        logger.log_failure(transaction, reason)
        captured = capsys.readouterr()

        assert logger.failed_transactions == [expected]
        assert captured.out.strip() == expected

    def test_log_fatal_error(self, capsys):
        error_type = "Fatal Error"
        reason = "Corrupt file format"
        filename = "currentaccounts.txt"
        expected = f"{Code.ERROR_PREFIX}{error_type} - {reason} (File: '{filename}')"

        logger = FailedTransactionLogger()

        with pytest.raises(SystemExit) as exc_info:
            logger.log_fatal_error(error_type, reason, filename)

        captured = capsys.readouterr()

        assert exc_info.value.code == 1
        assert logger.failed_transactions == [expected]
        assert captured.out.strip() == expected