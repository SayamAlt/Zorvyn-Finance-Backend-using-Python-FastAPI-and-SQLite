from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from app.db.database import get_db
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate, TransactionOut, TransactionUpdate
from app.services.auth import get_current_user, check_role
from app.models.user import User

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post("/", response_model=TransactionOut)
def create_transaction(
    transaction: TransactionCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(check_role(["admin"]))
):
    new_transaction = Transaction(**transaction.model_dump(), user_id=current_user.id)
    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)
    return new_transaction

@router.get("/", response_model=List[TransactionOut])
def read_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # All roles can view
    type: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
):
    query = db.query(Transaction)
    
    # Non-admins can only see their own transactions OR If they are Analysts, they can see all? 
    # Requirement says Analysts can view records and apply filters.
    if current_user.role == "viewer":
         query = query.filter(Transaction.user_id == current_user.id)
    # For now, let's assume Analyst and Admin see all, Viewer sees only own.

    if type:
        query = query.filter(Transaction.type == type)
    if category:
        query = query.filter(Transaction.category == category)
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    
    return query.all()

@router.put("/{tx_id}", response_model=TransactionOut)
def update_transaction(
    tx_id: int, 
    tx_update: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_role(["admin"]))
):
    db_tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not db_tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    for key, value in tx_update.model_dump(exclude_unset=True).items():
        setattr(db_tx, key, value)
    
    db.commit()
    db.refresh(db_tx)
    return db_tx

@router.delete("/{tx_id}")
def delete_transaction(
    tx_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(check_role(["admin"]))
):
    db_tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not db_tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    db.delete(db_tx)
    db.commit()
    return {"detail": "Transaction deleted"}
