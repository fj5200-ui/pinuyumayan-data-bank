"""Import an already downloaded official JSON file as unreviewed candidates only."""
import argparse, hashlib, json, re, sqlite3
from pathlib import Path

PATTERN = re.compile(r'卑南族|卑南語|\bpinuyumayan\b|\bpuyuma\b', re.IGNORECASE)

def rows(node):
    if isinstance(node, list):
        for item in node:
            yield from rows(item)
    elif isinstance(node, dict):
        for key in ('result','records','rows','data','items','Records','Data'):
            if isinstance(node.get(key), (list, dict)):
                yield from rows(node[key])
                return
        yield node

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dataset_id')
    ap.add_argument('json_file', type=Path)
    ap.add_argument('--db', type=Path, default=Path(__file__).with_name('pinuyumayan.sqlite3'))
    args = ap.parse_args()
    if not args.db.is_file():
        raise SystemExit('Database not found: run build_db.py first')
    content = json.loads(args.json_file.read_text(encoding='utf-8-sig'))
    count = matched = added = 0
    with sqlite3.connect(args.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        if not db.execute('SELECT 1 FROM sources WHERE id=?',(args.dataset_id,)).fetchone():
            raise SystemExit('Unknown dataset_id: use sources.json')
        for item in rows(content):
            count += 1
            fields = {k:v for k,v in item.items() if not any(x in k.lower() for x in ('url','link','image','網址'))}
            match = PATTERN.search(json.dumps(fields,ensure_ascii=False))
            if not match:
                continue
            matched += 1
            raw = json.dumps(item,ensure_ascii=False,sort_keys=True)
            ident = next((str(item[k]) for k in ('Identifier','identifier','id','Seq') if item.get(k) not in (None,'')),None)
            title = next((str(item[k]) for k in ('MainTitle','title','Title','書名') if item.get(k)),None)
            url = next((str(item[k]) for k in ('tcmbUrl','OriginalUrl','originalUrl','網址') if item.get(k)),None)
            key = hashlib.sha256((args.dataset_id+'\0'+(ident or raw)).encode()).hexdigest()
            cur = db.execute('INSERT INTO import_candidates(id,dataset_id,matched_term,source_identifier,title,source_url,raw_json) VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING',(key,args.dataset_id,match.group(),ident,title,url,raw))
            added += cur.rowcount
    print(json.dumps({'scanned':count,'matched':matched,'new_candidates':added,'auto_published':0},ensure_ascii=False))

if __name__=='__main__':
    main()
