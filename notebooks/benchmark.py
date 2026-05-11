import httpx, json, time, pathlib

SAMPLES = list(pathlib.Path('tests/sample_docs').glob('*.jpg'))
API     = 'http://localhost:8000/api/v1'

results = []
for engine in ['paddle', 'google']:
    for sample in SAMPLES:
        t0 = time.time()
        r  = httpx.post(f'{API}/ocr/extract',
                files={'file': open(sample,'rb')},
                data={'engine': engine},
                timeout=60)
        elapsed = time.time() - t0
        d = r.json()
        results.append({'engine':engine, 'file':sample.name,
            'conf':d['confidence_avg'], 'time':round(elapsed,2),
            'blocks':len(d['text_blocks'])})

for r in results:
    print(f"{r['engine']:8} | {r['file']:30} |
          conf={r['conf']:.2f} | {r['time']}s")
    for sample in SAMPLES:
        t0 = time.time()
        r  = httpx.post(f'{API}/ocr/extract',
                files={'file': open(sample,'rb')},
                data={'engine': engine},
                timeout=60)
        elapsed = time.time() - t0
        d = r.json()
        results.append({'engine':engine, 'file':sample.name,
            'conf':d['confidence_avg'], 'time':round(elapsed,2),
            'blocks':len(d['text_blocks'])})

for r in results:
    print(f"{r['engine']:8} | {r['file']:30} |
          conf={r['conf']:.2f} | {r['time']}s")
