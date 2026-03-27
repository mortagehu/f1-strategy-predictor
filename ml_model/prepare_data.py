import pandas as pd
from sqlalchemy import create_engine


engine = create_engine('postgresql://f1user:f1password@127.0.0.1:5435/f1_telemetry')

print("🔄 Adatok letöltése az adatbázisból...")
df_laps = pd.read_sql("SELECT * FROM laps", engine)
df_stints = pd.read_sql("SELECT * FROM stints", engine)


print(f"Körök száma: {len(df_laps)}, Etapok (stints) száma: {len(df_stints)}")


print("⚙️ Feature Engineering folyamatban...")


df_laps = df_laps.sort_values(by=['session_key', 'driver_number', 'lap_number'])


def merge_laps_and_stints(laps, stints):
   
    merged = pd.merge(laps, stints, on=['session_key', 'driver_number'], how='left')
    
    
    valid_stints = merged[merged['lap_number'] >= merged['lap_start']]
    
    
    idx = valid_stints.groupby(['session_key', 'driver_number', 'lap_number'])['stint_number'].transform(max) == valid_stints['stint_number']
    final_df = valid_stints[idx].copy()
    
    return final_df

df_final = merge_laps_and_stints(df_laps, df_stints)


df_final['current_tire_age'] = (df_final['lap_number'] - df_final['lap_start']) + df_final['tyre_age_at_start']

print("✅ Adatok sikeresen egyesítve!")
print(df_final[['driver_number', 'lap_number', 'compound', 'current_tire_age', 'lap_duration']].head(10))


df_final.to_csv('f1_training_data.csv', index=False)
print("💾 Kész adathalmaz elmentve: f1_training_data.csv")