# Model

Folder ini menyimpan artefak model hasil training. File `.joblib` tidak di-commit karena dapat dibangun ulang dari dataset.

Bangun artefak dari root proyek:

```bash
python src/train.py
```

Perintah tersebut menghasilkan `models/recommender_model.joblib` dari `data/datasetv2/`. Jika artefak belum ada, aplikasi Flask akan membangunnya secara otomatis saat pertama kali membutuhkan model.
