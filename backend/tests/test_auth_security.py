from pathlib import Path
import shutil, tempfile, secrets, sys, sqlite3
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app import main

SEED = Path(__file__).resolve().parents[2] / 'database' / 'schoolos_demo_v3.sqlite'

def setup_client(monkeypatch):
    td = tempfile.TemporaryDirectory()
    target = Path(td.name) / 'auth.sqlite'
    shutil.copy2(SEED, target)
    con = sqlite3.connect(target)
    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if 'auth_sessions' in tables: con.execute('DELETE FROM auth_sessions')
    if 'auth_accounts' in tables: con.execute('DELETE FROM auth_accounts')
    con.commit(); con.close()
    monkeypatch.setattr(main, 'DB_PATH', target)
    monkeypatch.setattr(main, 'AUTH_SECRET', secrets.token_bytes(32))
    monkeypatch.setenv('SCHOOL_OS_BOOTSTRAP_SECRET', 'one-time-test-bootstrap-secret-1234567890')
    c = TestClient(main.app)
    with main.db() as con:
        school_id = con.execute('SELECT id FROM schools ORDER BY id LIMIT 1').fetchone()[0]
        parent_ids = [r[0] for r in con.execute('SELECT id FROM parents WHERE school_id=? ORDER BY id LIMIT 2', (school_id,)).fetchall()]
    accounts=[]
    for idx, parent_id in enumerate(parent_ids):
        email=f'parent{idx}@example.test'
        if idx == 0:
            resp=c.post('/api/auth/bootstrap',json={'bootstrap_secret':'one-time-test-bootstrap-secret-1234567890','email':email,'password':'correct-horse-battery-staple','role':'parent','school_id':school_id,'entity_id':parent_id})
            assert resp.status_code == 200, resp.text
        else:
            # Additional fixtures are inserted directly only in this isolated test DB;
            # production bootstrap deliberately closes after the first account.
            salt=secrets.token_bytes(16)
            digest=__import__('hashlib').scrypt(b'correct-horse-battery-staple',salt=salt,n=2**14,r=8,p=1).hex()
            with main.db() as con:
                con.execute('INSERT INTO auth_accounts(email,password_hash,role,school_id,entity_id) VALUES(?,?,?,?,?)',(email,'scrypt$'+salt.hex()+'$'+digest,'parent',school_id,parent_id))
        login=c.post('/api/auth/login',json={'email':email,'password':'correct-horse-battery-staple'})
        assert login.status_code == 200, login.text
        accounts.append((parent_id, {'Authorization':'Bearer '+login.json()['access_token']}))
    return td,c,school_id,accounts

def test_protected_api_requires_identity(monkeypatch):
    td,c,school_id,accounts=setup_client(monkeypatch)
    try:
        assert c.get('/api/preview-context').status_code == 401
        assert c.get('/api/parents/1/children').status_code == 401
        assert c.get('/health').status_code == 200
    finally: td.cleanup()

def test_parent_cannot_access_another_parent_resource(monkeypatch):
    td,c,school_id,accounts=setup_client(monkeypatch)
    try:
        (p1,h1),(p2,h2)=accounts
        assert c.get(f'/api/parents/{p1}/children',headers=h1).status_code == 200
        assert c.get(f'/api/parents/{p2}/children',headers=h1).status_code == 403
    finally: td.cleanup()

def test_invalid_password_and_revoked_session(monkeypatch):
    td,c,school_id,accounts=setup_client(monkeypatch)
    try:
        assert c.post('/api/auth/login',json={'email':'parent0@example.test','password':'wrong-password'}).status_code == 401
        parent_id,headers=accounts[0]
        assert c.post('/api/auth/logout',headers=headers).status_code == 200
        assert c.get(f'/api/parents/{parent_id}/children',headers=headers).status_code == 401
    finally: td.cleanup()


def test_bootstrap_is_closed_after_first_account(monkeypatch):
    td,c,school_id,accounts=setup_client(monkeypatch)
    try:
        parent_id=accounts[0][0]
        response=c.post('/api/auth/bootstrap',json={'bootstrap_secret':'one-time-test-bootstrap-secret-1234567890','email':'late@example.test','password':'correct-horse-battery-staple','role':'parent','school_id':school_id,'entity_id':parent_id})
        assert response.status_code == 403
        assert 'closed' in response.json()['detail'].lower()
    finally: td.cleanup()


def test_expired_token_and_inactive_account_rejected(monkeypatch):
    td,c,school_id,accounts=setup_client(monkeypatch)
    try:
        parent_id,headers=accounts[0]
        import base64, json, time
        token = headers['Authorization'].split(' ', 1)[1]
        raw = token.split('.', 1)[0]
        payload = json.loads(base64.urlsafe_b64decode(raw + '=' * (-len(raw) % 4)))
        with main.db() as con:
            con.execute("UPDATE auth_sessions SET expires_at=? WHERE jti=?", (int(time.time())-1, payload['jti']))
        assert c.get(f'/api/parents/{parent_id}/children',headers=headers).status_code == 401
        # Login again, then deactivate the account; subsequent requests must fail.
        login=c.post('/api/auth/login',json={'email':'parent0@example.test','password':'correct-horse-battery-staple'})
        headers={'Authorization':'Bearer '+login.json()['access_token']}
        with main.db() as con: con.execute("UPDATE auth_accounts SET active=0 WHERE email='parent0@example.test'")
        assert c.get(f'/api/parents/{parent_id}/children',headers=headers).status_code == 401
    finally: td.cleanup()

def test_parent_cannot_read_schoolwide_analytics_or_mutate_principal_tasks(monkeypatch):
    td,c,school_id,accounts=setup_client(monkeypatch)
    try:
        _,headers=accounts[0]
        assert c.get('/api/analytics/principal',headers=headers).status_code == 403
        assert c.get('/api/dashboard?role=principal',headers=headers).status_code == 403
        assert c.get('/api/todos',headers=headers).status_code == 403
        assert c.post('/api/todos',headers=headers,json={'title':'Unauthorized task','owner':'Myself'}).status_code == 403
    finally: td.cleanup()
