from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import sqlite3
from datetime import datetime

app = FastAPI(
    title="Waste Management Data API",
    description="API for waste hauler coverage and contract information",
    version="0.1.0"
)

# Enable CORS for web interface
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    conn = sqlite3.connect('waste_data.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/")
def root():
    return {
        "message": "Waste Management Data API",
        "version": "0.1.0",
        "endpoints": {
            "/haulers": "Search for waste haulers",
            "/haulers/{zipcode}": "Get haulers by zipcode",
            "/contracts": "Get municipal contracts",
            "/coverage": "Check service coverage"
        }
    }

@app.get("/haulers")
def get_haulers(
    zipcode: Optional[str] = None,
    city: Optional[str] = None,
    service_type: Optional[str] = None
):
    """
    Get list of waste haulers based on filters
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = "SELECT DISTINCT h.* FROM haulers h"
    conditions = []
    params = []
    
    if zipcode or city or service_type:
        query += " LEFT JOIN service_areas sa ON h.id = sa.hauler_id WHERE "
        
        if zipcode:
            conditions.append("sa.zipcode = ?")
            params.append(zipcode)
        
        if city:
            conditions.append("sa.city LIKE ?")
            params.append(f"%{city}%")
        
        if service_type:
            service_type = service_type.lower()
            if service_type == "commercial":
                conditions.append("sa.commercial = 1")
            elif service_type == "residential":
                conditions.append("sa.residential = 1")
            elif service_type == "industrial":
                conditions.append("sa.industrial = 1")
        
        query += " AND ".join(conditions)
    
    results = cursor.execute(query, params).fetchall()
    
    haulers = []
    for row in results:
        haulers.append({
            "id": row["id"],
            "name": row["name"],
            "phone": row["phone"],
            "website": row["website"],
            "service_types": row["service_types"],
            "coverage_area": row["coverage_area"],
            "cities_served": row["cities_served"],
            "zipcodes": row["zipcodes"],
            "notes": row["notes"]
        })
    
    conn.close()
    
    return {
        "count": len(haulers),
        "haulers": haulers
    }

@app.get("/haulers/{zipcode}")
def get_haulers_by_zipcode(zipcode: str):
    """
    Get all haulers serving a specific zipcode
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = """
    SELECT DISTINCT h.*, 
           sa.commercial, sa.residential, sa.industrial
    FROM haulers h
    JOIN service_areas sa ON h.id = sa.hauler_id
    WHERE sa.zipcode = ?
    """
    
    results = cursor.execute(query, (zipcode,)).fetchall()
    
    if not results:
        raise HTTPException(status_code=404, detail=f"No haulers found for zipcode {zipcode}")
    
    haulers = []
    for row in results:
        haulers.append({
            "name": row["name"],
            "phone": row["phone"],
            "website": row["website"],
            "services": {
                "commercial": bool(row["commercial"]),
                "residential": bool(row["residential"]),
                "industrial": bool(row["industrial"])
            },
            "notes": row["notes"]
        })
    
    conn.close()
    
    return {
        "zipcode": zipcode,
        "hauler_count": len(haulers),
        "haulers": haulers
    }

@app.get("/contracts")
def get_contracts(
    city: Optional[str] = None,
    state: Optional[str] = None,
    expiring_soon: Optional[bool] = False
):
    """
    Get municipal waste contracts
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = "SELECT * FROM municipal_contracts WHERE 1=1"
    params = []
    
    if city:
        query += " AND city LIKE ?"
        params.append(f"%{city}%")
    
    if state:
        query += " AND state = ?"
        params.append(state.upper())
    
    if expiring_soon:
        # Contracts expiring in next 12 months
        query += " AND contract_end <= date('now', '+12 months')"
    
    results = cursor.execute(query, params).fetchall()
    
    contracts = []
    for row in results:
        contracts.append({
            "city": row["city"],
            "state": row["state"],
            "hauler": row["hauler_name"],
            "start_date": row["contract_start"],
            "end_date": row["contract_end"],
            "service_type": row["service_type"],
            "contract_value": row["contract_value"],
            "notes": row["notes"]
        })
    
    conn.close()
    
    return {
        "count": len(contracts),
        "contracts": contracts
    }

@app.get("/coverage")
def check_coverage(
    zipcode: str,
    service_type: Optional[str] = Query(None, description="commercial, residential, or industrial")
):
    """
    Check which haulers provide specific service types in a zipcode
    """
    conn = get_db()
    cursor = conn.cursor()
    
    query = """
    SELECT h.name, h.phone, h.website,
           sa.commercial, sa.residential, sa.industrial
    FROM haulers h
    JOIN service_areas sa ON h.id = sa.hauler_id
    WHERE sa.zipcode = ?
    """
    params = [zipcode]
    
    if service_type:
        service_type = service_type.lower()
        if service_type == "commercial":
            query += " AND sa.commercial = 1"
        elif service_type == "residential":
            query += " AND sa.residential = 1"
        elif service_type == "industrial":
            query += " AND sa.industrial = 1"
    
    results = cursor.execute(query, params).fetchall()
    
    if not results:
        return {
            "zipcode": zipcode,
            "service_type": service_type,
            "covered": False,
            "providers": []
        }
    
    providers = []
    for row in results:
        providers.append({
            "name": row["name"],
            "phone": row["phone"],
            "website": row["website"],
            "services_offered": {
                "commercial": bool(row["commercial"]),
                "residential": bool(row["residential"]),
                "industrial": bool(row["industrial"])
            }
        })
    
    conn.close()
    
    return {
        "zipcode": zipcode,
        "service_type": service_type or "all",
        "covered": True,
        "provider_count": len(providers),
        "providers": providers
    }

@app.get("/stats")
def get_stats():
    """
    Get database statistics
    """
    conn = get_db()
    cursor = conn.cursor()
    
    hauler_count = cursor.execute("SELECT COUNT(*) FROM haulers").fetchone()[0]
    contract_count = cursor.execute("SELECT COUNT(*) FROM municipal_contracts").fetchone()[0]
    zipcode_count = cursor.execute("SELECT COUNT(DISTINCT zipcode) FROM service_areas").fetchone()[0]
    city_count = cursor.execute("SELECT COUNT(DISTINCT city) FROM service_areas").fetchone()[0]
    
    conn.close()
    
    return {
        "total_haulers": hauler_count,
        "total_contracts": contract_count,
        "zipcodes_covered": zipcode_count,
        "cities_covered": city_count
    }

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
    