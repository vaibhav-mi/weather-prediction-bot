"""Simple API key manager: stores hashed keys with per-key salt and supports revocation.

Storage: `secrets/api_keys.json` (created if missing)

Functions:
 - verify_key(plain_key) -> (bool, key_id)
 - add_key(plain_key, label=None) -> key_id
 - revoke_key(key_id) -> bool
 - list_keys() -> list of entries (without revealing hashes)
 - migrate_from_env(keys_csv)

Uses PBKDF2-HMAC-SHA256 for hashing.
"""
import json
import os
import secrets
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple, List, Dict

STORE_PATH = Path(__file__).resolve().parent.parent / 'secrets' / 'api_keys.json'
STORE_PATH.parent.mkdir(parents=True, exist_ok=True)

ITERATIONS = 200_000
SALT_BYTES = 16


def _hash_key(key: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac('sha256', key.encode('utf-8'), salt, ITERATIONS)
    return dk.hex()


def _load_store() -> Dict:
    if not STORE_PATH.exists():
        return {'keys': []}
    with open(STORE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def _save_store(store: Dict):
    with open(STORE_PATH, 'w', encoding='utf-8') as f:
        json.dump(store, f, indent=2)


def add_key(plain_key: str, label: Optional[str] = None) -> str:
    store = _load_store()
    salt = secrets.token_bytes(SALT_BYTES)
    key_hash = _hash_key(plain_key, salt)
    key_id = secrets.token_hex(8)
    entry = {
        'id': key_id,
        'label': label,
        'salt': salt.hex(),
        'hash': key_hash,
        'active': True,
        'created_at': datetime.utcnow().isoformat()
    }
    store['keys'].append(entry)
    _save_store(store)
    return key_id


def verify_key(plain_key: str) -> Tuple[bool, Optional[str]]:
    store = _load_store()
    for entry in store.get('keys', []):
        if not entry.get('active', False):
            continue
        salt = bytes.fromhex(entry['salt'])
        expected = entry['hash']
        candidate = _hash_key(plain_key, salt)
        if secrets.compare_digest(candidate, expected):
            return True, entry['id']
    return False, None


def revoke_key(key_id: str) -> bool:
    store = _load_store()
    for entry in store.get('keys', []):
        if entry['id'] == key_id:
            entry['active'] = False
            entry['revoked_at'] = datetime.utcnow().isoformat()
            _save_store(store)
            return True
    return False


def list_keys() -> List[Dict]:
    store = _load_store()
    result = []
    for entry in store.get('keys', []):
        result.append({
            'id': entry['id'],
            'label': entry.get('label'),
            'active': entry.get('active', False),
            'created_at': entry.get('created_at'),
            'revoked_at': entry.get('revoked_at')
        })
    return result


def migrate_from_env(keys_csv: str) -> List[str]:
    """Migrate comma-separated plain keys from environment into the hashed store.

    Returns list of key ids added (skips keys already present).
    """
    if not keys_csv:
        return []
    added = []
    plain_keys = [k.strip() for k in keys_csv.split(',') if k.strip()]
    store = _load_store()
    # Build a set of existing hashes for quick check
    existing_hashes = { (e['salt'], e['hash']) for e in store.get('keys', []) }
    for pk in plain_keys:
        # Skip if already present
        ok, _ = verify_key(pk)
        if ok:
            continue
        salt = secrets.token_bytes(SALT_BYTES)
        h = _hash_key(pk, salt)
        key_id = secrets.token_hex(8)
        entry = {
            'id': key_id,
            'label': 'migrated',
            'salt': salt.hex(),
            'hash': h,
            'active': True,
            'created_at': datetime.utcnow().isoformat()
        }
        store['keys'].append(entry)
        added.append(key_id)
    if added:
        _save_store(store)
    return added


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--add', help='Add plain key')
    parser.add_argument('--revoke', help='Revoke key id')
    parser.add_argument('--migrate', help='Migrate comma-separated keys')
    args = parser.parse_args()
    if args.list:
        print(list_keys())
    if args.add:
        print('Added key id:', add_key(args.add))
    if args.revoke:
        print('Revoked:', revoke_key(args.revoke))
    if args.migrate:
        print('Migrated:', migrate_from_env(args.migrate))
