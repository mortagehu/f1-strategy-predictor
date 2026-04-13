import requests
import os
import psycopg2
import time
from datetime import datetime


DB_HOST = os.getenv("DB_HOST", "localhost") 
DB_PORT = os.getenv("DB_PORT", "5435") 
DB_NAME = os.getenv("DB_NAME", "f1_telemetry")
DB_USER = os.getenv("DB_USER", "f1user")
DB_PASS = os.getenv("DB_PASS", "f1password")


BASE_URL = "https://api.openf1.org/v1"

def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    return conn

def fetch_and_store_laps(session_key):
    
    print(f"🔄 Köridők letöltése a {session_key} azonosítójú futamhoz...")
    
   
    response = requests.get(f"{BASE_URL}/laps?session_key={session_key}")
    
    if response.status_code != 200:
        print(f"❌ Hiba az API hívásnál: {response.status_code}")
        return

    laps_data = response.json()
    print(f"✅ {len(laps_data)} db köradat sikeresen letöltve. Mentés az adatbázisba...")

    
    conn = get_db_connection()
    cursor = conn.cursor()

   
    insert_query = """
        INSERT INTO laps (time, session_key, driver_number, lap_number, lap_duration, is_pit_out_lap)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    inserted_count = 0
    for lap in laps_data:
       
        if lap.get('lap_duration') is not None and lap.get('date_start') is not None:
            try:
                cursor.execute(insert_query, (
                    lap['date_start'],     
                    lap['session_key'],
                    lap['driver_number'],
                    lap['lap_number'],
                    lap['lap_duration'],
                    lap.get('is_pit_out_lap', False) 
                ))
                inserted_count += 1
            except Exception as e:
                print(f"⚠️ Hiba egy sor beszúrásánál: {e}")
                conn.rollback() 

    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"🚀 Sikeresen elmentve {inserted_count} db köridő az adatbázisba!")

def fetch_and_store_stints(session_key):
  
    print(f"🔄 Stintek letöltése a {session_key} azonosítójú futamhoz...")

    response = requests.get(f"{BASE_URL}/stints?session_key={session_key}")

    if response.status_code != 200:
        print(f"❌ Hiba az API hívásnál: {response.status_code}")
        return
    
    stints_data = response.json()
    print(f"✅ {len(stints_data)} db stintadat sikeresen letöltve. Mentés az adatbázisba...")

    conn = get_db_connection()
    cursor = conn.cursor()

    insert_query = """INSERT INTO stints (session_key, driver_number, stint_number, compound, tyre_age_at_start, lap_start)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (session_key, driver_number, stint_number) DO NOTHING;"""
    
    inserted_count = 0
    for stint in stints_data:
        try:
            cursor.execute(insert_query, (
                stint.get('session_key'),
                stint.get('driver_number'),
                stint.get('stint_number'),
                stint.get('compound', 'UNKNOWN'),
                stint.get('tyre_age_at_start', 0),
                stint.get('lap_start', 0)
            ))
            inserted_count += cursor.rowcount
        except Exception as e:
            print(f"⚠️ Hiba egy stint beszúrásánál: {repr(e)}") 
            conn.rollback()


    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"🚀 Sikeresen elmentve {inserted_count} db etap az adatbázisba!")


def fetch_sessions_for_year(year):
    
    print(f"\n📅 {year}-es futamok keresése az OpenF1 rendszerében...")
    response = requests.get(f"{BASE_URL}/sessions?year={year}&session_name=Race")
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"❌ Hiba a {year}-es futamok lekérésekor: {response.status_code}")
        return []

if __name__ == "__main__":
    print("🏁 F1 Collector Service Elindult! Adatgyűjtés megkezdése...")
    
   
    years_to_fetch = [2025]
    
    for year in years_to_fetch:
        sessions = fetch_sessions_for_year(year)
        
        for session in sessions:
            session_key = session['session_key']
            country = session.get('country_name', 'Ismeretlen pálya')
            
            print(f"\n=======================================================")
            print(f"🏎️  Feldolgozás: {year} - {country} (Session Key: {session_key})")
            print(f"=======================================================")
            
            fetch_and_store_laps(session_key)
            fetch_and_store_stints(session_key)
            
            # UDVARIASSÁGI SZÜNET: Várunk 3 másodpercet a következő futam előtt, hogy ne tiltson le az API
            print("⏳ Szünet a szerver kímélése érdekében...")
            time.sleep(3) 

    print("\n🏁 F1 Collector Service Leállt. Minden történelmi adat a helyén!")