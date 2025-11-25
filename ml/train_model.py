# ml/train_model.py - train a RandomForest on processed features (expects features.parquet with 'label')
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import joblib, os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'processed', 'features.parquet')
OUT_MODEL = os.path.join(os.path.dirname(__file__), 'model_rf.joblib')

def main():
    if not os.path.exists(DATA_PATH):
        print('No processed features found at', DATA_PATH)
        return
    df = pd.read_parquet(DATA_PATH)
    if 'label' not in df.columns:
        print('features.parquet must contain a "label" column for supervised training')
        return
    X = df.drop(columns=['label'])
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, n_jobs=-1)
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)
    print(classification_report(y_test, preds))
    joblib.dump(clf, OUT_MODEL)
    print('Saved model to', OUT_MODEL)

if __name__ == '__main__':
    main()
