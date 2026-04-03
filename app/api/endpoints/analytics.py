from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.finance import get_finance_summary
from app.services.auth import get_current_user, check_role
from app.models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/summary")
def summary(
    db: Session = Depends(get_db), 
    current_user: User = Depends(check_role(["admin", "analyst"]))
):
    # Analysts and Admins see the full picture
    return get_finance_summary(db)

@router.get("/my-summary")
def my_summary(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Viewers (and others) can see their own summary
    return get_finance_summary(db, user_id=current_user.id)
