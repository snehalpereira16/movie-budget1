import ast, csv, json, sys

movies = {}
with open('tmdb_5000_movies.csv', 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        ov = row['overview'].replace('"',"'")[:180] if row['overview'] else ''
        tl = row['tagline'].replace('"',"'") if row['tagline'] else ''
        movies[row['id']] = {
            't':  row['title'].replace('"',"'"),
            'g':  [d['name'] for d in ast.literal_eval(row['genres'])],
            'ra': float(row['vote_average'] or 0),
            'vc': int(row['vote_count'] or 0),
            'rv': int(row['revenue'] or 0),
            'yr': row['release_date'][:4] if row['release_date'] else '',
            'ov': ov,
            'tl': tl,
        }

cast_map = {}
with open('tmdb_5000_credits.csv', 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        mid = row['movie_id']
        try:
            cast_list = ast.literal_eval(row['cast'])
            top5 = [c['name'] for c in sorted(cast_list, key=lambda x: x['order'])[:5]]
            crew_list = ast.literal_eval(row['crew'])
            director = next((c['name'] for c in crew_list if c.get('job')=='Director'), '')
            cast_map[mid] = {'ca': top5, 'di': director.replace('"',"'")}
        except:
            pass

records = []
for mid, m in movies.items():
    info = cast_map.get(mid, {'ca':[], 'di':''})
    if m['vc'] >= 50 and m['g']:
        records.append({**m, **info})

print(f'Records: {len(records)}')
print(json.dumps(records[0], ensure_ascii=False)[:300])

# Save
with open('rec_data.json', 'w', encoding='utf-8') as f:
    json.dump(records, f, ensure_ascii=False, separators=(',',':'))

size = len(open('rec_data.json').read())
print(f'rec_data.json: {size//1024} KB, {len(records)} movies')
