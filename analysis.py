"""Spotify popularity regression. Run from the repository root."""
from pathlib import Path
import json
import urllib.request
import zipfile
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

URL = 'https://www.kaggle.com/api/v1/datasets/download/maharshipandya/-spotify-tracks-dataset'
X = 'danceability energy loudness tempo acousticness valence speechiness instrumentalness liveness duration_ms'.split()
Y = 'popularity'
SEED = 42


def load(path):
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        urllib.request.urlretrieve(URL, path)
    if not zipfile.is_zipfile(path):
        raise ValueError('Kaggle dataset.csv arşivini data/tracks.zip olarak kaydedin.')
    return pd.read_csv(path, compression='zip')


def clean(df):
    cols = ['track_id', 'artists', Y] + X
    data = df[cols].replace([np.inf, -np.inf], np.nan).dropna()
    if not data[Y].between(0, 100).all():
        raise ValueError('popularity outside [0,100]')
    return data.drop_duplicates('track_id').reset_index(drop=True)


def split(data):
    splitter = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED)
    a, b = next(splitter.split(data, groups=data.artists))
    return data.iloc[a], data.iloc[b]


def score(y, pred):
    return dict(MAE=float(mean_absolute_error(y, pred)),
                RMSE=float(np.sqrt(mean_squared_error(y, pred))),
                R2=float(r2_score(y, pred)))


class Experiment:
    def __init__(self, trees=80):
        self.models = {
            'Mean': DummyRegressor(),
            'Linear': make_pipeline(StandardScaler(), LinearRegression()),
            'Forest': RandomForestRegressor(n_estimators=trees, min_samples_leaf=5,
                                           random_state=SEED, n_jobs=2)}

    def run(self, df, out):
        data = clean(df)
        train, test = split(data)
        results = {}
        predictions = test[['track_id', Y]].copy()
        for name, model in self.models.items():
            model.fit(train[X], train[Y])
            predictions[name] = model.predict(test[X])
            results[name] = score(test[Y], predictions[name])
        out.mkdir(parents=True, exist_ok=True)
        predictions.to_csv(out/'predictions.csv', index=False)
        stats = dict(raw=len(df), valid=len(data), train=len(train), test=len(test),
                     groups=int(data.artists.nunique()), mean=float(data[Y].mean()),
                     correlations=data[X].corrwith(data[Y]).to_dict(), metrics=results)
        (out/'results.json').write_text(json.dumps(stats, indent=2), encoding='utf8')
        fig, ax = plt.subplots(figsize=(6, 2.5))
        values = [m['MAE'] for m in results.values()]
        bars = ax.barh(['Ortalama','Doğrusal','Rastgele orman'], values,
                       color=['#8392a3','#315381','#00846d'])
        ax.bar_label(bars, fmt='%.2f', padding=4)
        ax.set_xlim(0, max(values)*1.2)
        ax.set_xlabel('Ortalama mutlak hata (puan)')
        ax.spines[['top','right','left']].set_visible(False)
        fig.tight_layout()
        fig.savefig(out/'mae.png', dpi=200)
        plt.close(fig)
        return stats


if __name__ == '__main__':
    print(json.dumps(Experiment().run(load(Path('data/tracks.zip')), Path('outputs/final')), indent=2))
