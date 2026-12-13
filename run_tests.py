import urllib.request, json, time

BASE = 'http://localhost:8000'
KEY  = 'Kic0s82g5tYObWueoPCr4qf9TSZGH1vjMJLA3yXd'

def req(method, path, body=None, use_key=True):
    url  = BASE + path
    data = json.dumps(body).encode() if body else None
    hdrs = {'Content-Type': 'application/json'}
    if use_key:
        hdrs['X-API-Key'] = KEY
    r = urllib.request.Request(url, data=data, headers=hdrs)
    try:
        resp = urllib.request.urlopen(r, timeout=10)
        return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())

TESTS = []

def run(name, expected_status, method, path, body=None, use_key=True, check=None):
    s, d = req(method, path, body, use_key)
    ok   = s == expected_status
    note = ''
    if ok and check:
        note = check(d)
    TESTS.append((name, s, expected_status, ok, note))

# 1. Health
run('Health check',         200, 'GET',  '/api/v1/health',
    check=lambda d: f"uptime={d.get('uptime_seconds',0):.0f}s  loaded={d.get('models_loaded')}")

# 2. Categories
run('Get categories',       200, 'GET',  '/api/v1/categories',
    check=lambda d: f"{d.get('total',0)} categories")

# 3. Models info
run('Get models info',      200, 'GET',  '/api/v1/models',
    check=lambda d: d.get('active_model','?'))

# 4. Default predict EN
run('Predict default EN',   200, 'POST', '/api/v1/predict',
    {'text': 'bought coffee at Starbucks', 'enable_spelling_correction': False},
    check=lambda d: d.get('data',{}).get('category','?'))

# 5. English endpoint
run('Predict english',      200, 'POST', '/api/v1/predict/english',
    {'text': 'paid uber ride to airport', 'enable_spelling_correction': False},
    check=lambda d: d.get('data',{}).get('category','?'))

# 6. Arabic endpoint
run('Predict arabic',       200, 'POST', '/api/v1/predict/arabic',
    {'text': 'دفعت فاتورة الكهرباء', 'enable_spelling_correction': False},
    check=lambda d: d.get('data',{}).get('category','?'))

# 7. Mixed endpoint
run('Predict mixed',        200, 'POST', '/api/v1/predict/mixed',
    {'text': "اشتريت coffee من Starbucks", 'enable_spelling_correction': False},
    check=lambda d: d.get('data',{}).get('category','?'))

# 8. Multi EN
run('Predict multi EN',     200, 'POST', '/api/v1/predict/multi',
    {'text': 'bought coffee and paid uber and electricity bill', 'enable_spelling_correction': False},
    check=lambda d: f"{d.get('count',0)} expenses: " + ' | '.join(e.get('category','?') for e in d.get('expenses',[])))

# 9. Multi AR
run('Predict multi AR',     200, 'POST', '/api/v1/predict/multi',
    {'text': 'اشتريت من ستاربكس وركبت أوبر ودفعت فاتورة النت', 'enable_spelling_correction': False},
    check=lambda d: f"{d.get('count',0)} expenses: " + ' | '.join(e.get('category','?') for e in d.get('expenses',[])))

# 10. Multi mixed
run('Predict multi mixed',  200, 'POST', '/api/v1/predict/multi',
    {'text': 'دفعت KFC وبعدين ركبت Uber, then paid Netflix', 'enable_spelling_correction': False},
    check=lambda d: f"{d.get('count',0)} expenses: " + ' | '.join(e.get('category','?') for e in d.get('expenses',[])))

# 11. Batch
run('Batch predict',        200, 'POST', '/api/v1/predict/batch',
    {'transactions': [
        {'id':'1','text':'coffee at starbucks'},
        {'id':'2','text':'uber ride'},
        {'id':'3','text':'electricity bill'},
        {'id':'4','text':'دفعت في مطعم'},
        {'id':'5','text':'اشتريت ملابس من زارا'},
     ], 'enable_spelling_correction': False},
    check=lambda d: f"{d.get('data',{}).get('total_processed',0)} processed  avg={d.get('data',{}).get('avg_time_per_transaction_ms',0):.1f}ms")

# 12. No API key → 401
run('No API key (401)',      401, 'POST', '/api/v1/predict',
    {'text': 'test', 'enable_spelling_correction': False}, use_key=False)

# 13. Wrong API key → 401
s, d = req('POST', '/api/v1/predict',
           {'text': 'test', 'enable_spelling_correction': False})
# override with wrong key
r2 = urllib.request.Request(
    BASE + '/api/v1/predict',
    data=json.dumps({'text':'test','enable_spelling_correction':False}).encode(),
    headers={'Content-Type':'application/json', 'X-API-Key': 'wrong_key_here'}
)
try:
    urllib.request.urlopen(r2, timeout=5)
    TESTS.append(('Wrong API key (401)', 200, 401, False, 'Should have been blocked'))
except urllib.error.HTTPError as e:
    TESTS.append(('Wrong API key (401)', e.code, 401, e.code == 401, 'Correctly blocked'))

# ── Print results ──────────────────────────────────────────
print()
print('=' * 75)
print('  FULL TEST SUITE — Smart Expense Classifier API')
print('=' * 75)
passed = sum(1 for _,_,_,ok,_ in TESTS if ok)
failed = len(TESTS) - passed

print(f'  {"Test":<30} {"Got":>5} {"Exp":>5}  {"Status":<8}  Detail')
print('-' * 75)
for name, got, exp, ok, note in TESTS:
    status = 'PASS' if ok else 'FAIL'
    print(f'  {name:<30} {got:>5} {exp:>5}  [{status}]    {note}')

print('=' * 75)
print(f'  Result: {passed}/{len(TESTS)} passed', 'ALL PASS' if failed == 0 else f'  {failed} FAILED')
print('=' * 75)
