from features.company_data.mongodb import companies, job_roles
def get_companies():
    """Fetch all company records from MongoDB."""
    return list(companies.find({}, {"_id": 0}))

def get_company_by_name(company_name):
    """Fetch one company using its name."""
    return companies.find_one(
        {
            "$or": [
                {"firm": company_name},
                {"company_name": company_name},
                {"name": company_name}
            ]
        },
        {"_id": 0}
    )

def get_job_roles():
    """Fetch all job-role records from MongoDB."""
    return list(job_roles.find({}, {"_id": 0}))