import pytest
from app.services.finance import get_finance_summary
from app.models.transaction import Transaction
from datetime import date

def test_finance_summary_calculation(db_session):
    # Setup test data
    t1 = Transaction(amount=1000, type="income", category="Salary", date=date(2024, 1, 1), user_id=1)
    t2 = Transaction(amount=200, type="expense", category="Food", date=date(2024, 1, 2), user_id=1)
    
    db_session.add_all([t1, t2])
    db_session.commit()
    
    summary = get_finance_summary(db_session, user_id=1)
    assert summary["total_income"] == 1000
    assert summary["total_expenses"] == 200

def test_finance_summary_empty_db(db_session):
    summary = get_finance_summary(db_session, user_id=999)
    assert summary["total_income"] == 0
