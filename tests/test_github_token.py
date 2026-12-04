# -*- coding: utf-8 -*-

"""
Tests of renewing an expired GitHub token in burst/burst.py; run with: python -m pytest tests
"""

import os
import sys
import types

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, ROOT)
sys.path.insert(1, os.path.join(ROOT, 'resources', 'site-packages'))

SETTINGS = {}


class _Addon(object):
    def __init__(self, id=None):
        pass

    def getAddonInfo(self, key):
        return ROOT if key == 'path' else os.path.join(ROOT, 'tests', '__pycache__', 'profile')

    def getSetting(self, key):
        return ''

    def getLocalizedString(self, key):
        return ''


for name in ('xbmc', 'xbmcaddon', 'xbmcvfs', 'xbmcgui', 'elementum', 'elementum.provider'):
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules['xbmcaddon'].Addon = _Addon
sys.modules['xbmcvfs'].translatePath = lambda path: path
sys.modules['xbmc'].translatePath = lambda path: path
provider = sys.modules['elementum.provider']
provider.log = types.SimpleNamespace(debug=lambda *a: None, info=lambda *a: None, error=lambda *a: None, warning=lambda *a: None)
provider.get_setting = lambda key, converter=str, choices=None: SETTINGS.get(key, converter())
provider.set_setting = SETTINGS.__setitem__
provider.append_headers = lambda *a: None

from burst import burst  # noqa: E402


class _Resp(object):
    def __init__(self, status, data=None):
        self.status_code, self.data, self.text = status, data, ''

    def json(self):
        return self.data


@pytest.fixture
def github(monkeypatch):
    """ GitHub accepts only token NEW, and renews refresh token R1 to NEW and R2 """
    sent = []
    SETTINGS.clear()
    SETTINGS.update(cookie_sync_token='OLD', cookie_sync_refresh_token='R1')
    monkeypatch.setattr(burst, 'cookie_sync_token', 'OLD')

    def request(method, url, headers=None, **kwargs):
        sent.append(headers['Authorization'])
        return _Resp(200 if headers['Authorization'] == 'Bearer NEW' else 401, {})

    def post(url, data=None, **kwargs):
        ok = data['refresh_token'] == 'R1' and 'client_secret' not in data
        return _Resp(200, {'access_token': 'NEW', 'refresh_token': 'R2'} if ok else {'error': 'bad_refresh_token'})

    monkeypatch.setattr(burst.requests, 'request', request)
    monkeypatch.setattr(burst.requests, 'post', post)
    return sent


def test_expired_token_is_renewed_and_request_repeated(github):
    assert burst.github_request('GET', 'https://api.github.com/gists').status_code == 200
    assert github == ['Bearer OLD', 'Bearer NEW']
    assert SETTINGS == {'cookie_sync_token': 'NEW', 'cookie_sync_refresh_token': 'R2'}
    assert burst.cookie_sync_token == 'NEW'


def test_no_refresh_token_asks_to_sign_in_again(github):
    SETTINGS['cookie_sync_refresh_token'] = ''
    with pytest.raises(Exception, match='sign in with GitHub again'):
        burst.github_request('GET', 'https://api.github.com/gists')
    assert SETTINGS['cookie_sync_token'] == 'OLD'


def test_failed_refresh_asks_to_sign_in_again(github):
    SETTINGS['cookie_sync_refresh_token'] = 'USED'
    with pytest.raises(Exception, match='sign in with GitHub again'):
        burst.github_request('GET', 'https://api.github.com/gists')
