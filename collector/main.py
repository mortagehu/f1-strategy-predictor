import requests
import os
import psycopg2
from datetime import datetime

# Adatbázis kapcsolati adatok (amiket a docker-compose-ban megadtunk)
DB_HOST = os.getenv("DB_HOST", "localhost") 
DB_PORT = os.getenv("DB_PORT", "5435") # Vagy 5433, ha azt állítottad be korábban
DB_NAME = os.getenv("DB_NAME", "f1_telemetry")
DB_USER = os.getenv("DB_USER", "f1user")
DB_PASS = os.getenv("DB_PASS", "f1password")

# OpenF1 API alap URL
BASE_URL = "https://api.openf1.org/v1"

def get_db_connection():
    """Létrehozza a kapcsolatot a PostgreSQL adatbázissal."""
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    return conn

def fetch_and_store_laps(session_key):
    """Lekéri a köridőket egy adott futamhoz és elmenti a DB-be."""
    print(f"🔄 Köridők letöltése a {session_key} azonosítójú futamhoz...")
    
    # API hívás
    response = requests.get(f"{BASE_URL}/laps?session_key={session_key}")
    
    if response.status_code != 200:
        print(f"❌ Hiba az API hívásnál: {response.status_code}")
        return

    laps_data = response.json()
    print(f"✅ {len(laps_data)} db köradat sikeresen letöltve. Mentés az adatbázisba...")

    # Csatlakozás az adatbázishoz
    conn = get_db_connection()
    cursor = conn.cursor()

    # Adatok beillesztése (Insert)
    insert_query = """
        INSERT INTO laps (time, session_key, driver_number, lap_number, lap_duration, is_pit_out_lap)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    inserted_count = 0
    for lap in laps_data:
        # Csak azokat a köröket mentjük, amiknek van mérhető ideje (lap_duration) és kezdési ideje
        if lap.get('lap_duration') is not None and lap.get('date_start') is not None:
            try:
                cursor.execute(insert_query, (
                    lap['date_start'],     # Ez lesz az időbélyeg (time)
                    lap['session_key'],
                    lap['driver_number'],
                    lap['lap_number'],
                    lap['lap_duration'],
                    lap.get('is_pit_out_lap', False) # Ha nincs megadva, legyen False
                ))
                inserted_count += 1
            except Exception as e:
                print(f"⚠️ Hiba egy sor beszúrásánál: {e}")
                conn.rollback() # Ha hiba van, visszavonjuk a tranzakciót az adott sornál

    # Változások mentése és kapcsolat lezárása
    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"🚀 Sikeresen elmentve {inserted_count} db köridő az adatbázisba!")

def fetch_and_store_stints(session_key):
    """Lekér a stinteket egy adott futamhoz és elmenti a DB-be."""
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
            print(f"⚠️ Hiba egy stint beszúrásánál: {repr(e)}") # A repr() kiírja a pontos hiba okát
            conn.rollback()


    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"🚀 Sikeresen elmentve {inserted_count} db etap az adatbázisba!")


if __name__ == "__main__":
    # 9158 = 2023 Abu Dhabi Grand Prix (Race)
    # Ez egy jó teszt futam, mert biztosan tele van adatokkal.
    TEST_SESSION_KEY = 9158 
    
    print("🏁 F1 Collector Service Elindult!")
    fetch_and_store_laps(TEST_SESSION_KEY)
    fetch_and_store_stints(TEST_SESSION_KEY)
    print("🏁 F1 Collector Service Leállt.")