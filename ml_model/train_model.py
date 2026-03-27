import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib

print("🧠 F1 XGBoost Modell Tanítása Indul...")

# 1. Adatok betöltése
df = pd.read_csv('f1_training_data.csv')

# Szűrjük ki a Safety Car köröket és a boxkiállásokat (ahol irreálisan lassú a kör, pl. 120 másodperc felett)
# Egy átlagos kör Bahreinben/Abu Dhabiban kb. 80-100 másodperc.
df_clean = df[df['lap_duration'] < 110].copy()

# 2. Bemeneti változók (Features) és Célváltozó (Target) kiválasztása
# Bemenet: Gumi kora és a gumi típusa (compound)
X = df_clean[['current_tire_age', 'compound']]

# A gépi tanulás nem érti azt a szót, hogy "SOFT". Át kell alakítanunk 0-1 oszlopokká (One-Hot Encoding)
X = pd.get_dummies(X, columns=['compound'], drop_first=True)

# Cél: Köridő másodpercben
y = df_clean['lap_duration']

# 3. Tanító és Teszt halmazra bontás (80% tanítás, 20% tesztelés)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. XGBoost Modell inicializálása és betanítása
print(f"⚙️ Tanítás {len(X_train)} kör alapján...")
model = xgb.XGBRegressor(
    n_estimators=100,      # Hány "fát" építsen
    learning_rate=0.1,     # Tanulási sebesség
    max_depth=5,           # Fák maximális mélysége
    random_state=42
)

model.fit(X_train, y_train)

# 5. Predikció és Értékelés a teszt adatokon
y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
print("✅ Tanítás kész!")
print(f"📊 Modell Átlagos Abszolút Hibája (MAE): {mae:.3f} másodperc")
print("(Ez azt jelenti, hogy a gép átlagosan ennyit téved egy köridő megtippelésekor)")

# 6. Modell lementése későbbi használatra (A FastAPI ezt fogja betölteni!)
model_filename = 'xgboost_f1_model.pkl'
joblib.dump(model, model_filename)

# Mentsük le a bemeneti oszlopok neveit is, hogy az API tudja, milyen formátumot vár a modell
columns_filename = 'model_columns.pkl'
joblib.dump(list(X.columns), columns_filename)

print(f"💾 Modell elmentve: {model_filename}")