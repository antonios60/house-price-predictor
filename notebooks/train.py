import pandas as pd
import numpy as np
import re
import json
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor

print("1. جاري تحميل البيانات...")
df = pd.read_csv("notebooks/data/house_prices.csv")

print("2. جاري تنظيف البيانات وترشيح الأعمدة...")
def parse_amount(x):
    if not isinstance(x, str): return None
    x = x.strip().lower()
    try:
        if "lac" in x:
            return float(re.sub(r'[^0-9.]', '', x.split("lac")[0])) * 100000
        elif "cr" in x:
            return float(re.sub(r'[^0-9.]', '', x.split("cr")[0])) * 10000000
        else:
            clean_str = re.sub(r'[^0-9.]', '', x)
            return float(clean_str) if clean_str else None
    except Exception: return None

df['price_clean'] = df['Amount (in rupees)'].apply(parse_amount)
df = df.dropna(subset=['price_clean'])

def parse_area(x):
    if not isinstance(x, str): return None
    x = x.strip().lower()
    try:
        nums = re.findall(r"[-+]?\d*\.\d+|\d+", x)
        if not nums: return None
        val = float(nums[0])
        return val * 10.764 if ("sqm" in x or "sq m" in x) else val
    except Exception: return None

df['carpet_area_sqft'] = df['Carpet Area'].apply(parse_area)
df['carpet_area_sqft'] = df['carpet_area_sqft'].fillna(df['Super Area'].apply(parse_area))
df = df.dropna(subset=['carpet_area_sqft'])

def parse_floor(x):
    if not isinstance(x, str): return 0
    x = x.strip().lower()
    if 'ground' in x: return 0
    if 'basement' in x: return -1
    nums = re.findall(r'\d+', x)
    return int(nums[0]) if nums else 0

df['floor_num'] = df['Floor'].apply(parse_floor)

for col in ['Bathroom', 'Balcony']:
    df[col] = pd.to_numeric(df[col].astype(str).str.extract(r'(\d+)')[0], errors='coerce').fillna(0)

top_locations = df['location'].value_counts().head(50).index.tolist()
df['location_grouped'] = df['location'].apply(lambda x: x if x in top_locations else 'other')

df['price_per_sqft'] = df['price_clean'] / df['carpet_area_sqft']
p1, p99 = df['price_per_sqft'].quantile(0.01), df['price_per_sqft'].quantile(0.99)
df = df[(df['price_per_sqft'] >= p1) & (df['price_per_sqft'] <= p99)]

print("3. جاري تدريب نموذج Machine Learning...")
numeric_features = ["carpet_area_sqft", "floor_num", "Bathroom", "Balcony"]
categorical_features = ["location_grouped", "Furnishing", "Transaction", "Ownership", "facing"]

preprocessor = ColumnTransformer([
    ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric_features),
    ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical_features)
])

X = df[numeric_features + categorical_features].rename(columns={'Bathroom': 'bathroom', 'Balcony': 'balcony'})
y = np.log1p(df["price_clean"])

rf_model = Pipeline([
    ("prep", preprocessor),
    ("reg", RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1))
])
rf_model.fit(X, y)

print("4. جاري حفظ النموذج وقائمة المناطق...")
joblib.dump(rf_model, "backend/models/house_price.pkl")
json.dump(sorted(df["location_grouped"].unique().tolist()), open("notebooks/locations.json", "w"))

import re
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score


def parse_amount(val):
    """Parses currency strings like '42 Lac' or '1.40 Cr' into numeric floats."""
    if pd.isna(val) or not isinstance(val, str):
        return None
    val = val.strip().lower()
    try:
        if "lac" in val:
            num = float(re.sub(r'[^0-9.]', '', val.split("lac")[0]))
            return num * 100_000
        elif "cr" in val:
            num = float(re.sub(r'[^0-9.]', '', val.split("cr")[0]))
            return num * 10_000_000
        else:
            clean_num = re.sub(r'[^0-9.]', '', val)
            return float(clean_num) if clean_num else None
    except Exception:
        return None


def parse_area(val):
    """Extracts square footage area from strings like '500 sqft' or '50 sqm'."""
    if pd.isna(val) or not isinstance(val, str):
        return None
    val = val.strip().lower()
    try:
        nums = re.findall(r"[-+]?\d*\.\d+|\d+", val)
        if not nums:
            return None
        area = float(nums[0])
        if "sqm" in val or "sq m" in val:
            return area * 10.764  # Convert sqm to sqft
        return area
    except Exception:
        return None


