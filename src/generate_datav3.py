import numpy as np
import pandas as pd

TAXONOMY = {
    'kecerdasan buatan': {
        'computer_vision': ['deteksi objek', 'segmentasi semantik', 'estimasi pose', 'pelacakan video', 'rekonstruksi 3d', 'klasifikasi citra'],
        'nlp_teks': ['ringkasan otomatis', 'analisis sentimen', 'terjemahan mesin', 'ekstraksi entitas', 'tanya jawab', 'pemodelan topik'],
        'pembelajaran_penguatan': ['q learning', 'policy gradient', 'actor critic', 'multi agen', 'perencanaan jalur', 'kontrol robotik']
    },
    'basis data': {
        'relasional_sql': ['normalisasi skema', 'optimasi kueri', 'indeks b tree', 'kontrol konkurensi', 'pemulihan transaksi', 'prosedur tersimpan'],
        'nosql_dokumen': ['penyimpanan dokumen', 'penyimpanan grafik', 'key value store', 'kolom lebar', 'konsistensi eventual', 'sharding klaster'],
        'gudang_data': ['arsitektur etl', 'skema bintang', 'kubus olap', 'data lakehouse', 'kualitas data', 'katalog metadata']
    },
    'jaringan komputer': {
        'routing_switching': ['protokol ospf', 'routing bgp', 'vlan trunking', 'spanning tree', 'mpls protokol', 'sdn openflow'],
        'nirkabel_iot': ['jaringan sensor', 'protokol mqtt', 'lorawan jarak jauh', 'zigbee mesh', 'wifi 6 optimasi', 'komputasi edge'],
        'administrasi_server': ['layanan dns', 'konfigurasi dhcp', 'orkestrasi kontainer', 'load balancer', 'proksi terbalik', 'pemantauan sistem']
    },
    'pemrograman web': {
        'frontend_ui': ['komponen reaktif', 'manajemen state', 'tata letak grid', 'aksesibilitas antarmuka', 'animasi css', 'progressive app'],
        'backend_api': ['arsitektur rest', 'skema graphql', 'otentikasi jwt', 'antrean pesan', 'layanan mikro', 'rate limiting'],
        'performa_web': ['code splitting', 'server side rendering', 'kompresi aset', 'core vitals', 'lazy loading', 'service worker']
    },
    'rekayasa perangkat lunak': {
        'arsitektur_desain': ['clean architecture', 'domain driven design', 'pola objek', 'injeksi dependensi', 'arsitektur heksagonal', 'pemodelan uml'],
        'pengujian_kualitas': ['pengujian unit', 'pengujian integrasi', 'test driven development', 'analisis statis', 'pengujian mutasi', 'cakupan kode'],
        'manajemen_agile': ['kerangka scrum', 'papan kanban', 'estimasi cerita', 'integrasi berkelanjutan', 'pengiriman berkelanjutan', 'tinjauan kode']
    },
    'keamanan siber': {
        'kriptografi': ['enkripsi simetris', 'kurva eliptik', 'tanda tangan digital', 'fungsi hash', 'infrastruktur kunci publik', 'protokol tls'],
        'pengujian_penetrasi': ['eksploitasi aplikasi', 'pemindaian kerentanan', 'rekayasa sosial', 'audit protokol nirkabel', 'eskalasi hak akses', 'red teaming'],
        'forensik_insiden': ['analisis malware', 'forensik memori', 'investigasi paket', 'respons darurat', 'analisis log sistem', 'intelijen ancaman']
    },
    'grafika multimedia': {
        'pemodelan_3d': ['pemodelan poligon', 'pemetaan uv', 'pencahayaan global', 'pemrograman shader', 'ray tracing', 'pahat digital'],
        'animasi_simulasi': ['kinematika terbalik', 'rigging karakter', 'simulasi kain', 'dinamika fluida', 'sistem partikel', 'penangkapan gerak'],
        'pengolahan_audio_video': ['kompresi video', 'pemrosesan sinyal audio', 'streaming adaptif', 'koreksi warna', 'sintesis suara', 'efek visual']
    },
    'matematika komputasi': {
        'statistika_probabilitas': ['inferensi bayesian', 'uji hipotesis', 'regresi multivariat', 'proses stokastik', 'analisis deret waktu', 'simulasi monte carlo'],
        'aljabar_numerik': ['dekomposisi nilai singular', 'nilai eigen vektor', 'sistem persamaan linear', 'interpolasi polinomial', 'integrasi numerik', 'matriks jarang'],
        'optimasi_diskrit': ['algoritma graf', 'pemrograman dinamis', 'pemrograman linear', 'algoritma genetika', 'pencarian heuristik', 'aliran jaringan']
    }
}

