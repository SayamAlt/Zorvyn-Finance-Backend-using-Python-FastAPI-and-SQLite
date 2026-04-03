from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.transaction import Transaction
from app.schemas.transaction import FinanceSummary
from datetime import datetime, timedelta

def get_finance_summary(db: Session, user_id: int = None) -> dict:
    query = db.query(Transaction)
    if user_id:
        query = query.filter(Transaction.user_id == user_id)
    
    transactions = query.all()
    
    total_income = sum(t.amount for t in transactions if t.type == "income")
    total_expenses = sum(t.amount for t in transactions if t.type == "expense")
    balance = total_income - total_expenses
    
    category_breakdown = {}
    for t in transactions:
        category_breakdown[t.category] = category_breakdown.get(t.category, 0) + t.amount
        
    # Simple monthly totals (last 6 months)
    monthly_totals = {}
    # Optimization: This could be done with SQL group by for large datasets
    for t in transactions:
        month_key = t.date.strftime("%Y-%m")
        monthly_totals[month_key] = monthly_totals.get(month_key, 0) + (t.amount if t.type == "income" else -t.amount)

    recent_activity = sorted(transactions, key=lambda x: x.date, reverse=True)[:5]
    
    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "current_balance": balance,
        "category_breakdown": category_breakdown,
        "monthly_totals": monthly_totals,
        "recent_activity": recent_activity
    }
