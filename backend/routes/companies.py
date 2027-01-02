from fastapi import APIRouter, HTTPException
from backend.database import get_companies, get_company_by_name
router = APIRouter(prefix="/companies", tags=["Companies"])
@router.get("/")
def get_all_companies():
    try:
        return get_companies()
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

@router.get("/{company_name}")
def get_company(company_name: str):
    try:
        company = get_company_by_name(company_name)
        if company is None:
            raise HTTPException(status_code=404, detail="Company not found.")
        return company
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


