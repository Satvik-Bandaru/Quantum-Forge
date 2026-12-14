import csv
import io
import math

import pytest

from backend.photons import PhotonRequest, run_photons
from test_api import client, wait_for


@pytest.mark.parametrize('t', [0, .2, .5, .9, 1])
def test_single_against_complex_paths(t):
    result = run_photons(PhotonRequest(experiment='single', transmission=t))
    for row in result['series']:
        phase = row['phase_rad']
        amplitude = t * complex(math.cos(phase), math.sin(phase)) - (1-t)
        assert row['p_10'] == pytest.approx(abs(amplitude)**2)
        assert row['p_10'] + row['p_01'] == pytest.approx(1)
        assert row['count_10'] + row['count_01'] == result['shots']


@pytest.mark.parametrize('t', [0, .25, .5, 1])
@pytest.mark.parametrize('contrast', [0, .6, 1])
def test_hom_mixture_and_conservation(t, contrast):
    config = PhotonRequest(experiment='hom', transmission=t, contrast=contrast)
    result = run_photons(config)
    assert result['series'] == run_photons(config)['series']
    for row in result['series']:
        overlap = contrast * math.exp(-row['delay_sigma']**2 / 2)
        # Mix the indistinguishable permanent with independent particles.
        expected = overlap*(2*t-1)**2 + (1-overlap)*(t**2 + (1-t)**2)
        assert row['p_11'] == pytest.approx(expected)
        assert row['p_20'] == row['p_02'] == pytest.approx(t*(1-t)*(1+overlap))
        assert row['count_11'] + row['count_20'] + row['count_02'] == config.shots
        assert row['frequency'] == row['count_11'] / config.shots


@pytest.mark.parametrize('experiment', ['hom', 'single'])
def test_photon_history_and_csv(client, experiment):
    payload = {'kind': 'photons', 'config': {'experiment': experiment, 'shots': 128}}
    response = client.post('/api/jobs', json=payload)
    assert response.status_code == 202
    run = wait_for(client, response.json()['id'])
    assert run['status'] == 'completed'
    url = '/api/history/' + run['id']
    assert client.get(url + '/export').json() == run
    rows = list(csv.DictReader(io.StringIO(client.get(url + '/export?format=csv').text)))
    assert len(rows) == 81
    if experiment == 'hom':
        assert int(rows[40]['count_11']) == 0
        assert float(rows[40]['p_20']) == .5
    else:
        assert int(rows[0]['count_10']) == 0
        assert int(rows[40]['count_10']) == 128


@pytest.mark.parametrize('bad', [{'shots': 0}, {'seed': -1}, {'contrast': 1.01},
                                 {'transmission': -.1}, {'experiment': 'laser'}])
def test_invalid_photon_config(client, bad):
    response = client.post('/api/jobs', json={'kind': 'photons', 'config': {'experiment': 'hom', **bad}})
    assert response.status_code == 422