def buat_data_v3(seed=2026, n_mhs=250):
    rng = np.random.default_rng(seed)
    buku_list = []
    b_idx = 1

    for topik, sub_dict in TAXONOMY.items():
        for sub_idx, (subtopik, fokus_list) in enumerate(sub_dict.items(), start=1):
            # Pengali bobot sub-topik (berpengaruh pada pemilihan tingkat topik dan eksplorasi
            # saat pool mencakup beberapa sub-topik; pada pool satu sub-topik pengali ini terhapus normalisasi)
            sub_pop_mult = 2.2 if sub_idx == 1 else (1.3 if sub_idx == 2 else 0.8)
            selected_fokus = fokus_list[:5]
            for pair_idx, fokus in enumerate(selected_fokus, start=1):
                tetangga = fokus_list[pair_idx % len(fokus_list)]
                for jilid, level in [(1, 'Dasar'), (2, 'Lanjut')]:
                    # Frasa penuh nama topik maupun sub-topik tidak dimasukkan ke judul/deskripsi
                    judul = f"{fokus.title()} {level} Bagian {jilid}"
                    deskripsi = (
                        f"Pembahasan {level.lower()} mengenai {fokus}, implementasi praktis, "
                        f"studi kasus, serta hubungannya dengan konsep {tetangga}."
                    )
                    # Jilid 1 diberi bobot dasar lebih tinggi daripada Jilid 2
                    base_pop = sub_pop_mult * ((6 - pair_idx) ** 2.2) * (3.2 if jilid == 1 else 1.0)
                    buku_list.append({
                        'id_buku': f"B{b_idx:03d}",
                        'topik': topik,
                        'subtopik': subtopik,
                        'pair_idx': pair_idx,
                        'jilid': jilid,
                        'judul': judul,
                        'deskripsi': deskripsi,
                        'base_pop': base_pop
                    })
                    b_idx += 1

    katalog_df = pd.DataFrame(buku_list)
    riwayat_list = []
    topik_names = list(TAXONOMY.keys())

    for u in range(1, n_mhs + 1):
        id_mhs = f"M{u:03d}"
        fav_topik = rng.choice(topik_names, 2, replace=False)
        t1, t2 = fav_topik[0], fav_topik[1]
        sub1 = rng.choice(list(TAXONOMY[t1].keys()))
        sub2 = rng.choice(list(TAXONOMY[t2].keys()))

        n_pinjam = int(rng.integers(7, 11))
        sudah_pinjam = set()
        last_book = None

        for urutan in range(n_pinjam):
            chosen_book = None
            # Peluang kelanjutan Jilid 1 -> Jilid 2 pada fokus yang sama
            if last_book is not None and last_book['jilid'] == 1 and rng.random() < 0.45:
                cand = katalog_df[
                    (katalog_df['topik'] == last_book['topik']) &
                    (katalog_df['subtopik'] == last_book['subtopik']) &
                    (katalog_df['pair_idx'] == last_book['pair_idx']) &
                    (katalog_df['jilid'] == 2) &
                    (~katalog_df['id_buku'].isin(sudah_pinjam))
                ]
                if len(cand) > 0:
                    chosen_book = cand.iloc[0]

            if chosen_book is None:
                if rng.random() < 0.10:
                    other_t = rng.choice([t for t in topik_names if t not in fav_topik])
                    pool = katalog_df[(katalog_df['topik'] == other_t) & (~katalog_df['id_buku'].isin(sudah_pinjam))]
                else:
                    progress = urutan / n_pinjam
                    prob_t2 = 0.20 + 0.65 * progress
                    target_t, target_sub = (t2, sub2) if rng.random() < prob_t2 else (t1, sub1)
                    if rng.random() < 0.75:
                        pool = katalog_df[
                            (katalog_df['topik'] == target_t) &
                            (katalog_df['subtopik'] == target_sub) &
                            (~katalog_df['id_buku'].isin(sudah_pinjam))
                        ]
                    else:
                        pool = katalog_df[
                            (katalog_df['topik'] == target_t) &
                            (~katalog_df['id_buku'].isin(sudah_pinjam))
                        ]
                    if len(pool) == 0:
                        pool = katalog_df[~katalog_df['id_buku'].isin(sudah_pinjam)]

                probs = pool['base_pop'].values / pool['base_pop'].values.sum()
                chosen_book = pool.iloc[rng.choice(len(pool), p=probs)]

            sudah_pinjam.add(chosen_book['id_buku'])
            last_book = chosen_book
            riwayat_list.append({
                'id_mhs': id_mhs,
                'urutan': urutan,
                'id_buku': chosen_book['id_buku'],
                'topik_favorit': f"{t1}|{t2}"
            })

    katalog_clean = katalog_df[['id_buku', 'topik', 'subtopik', 'judul', 'deskripsi']]
    riwayat_clean = pd.DataFrame(riwayat_list)
    return katalog_clean, riwayat_clean

if __name__ == '__main__':
    import argparse
    from pathlib import Path

    ap = argparse.ArgumentParser(description="Bangkitkan dataset sintetis v3 dan simpan sebagai CSV.")
    ap.add_argument('--seed', type=int, default=2026)
    ap.add_argument('--n-mhs', type=int, default=250)
    ap.add_argument('--out', default='data/datasetv3', help="folder keluaran katalog_buku.csv dan riwayat_pinjam.csv")
    args = ap.parse_args()

    kat, riw = buat_data_v3(seed=args.seed, n_mhs=args.n_mhs)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    kat.to_csv(out / 'katalog_buku.csv', index=False)
    riw.to_csv(out / 'riwayat_pinjam.csv', index=False)

    # Audit otomatis frasa penuh topik & subtopik pada teks
    full_phrase_leaks = 0
    for _, row in kat.iterrows():
        teks = (row['judul'] + ' ' + row['deskripsi']).lower()
        t_phrase = row['topik'].lower()
        s_phrase = row['subtopik'].replace('_', ' ').lower()
        if t_phrase in teks or s_phrase in teks:
            full_phrase_leaks += 1
    print(f"Katalog: {len(kat)} buku | Riwayat: {len(riw)} transaksi | seed={args.seed}")
    print(f"Audit frasa penuh topik/sub-topik di teks: {full_phrase_leaks} dari {len(kat)} buku")
    print(f"Disimpan di: {out}/katalog_buku.csv dan {out}/riwayat_pinjam.csv")