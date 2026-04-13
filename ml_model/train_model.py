import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib

print("🧠 F1 XGBoost Modell Tanítása Indul...")


df = pd.read_csv('f1_training_data.csv')


df_clean = df[df['lap_duration'] < 110].copy()


X = df_clean[['current_tire_age', 'compound']]


X = pd.get_dummies(X, columns=['compound'], drop_first=True)


y = df_clean['lap_duration']


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)


print(f"⚙️ Tanítás {len(X_train)} kör alapján...")
model = xgb.XGBRegressor(
    n_estimators=100,     
    learning_rate=0.1,     
    max_depth=5,           
    random_state=42
)

model.fit(X_train, y_train)


y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
print("✅ Tanítás kész!")
print(f"📊 Modell Átlagos Abszolút Hibája (MAE): {mae:.3f} másodperc")
print("(Ez azt jelenti, hogy a gép átlagosan ennyit téved egy köridő megtippelésekor)")


model_filename = 'xgboost_f1_model.pkl'
joblib.dump(model, model_filename)


columns_filename = 'model_columns.pkl'
joblib.dump(list(X.columns), columns_filename)

print(f"💾 Modell elmentve: {model_filename}")