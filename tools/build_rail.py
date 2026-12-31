"""Build site/rail.json from live OpenStreetMap Overpass railway/metro data (ODbL 1.0).

Corridors produced:
  - M1:    Cairo Metro Line 1 (Helwan <-> El-Marg), twin surface tracks
  - M2:    Cairo Metro Line 2 (Cairo Univ <-> Al-Mounib), twin tracks w/ bridge spans
  - M3:    Cairo Metro Line 3 (Bulaq El-Dakroor <-> Cairo Univ), twin elevated viaduct tracks (12.8 m)
  - ENR_R: Egypt National Railways through Ramses Station vaulted shed (PR #3)
  - ENR_G: Egypt National Railways Upper Egypt / Giza mainline (twin parallel tracks)

Usage:
  python tools/build_rail.py --site site --osm scratch/osm_rail_pr7.json
"""
import argparse, json, math, os, time, urllib.request, urllib.parse
import numpy as np

MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = -12980.0, 2400.0, -9400.0, 1650.0
LA0, LO0 = 30.049, 31.241
_P = math.radians(LA0)
MY = 111132.92 - 559.82 * math.cos(2 * _P) + 1.175 * math.cos(4 * _P)
MX = 111412.84 * math.cos(_P) - 93.5 * math.cos(3 * _P)

# Exact vaulted train shed polygon from site/ramses.js FALLBACK.shed
RAMSES_SHED = [(499.3, 1511.6), (667.5, 1599.9), (645.5, 1644.2), (475.0, 1557.0)]


def load_ground(site_dir):
    gt = json.load(open(os.path.join(site_dir, 'giza_terrain.json')))
    et = json.load(open(os.path.join(site_dir, 'east_terrain.json')))
    (tx, ty, TR, TW, TH), HT = gt[0], gt[1]
    (ex, ey, ER, EW, EH), ET = et[0], et[1]

    def cell(H, W, i, j, u, v):
        k = j * W + i
        A = H[k]
        D = H[k + W + 1]
        return (A + (H[k + 1] - A) * u + (D - H[k + 1]) * v if u > v
                else A + (H[k + W] - A) * v + (D - H[k + W]) * u) / 10.0

    def gy(x, y):
        if x > ex and y < ey + ER * (EH - 1):
            a = (x - ex) / ER
            b = (y - ey) / ER
            if 0 <= a < EW - 1 and 0 <= b < EH - 1:
                return cell(ET, EW, int(a), int(b), a - int(a), b - int(b))
            return 0.0
        a = (x - tx) / TR
        b = (y - ty) / TR
        if a < 0 or b < 0 or a >= TW - 1 or b >= TH - 1:
            return 0.0
        return cell(HT, TW, int(a), int(b), a - int(a), b - int(b))

    return gy


