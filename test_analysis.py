import numpy as np
import pandas as pd
import pytest
from analysis import Experiment, clean, split, score, X, Y, load


@pytest.fixture
def sample():
    return pd.DataFrame({'track_id': range(30), 'artists': [i//2 for i in range(30)],
                         Y: range(30), **{k: np.arange(30)/30 for k in X}})


def test_duplicate(sample):
    assert len(clean(pd.concat([sample, sample]))) == 30


def test_missing(sample):
    sample.loc[0, 'energy'] = np.nan
    assert len(clean(sample)) == 29


def test_invalid_score(sample):
    sample.loc[0, Y] = 101
    with pytest.raises(ValueError, match='popularity'):
        clean(sample)


def test_limits(sample):
    sample.loc[1, Y] = 100
    assert set([0, 100]) <= set(clean(sample)[Y])


def test_groups(sample):
    a, b = split(sample)
    assert not set(a.artists).intersection(b.artists)
    assert len(a) + len(b) == 30


def test_metrics():
    assert score([0, 2], [1, 1]) == {'MAE': 1, 'RMSE': 1, 'R2': 0}


def test_file_to_outputs(tmp_path, sample):
    path = tmp_path/'tracks.zip'
    sample.to_csv(path, index=False, compression='zip')
    stats = Experiment(3).run(load(path), tmp_path)
    assert set(stats['metrics']) == {'Mean', 'Linear', 'Forest'}
    assert len(pd.read_csv(tmp_path/'predictions.csv')) == stats['test']
    for name in ['results.json', 'mae.png']:
        assert (tmp_path/name).stat().st_size > 0