def parse_floor(val):
    """Extracts numeric floor integer from strings like '10 out of 11' or 'Ground out of 7'."""
    if pd.isna(val) or not isinstance(val, str):
        return 0
    val = val.strip().lower()
    if "ground" in val:
        return 0
    if "basement" in val:
        return -1
    nums = re.findall(r'\d+', val)
    return int(nums[0]) if nums else 0


def preprocess_data(csv_path: str) -> pd.DataFrame:
    """Loads raw dataset, performs string parsing, feature cleaning, and outlier filtering."""
    print("[+] Loading dataset...")
    df = pd.read_csv(csv_path)

    # Detect amount column dynamically based on schema
    amount_col = [c for c in df.columns if 'amount' in c.lower()][0]

    print("[+] Cleaning target variable (Amount / Price)...")
    df['price_clean'] = df[amount_col].apply(parse_amount)
    df = df.dropna(subset=['price_clean'])

    print("[+] Parsing structural features (Area, Floor, Rooms)...")
    df['carpet_area_sqft'] = df['Carpet Area'].apply(parse_area)
    if 'Super Area' in df.columns:
        df['carpet_area_sqft'] = df['carpet_area_sqft'].fillna(df['Super Area'].apply(parse_area))
    df = df.dropna(subset=['carpet_area_sqft'])

    df['floor_num'] = df['Floor'].apply(parse_floor)

    for col in ['Bathroom', 'Balcony']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col].astype(str).str.extract(r'(\d+)')[0], errors='coerce').fillna(0)
        else:
            df[col] = 0

    df = df.rename(columns={'Bathroom': 'bathroom', 'Balcony': 'balcony'})

    print("[+] Handling high-cardinality location feature...")
    top_locations = df['location'].value_counts().head(50).index.tolist()
    df['location_grouped'] = df['location'].apply(lambda x: str(x) if str(x) in top_locations else 'other')

    print("[+] Removing price-per-sqft outliers...")
    df['price_per_sqft'] = df['price_clean'] / df['carpet_area_sqft']
    p1, p99 = df['price_per_sqft'].quantile(0.01), df['price_per_sqft'].quantile(0.99)
    df = df[(df['price_per_sqft'] >= p1) & (df['price_per_sqft'] <= p99)]

    return df


def train_and_evaluate(df: pd.DataFrame):
    """Builds preprocessing pipeline, trains RandomForestRegressor, and reports test set performance."""
    numeric_features = ["carpet_area_sqft", "floor_num", "bathroom", "balcony"]
    categorical_features = ["location_grouped", "Furnishing", "Transaction", "Ownership", "facing"]

    for col in categorical_features:
        if col not in df.columns:
            df[col] = "Unspecified"

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", Pipeline([
                ("impute", SimpleImputer(strategy="median")),
                ("scale", StandardScaler())
            ]), numeric_features),
            ("cat", Pipeline([
                ("impute", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore"))
            ]), categorical_features)
        ]
    )

    X = df[numeric_features + categorical_features]
    y = np.log1p(df["price_clean"])  # Log transform to normalize target

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("[+] Building and training model pipeline...")
    model_pipeline = Pipeline([
        ("prep", preprocessor),
        ("reg", RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1))
    ])

    model_pipeline.fit(X_train, y_train)

    print("[+] Model Evaluation Metrics (Test Set):")
    preds_log = model_pipeline.predict(X_test)
    preds_actual = np.expm1(preds_log)
    y_test_actual = np.expm1(y_test)

    print(f"    * MAE:  ₹{mean_absolute_error(y_test_actual, preds_actual):,.2f}")
    print(f"    * RMSE: ₹{root_mean_squared_error(y_test_actual, preds_actual):,.2f}")
    print(f"    * R2:   {r2_score(y_test_actual, preds_actual):.4f}")

    return model_pipeline, df['location_grouped'].unique().tolist()


if __name__ == "__main__":
    DATA_PATH = "notebooks/data/house_prices.csv"
    
    cleaned_df = preprocess_data(DATA_PATH)
    model, locations_list = train_and_evaluate(cleaned_df)

    print("[+] Saving model pipeline and location configurations...")
    joblib.dump(model, "backend/models/house_price.pkl")
    with open("notebooks/locations.json", "w") as f:
        json.dump(sorted(locations_list), f)

    print(" Artifacts successfully created: 'backend/models/house_price.pkl' and 'notebooks/locations.json'")