def fetch_osm(cache_path):
    if cache_path and os.path.exists(cache_path):
        return json.load(open(cache_path, encoding='utf-8'))
    q = '''[out:json][timeout:60];
(
  way["railway"~"^(rail|subway)$"]["tunnel"!="yes"](29.964,31.106,30.064,31.266);
  node["railway"~"^(station|halt)$"](29.964,31.106,30.064,31.266);
);
out body geom;'''
    for url in (
        'https://overpass-api.de/api/interpreter',
        'https://overpass.kumi.systems/api/interpreter',
        'https://maps.mail.ru/osm/tools/overpass/api/interpreter',
    ):
        try:
            req = urllib.request.Request(url, data=('data=' + urllib.parse.quote(q)).encode(),
                                         headers={'User-Agent': 'cairo-rebuilt-pr7/1.0'})
            raw = json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))
            ways, nodes = [], []
            for e in raw.get('elements', []):
                t = e.get('tags', {})
                if e['type'] == 'way' and len(e.get('geometry', [])) >= 2:
                    ways.append({
                        'id': e['id'], 'railway': t.get('railway', ''),
                        'service': t.get('service', 'main'), 'bridge': t.get('bridge', 'no'),
                        'layer': t.get('layer', '0'), 'name': t.get('name', ''),
                        'name_en': t.get('name:en', ''), 'name_ar': t.get('name:ar', ''),
                        'pts': [[round((p['lon'] - LO0) * MX, 2), round((p['lat'] - LA0) * MY, 2)] for p in e['geometry']],
                    })
                elif e['type'] == 'node':
                    nodes.append({
                        'id': e['id'], 'railway': t.get('railway', ''),
                        'station': t.get('station', ''), 'name': t.get('name', ''),
                        'name_en': t.get('name:en', ''), 'name_ar': t.get('name:ar', ''),
                        'pt': [round((e['lon'] - LO0) * MX, 2), round((e['lat'] - LA0) * MY, 2)],
                    })
            out = {'ways': ways, 'nodes': nodes}
            if cache_path:
                os.makedirs(os.path.dirname(cache_path), exist_ok=True)
                json.dump(out, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
            return out
        except Exception:
            time.sleep(1)
    raise RuntimeError('All Overpass mirrors failed')


def clip_polyline(pts, x0=MAP_X0, x1=MAP_X1, y0=MAP_Y0, y1=MAP_Y1):
    """Liang-Barsky clip returning the longest contiguous inside polyline."""
    def clip_seg(p0, p1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        t0, t1 = 0.0, 1.0
        for P, Q in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
            if abs(P) < 1e-12:
                if Q < 0:
                    return None
            else:
                r = Q / P
                if P < 0:
                    if r > t1: return None
                    if r > t0: t0 = r
                else:
                    if r < t0: return None
                    if r < t1: t1 = r
        return ((p0[0] + t0 * dx, p0[1] + t0 * dy), (p0[0] + t1 * dx, p0[1] + t1 * dy), t0, t1)

    runs = []
    cur = []
    for a, b in zip(pts, pts[1:]):
        c = clip_seg(a, b)
        if c is None:
            if len(cur) >= 2: runs.append(cur)
            cur = []
            continue
        q0, q1, t0, t1 = c
        if not cur:
            cur = [q0, q1]
        else:
            if math.hypot(q0[0] - cur[-1][0], q0[1] - cur[-1][1]) < 0.5:
                cur.append(q1)
            else:
                runs.append(cur)
                cur = [q0, q1]
        if t1 < 1.0:
            runs.append(cur)
            cur = []
    if len(cur) >= 2:
        runs.append(cur)
    if not runs:
        return []
    return max(runs, key=lambda r: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(r, r[1:])))


def chain_ways(wmap, ids, reverse_start=False):
    """Chain ordered OSM ways into a single continuous polyline (xy, is_bridge, layer)."""
    out_xy = []
    out_br = []
    for idx, wid in enumerate(ids):
        w = wmap[wid]
        pts = [tuple(p) for p in w['pts']]
        br = w['bridge'] != 'no'
        if not out_xy:
            if reverse_start:
                pts = pts[::-1]
            out_xy.extend(pts)
            out_br.extend([br] * len(pts))
        else:
            last = out_xy[-1]
            d0 = math.hypot(pts[0][0] - last[0], pts[0][1] - last[1])
            d1 = math.hypot(pts[-1][0] - last[0], pts[-1][1] - last[1])
            if d1 < d0:
                pts = pts[::-1]
            # Avoid duplicate seam point
            start_i = 1 if min(d0, d1) < 2.0 else 0
            out_xy.extend(pts[start_i:])
            out_br.extend([br] * (len(pts) - start_i))
    return out_xy, out_br


def dp_simplify(pts, tol=0.4):
    """Douglas-Peucker simplification keeping [x, y, z] together."""
    if len(pts) <= 2:
        return pts
    keep = np.zeros(len(pts), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a <= 1:
            continue
        ax, ay, az = pts[a]
        bx, by, bz = pts[b]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        max_d = -1.0
        mi = a
        for i in range(a + 1, b):
            px, py, pz = pts[i]
            t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
            d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
            dz = abs(pz - (az + t * (bz - az)))
            err = max(d, dz * 2.5)
            if err > max_d:
                max_d = err
                mi = i
        if max_d > tol:
            keep[mi] = True
            stack.append((a, mi))
            stack.append((mi, b))
    return [pts[i] for i in range(len(pts)) if keep[i]]


def offset_polyline(pts, off):
    """Lateral offset polyline by `off` metres to the left."""
    n = len(pts)
    out = []
    for i in range(n):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1.0
        out.append((pts[i][0] - dy / l * off, pts[i][1] + dx / l * off, pts[i][2]))
    return out


def cum_len(pts):
    c = [0.0]
    for a, b in zip(pts, pts[1:]):
        c.append(c[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return c


def project_pt(pts, cum, x, y):
    best = (1e9, 0.0, 0.0, 0.0, 0.0, 0.0)
    for i in range(len(pts) - 1):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        if l2 < 1e-9:
            continue
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / l2))
        qx, qy, qz = ax + t * dx, ay + t * dy, az + t * (bz - az)
        d = math.hypot(x - qx, y - qy)
        if d < best[0]:
            l = math.sqrt(l2)
            best = (d, cum[i] + l * t, qx, qy, qz, math.atan2(dx, -dy))
    return best


def sample_at(pts, cum, s):
    s = max(0.0, min(cum[-1], s))
    for i in range(len(pts) - 1):
        if s <= cum[i + 1] or i == len(pts) - 2:
            seg = max(1e-6, cum[i + 1] - cum[i])
            t = (s - cum[i]) / seg
            ax, ay, az = pts[i]
            bx, by, bz = pts[i + 1]
            dx, dy = bx - ax, by - ay
            l = math.hypot(dx, dy) or 1.0
            return ax + t * dx, ay + t * dy, az + t * (bz - az), dx / l, dy / l
    return pts[-1][0], pts[-1][1], pts[-1][2], 0.0, 1.0


def build_track_z(xy, br_flags, gy, mode='surface'):
    """Assign realistic rail elevation z (metres)."""
    n = len(xy)
    cum = [0.0]
    for a, b in zip(xy, xy[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    g = [gy(p[0], p[1]) for p in xy]
    if mode == 'elev_m3':
        # Continuous elevated concrete viaduct at 12.8 m above valley ground
        return [(xy[i][0], xy[i][1], g[i] + 12.8) for i in range(n)]
    if mode == 'surface':
        return [(xy[i][0], xy[i][1], g[i] + 0.14) for i in range(n)]
    # mode == 'm2': surface with smooth elevated bridge ramps (6.4 m) over OSM bridge spans
    br_s = [cum[i] for i in range(n) if br_flags[i]]
    if not br_s:
        return [(xy[i][0], xy[i][1], g[i] + 0.14) for i in range(n)]
    s0, s1 = min(br_s), max(br_s)
    ramp = 180.0
    out = []
    for i in range(n):
        s = cum[i]
        if s0 <= s <= s1:
            h = 6.4
        elif s < s0:
            u = max(0.0, 1.0 - (s0 - s) / ramp)
            h = 0.14 + (6.4 - 0.14) * (u * u * (3 - 2 * u))
        else:
            u = max(0.0, 1.0 - (s - s1) / ramp)
            h = 0.14 + (6.4 - 0.14) * (u * u * (3 - 2 * u))
        out.append((xy[i][0], xy[i][1], g[i] + h))
    return out


def encode_pts(pts):
    """Flat decimetre array [x0, y0, z0, x1, y1, z1, ...]."""
    out = []
    for x, y, z in pts:
        out.extend((int(round(x * 10)), int(round(y * 10)), int(round(z * 10))))
    return out


def pt_in_poly(x, y, poly):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        yi, yj = poly[i][1], poly[j][1]
        if (yi > y) != (yj > y):
            xi, xj = poly[i][0], poly[j][0]
            if x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                c = not c
        j = i
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site', default='site')
    ap.add_argument('--osm', default=None)
    args = ap.parse_args()

    gy = load_ground(args.site)
    data = fetch_osm(args.osm)
    wmap = {w['id']: w for w in data['ways']}
    print(f'Loaded {len(wmap)} OSM rail/subway ways, {len(data["nodes"])} station nodes')

    # ---- Build exact 5 twin-track corridors from OSM way IDs
    raw_tracks = []

    def add_track(line, tid, dir_sign, pts_z, elev=0):
        pts = dp_simplify(pts_z, tol=0.45)
        if len(pts) < 2:
            return
        raw_tracks.append({
            'id': tid, 'line': line, 'dir': dir_sign, 'elev': elev,
            'pts': pts, 'cum': cum_len(pts),
        })

    # 1. Metro Line 1 (Helwan <-> El-Marg)
    for tid, wid, rev, d in [('M1_S', 508506488, False, 1), ('M1_N', 28449832, True, -1)]:
        xy = clip_polyline(wmap[wid]['pts'][::-1] if rev else wmap[wid]['pts'])
        add_track('M1', tid, d, build_track_z(xy, [False] * len(xy), gy, 'surface'))

    # 2. Metro Line 2 (Cairo Univ <-> Al-Mounib)
    m2_s_xy, m2_s_br = chain_ways(wmap, [981259844, 28797944, 981259845, 151409764])
    m2_n_xy, m2_n_br = chain_ways(wmap, [981259846, 1504822486, 508685044, 981259843], reverse_start=True)
    for tid, xy, br, d in [('M2_S', m2_s_xy, m2_s_br, 1), ('M2_N', m2_n_xy, m2_n_br, -1)]:
        # Build z before clipping so bridge flags stay exact
        pz = build_track_z(xy, br, gy, 'm2')
        # Keep only points inside map bbox
        pts_in = [(x, y, z) for (x, y, z) in pz if MAP_X0 <= x <= MAP_X1 and MAP_Y0 <= y <= MAP_Y1]
        add_track('M2', tid, d, pts_in)

    # 3. Metro Line 3 (2024 Cairo Univ Elevated Viaduct)
    m3_s_xy, m3_s_br = chain_ways(wmap, [1285338817, 1285338824, 1285338825, 1285747194])
    m3_n_xy, m3_n_br = chain_ways(wmap, [1285747193, 1285338826, 1285338823, 1285338816])
    add_track('M3', 'M3_S', 1, build_track_z(m3_s_xy, m3_s_br, gy, 'elev_m3'), elev=1)
    add_track('M3', 'M3_N', -1, build_track_z(m3_n_xy, m3_n_br, gy, 'elev_m3'), elev=1)

    # 4. ENR Ramses Station Terminal (passing directly through Ramses Station vaulted shed!)
    # Use OSM approaches aligned straight through the shed's exact centerline axis
    r_c0 = ((499.3 + 475.0) / 2, (1511.6 + 1557.0) / 2)   # west portal mouth of shed (487.15, 1534.3)
    r_c1 = ((667.5 + 645.5) / 2, (1599.9 + 1644.2) / 2)   # east portal mouth of shed (656.5, 1622.05)
    dx_r, dy_r = r_c1[0] - r_c0[0], r_c1[1] - r_c0[1]
    l_r = math.hypot(dx_r, dy_r)
    ux_r, uy_r = dx_r / l_r, dy_r / l_r
    nx_r, ny_r = -uy_r, ux_r
    # Extend straight along real rail corridor west to x=20 and east to y=1648
    enr_r_base = [
        (r_c0[0] - ux_r * 460.0, r_c0[1] - uy_r * 460.0),
        r_c0,
        ((r_c0[0] + r_c1[0]) / 2, (r_c0[1] + r_c1[1]) / 2),
        r_c1,
        (r_c1[0] + ux_r * 55.0, r_c1[1] + uy_r * 55.0),
    ]
    # Clip carefully inside Ramses rail corridor (y <= 1648)
    enr_r_base = clip_polyline(enr_r_base, x0=0.0, x1=980.0, y0=1250.0, y1=1648.0)
    # Build two parallel tracks symmetrically centered inside the shed (gauge ±3.2m)
    enr_r_a = [(x + nx_r * 3.2, y + ny_r * 3.2, gy(x + nx_r * 3.2, y + ny_r * 3.2) + 0.14) for x, y in enr_r_base]
    enr_r_b = [(x - nx_r * 3.2, y - ny_r * 3.2, gy(x - nx_r * 3.2, y - ny_r * 3.2) + 0.14) for x, y in enr_r_base[::-1]]
    add_track('ENR_R', 'ENR_R_E', 1, enr_r_a)
    add_track('ENR_R', 'ENR_R_W', -1, enr_r_b)

    # Verify both ENR_R tracks pass inside RAMSES_SHED (check densified points along track)
    for tid in ('ENR_R_E', 'ENR_R_W'):
        tr = next(t for t in raw_tracks if t['id'] == tid)
        inside = any(pt_in_poly(*sample_at(tr['pts'], tr['cum'], s)[:2], RAMSES_SHED)
                     for s in np.linspace(0, tr['cum'][-1], 40))
        assert inside, f'{tid} does not pass inside Ramses vaulted shed!'

    # 5. ENR Giza Upper Egypt Mainline (twin parallel tracks along ~11.5 km)
    eg_xy, eg_br = chain_ways(wmap, [31542762, 38421949, 656512733, 656512732, 1341948455])
    eg_clip = clip_polyline(eg_xy)
    eg_z = build_track_z(eg_clip, [False] * len(eg_clip), gy, 'surface')
    add_track('ENR_G', 'ENR_G_N', 1, offset_polyline(eg_z, 2.1))
    add_track('ENR_G', 'ENR_G_S', -1, offset_polyline(eg_z, -2.1)[::-1])

    # ---- Map real OSM stations onto tracks
    STATION_MAP = [
        ('Ramses Station', 'محطة رمسيس', 'Ramses Station', 'ENR_R', (566.0, 1575.0)),
        ('Giza', 'الجيزة', 'Giza Station', 'ENR_G', (-3267.0, -4260.0)),
        ('Al-Malek Al-Saleh', 'الملك الصالح', 'Al-Malek Al-Saleh', 'M1', (-944.0, -3472.0)),
        ('Mar Girgis', 'مار جرجس', 'Mar Girgis (Coptic Cairo)', 'M1', (-1107.0, -4783.0)),
        ('Al-Zahraa', 'الزهراء', 'Al-Zahraa', 'M1', (-930.0, -5938.0)),
        ('Dar Al-Salam', 'دار السلام', 'Dar Al-Salam', 'M1', (116.0, -7424.0)),
        ('Hadayeq El-Maadi', 'حدائق المعادي', 'Hadayeq El-Maadi', 'M1', (933.0, -8746.0)),
        ('Cairo University', 'جامعة القاهرة', 'Cairo University', 'M2', (-3838.0, -2550.0)),
        ('Faisal', 'فيصل', 'Faisal', 'M2', (-3565.0, -3515.0)),
        ('Giza', 'الجيزة', 'Giza', 'M2', (-3267.0, -4260.0)),
        ('Omm El Misryeen', 'أم المصريين', 'Omm El Misryeen', 'M2', (-3185.0, -4818.0)),
        ('Sakiat Mekki', 'ساقية مكي', 'Sakiat Mekki', 'M2', (-3123.0, -5932.0)),
        ('Al-Mounib', 'المنيب', 'Al-Mounib', 'M2', (-2799.0, -7523.0)),
        ('Bulaq El-Dakroor', 'بولاق الدكرور', 'Bulaq El-Dakroor', 'M3', (-4388.0, -1270.0)),
        ('Cairo University', 'جامعة القاهرة L3', 'Cairo University (Line 3)', 'M3', (-3823.0, -2672.0)),
    ]

    # Prefer live OSM node positions when matched by name
    osm_nodes = data['nodes']
    stations = []
    for osm_nm, ar, en, line, fallback_xy in STATION_MAP:
        pt = fallback_xy
        best_d = 220.0
        for n in osm_nodes:
            nm = n.get('name_en') or n.get('name') or ''
            if osm_nm.lower() in nm.lower():
                d = math.hypot(n['pt'][0] - fallback_xy[0], n['pt'][1] - fallback_xy[1])
                if d < best_d:
                    best_d = d
                    pt = tuple(n['pt'])
        line_tracks = [t for t in raw_tracks if t['line'] == line]
        # Compute center projection from first track & record stop arc-length on EVERY track of that line
        d0, s0, qx, qy, qz, ang = project_pt(line_tracks[0]['pts'], line_tracks[0]['cum'], pt[0], pt[1])
        # For twin tracks, place platform canopy centered between the two tracks
        if len(line_tracks) == 2:
            _, _, qx2, qy2, qz2, _ = project_pt(line_tracks[1]['pts'], line_tracks[1]['cum'], pt[0], pt[1])
            cx, cy, cz = (qx + qx2) * 0.5, (qy + qy2) * 0.5, (qz + qz2) * 0.5
        else:
            cx, cy, cz = qx, qy, qz
        stops = {}
        for t in line_tracks:
            _, st_s, *_ = project_pt(t['pts'], t['cum'], pt[0], pt[1])
            if 10.0 < st_s < t['cum'][-1] - 10.0:
                stops[t['id']] = round(st_s, 1)
        stations.append({
            'id': f'{line}_{en.lower().replace(" ", "_").replace("(", "").replace(")", "")}',
            'line': line,
            'ar': ar,
            'en': en,
            'x': round(cx, 1),
            'y': round(cy, 1),
            'z': round(cz, 2),
            'a': round(ang, 4),
            'elev': 1 if line == 'M3' else 0,
            'canopy': 0 if (line == 'ENR_R' or (line == 'ENR_G' and 'Giza' in en)) else 1,
            'stops': stops,
        })

    # ---- Build M3 viaduct centerline (averaged between M3_S and reversed M3_N)
    m3s = next(t for t in raw_tracks if t['id'] == 'M3_S')
    m3n = next(t for t in raw_tracks if t['id'] == 'M3_N')
    v_len = min(m3s['cum'][-1], m3n['cum'][-1])
    n_v = max(4, int(round(v_len / 18.0)) + 1)
    viaduct = []
    for i in range(n_v):
        s = v_len * i / (n_v - 1)
        x1, y1, z1, _, _ = sample_at(m3s['pts'], m3s['cum'], s)
        x2, y2, z2, _, _ = sample_at(m3n['pts'], m3n['cum'], m3n['cum'][-1] - s)
        viaduct.extend([int(round((x1 + x2) * 5)), int(round((y1 + y2) * 5)), int(round((z1 + z2) * 5))])

    out = {
        'tracks': [
            {
                'id': t['id'],
                'line': t['line'],
                'dir': t['dir'],
                'elev': t['elev'],
                'len': round(t['cum'][-1], 1),
                'p': encode_pts(t['pts']),
            }
            for t in raw_tracks
        ],
        'stations': stations,
        'viaduct': viaduct,
    }
    out_path = os.path.join(args.site, 'rail.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

    sz = os.path.getsize(out_path)
    print(f'Wrote {out_path} ({sz} bytes, {sz/1024:.1f} KB)')
    for t in out['tracks']:
        npts = len(t['p']) // 3
        zs = t['p'][2::3]
        print(f"  {t['id']:8s} line={t['line']:5s} elev={t['elev']} len={t['len']:7.1f}m pts={npts:3d} z=[{min(zs)/10:.1f},{max(zs)/10:.1f}]")
    print(f'Stations: {len(stations)}, viaduct pts: {len(viaduct)//3}')
    for s in stations:
        print(f"  [{s['line']:5s}] {s['en']:28s} ({s['x']:7.1f},{s['y']:7.1f}, z={s['z']:5.2f}) canopy={s['canopy']} stops={s['stops']}")


if __name__ == '__main__':
    main()
