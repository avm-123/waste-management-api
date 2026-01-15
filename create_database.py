import sqlite3
import json

def create_database():
    conn = sqlite3.connect('waste_data.db')
    cursor = conn.cursor()
    
    # Create haulers table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS haulers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        website TEXT,
        service_types TEXT,
        coverage_area TEXT,
        cities_served TEXT,
        zipcodes TEXT,
        notes TEXT
    )
    ''')
    
    # Create contracts table (municipal contracts)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS municipal_contracts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT NOT NULL,
        state TEXT NOT NULL,
        hauler_name TEXT,
        contract_start DATE,
        contract_end DATE,
        service_type TEXT,
        contract_value REAL,
        notes TEXT
    )
    ''')
    
    # Create service areas table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS service_areas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hauler_id INTEGER,
        zipcode TEXT,
        city TEXT,
        state TEXT,
        commercial BOOLEAN,
        residential BOOLEAN,
        industrial BOOLEAN,
        FOREIGN KEY (hauler_id) REFERENCES haulers (id)
    )
    ''')
    
    conn.commit()
    print("Database created successfully!")
    
    return conn

def add_sample_data(conn):
    cursor = conn.cursor()
    
    # Sample haulers data (you'll replace this with real data)
    haulers = [
        ("Waste Management Inc", "843-555-0100", "wm.com", "Commercial, Residential, Industrial", 
         "Charleston Metro", "Charleston, Mount Pleasant, North Charleston", "29401,29403,29464,29466", 
         "Largest hauler in area"),
        ("Republic Services", "843-555-0200", "republicservices.com", "Commercial, Residential",
         "Charleston Metro", "Charleston, Summerville", "29401,29485", 
         "Strong commercial presence"),
        ("Waste Pro", "843-555-0300", "wastepro.com", "Residential, Commercial",
         "Coastal SC", "Mount Pleasant, Isle of Palms", "29464,29451",
         "Growing regional player"),
        ("Charleston Waste & Recycling", "843-555-0400", "charlestonwaste.com", "Commercial",
         "Charleston County", "Charleston", "29401,29403,29407",
         "Local independent operator"),
        ("Lowcountry Waste Services", "843-555-0500", "lowcountrywaste.com", "Commercial, Industrial",
         "Greater Charleston", "North Charleston, Goose Creek", "29405,29445",
         "Specializes in construction waste"),
    ]
    
    cursor.executemany('''
        INSERT INTO haulers (name, phone, website, service_types, coverage_area, 
                           cities_served, zipcodes, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', haulers)
    
    # Sample municipal contracts
    contracts = [
        ("Charleston", "SC", "Waste Management Inc", "2020-01-01", "2025-12-31", 
         "Residential Collection", 5000000, "5-year exclusive contract"),
        ("Mount Pleasant", "SC", "Republic Services", "2019-06-01", "2026-05-31",
         "Residential Collection", 3500000, "7-year contract with 2-year extension option"),
        ("North Charleston", "SC", "Waste Management Inc", "2021-03-01", "2028-02-28",
         "Commercial & Residential", 4200000, "Long-term partnership"),
    ]
    
    cursor.executemany('''
        INSERT INTO municipal_contracts (city, state, hauler_name, contract_start, 
                                        contract_end, service_type, contract_value, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', contracts)
    
    # Sample service areas
    service_areas = [
        (1, "29401", "Charleston", "SC", True, True, False),
        (1, "29403", "Charleston", "SC", True, True, True),
        (1, "29464", "Mount Pleasant", "SC", True, True, False),
        (2, "29401", "Charleston", "SC", True, True, False),
        (2, "29485", "Summerville", "SC", True, True, False),
        (3, "29464", "Mount Pleasant", "SC", True, True, False),
        (3, "29451", "Isle of Palms", "SC", False, True, False),
        (4, "29401", "Charleston", "SC", True, False, False),
        (4, "29403", "Charleston", "SC", True, False, True),
        (5, "29405", "North Charleston", "SC", True, False, True),
        (5, "29445", "Goose Creek", "SC", True, False, True),
    ]
    
    cursor.executemany('''
        INSERT INTO service_areas (hauler_id, zipcode, city, state, commercial, 
                                  residential, industrial)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', service_areas)
    
    conn.commit()
    print(f"Added {len(haulers)} haulers, {len(contracts)} contracts, and {len(service_areas)} service areas")

if __name__ == "__main__":
    conn = create_database()
    add_sample_data(conn)
    conn.close()
    print("\nDatabase setup complete! Ready to run the API.")