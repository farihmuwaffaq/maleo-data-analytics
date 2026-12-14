# 03 — Social Listening

Workflow, template, dan demo runnable untuk analisis social listening: desain query → buang noise → summary sentimen/topik → insight.

## File

| Path | Fungsi |
|---|---|
| `workflow/query_builder.md` | Susun blok query, filter, dan template output |
| `workflow/noise_removal.md` | Aturan noise, cluster topik, format insight |
| `workflow/insight_template.md` | Template isian per request listening |
| `examples/dummy_social_listening_output.csv` | Contoh mention anonim |
| `notebooks/01_demo_social_listening.ipynb` | Demo runnable: mention sintetis → summary + Excel |

## Workflow

1. Konfirmasi tujuan: brand health, campaign, kompetitor, sentimen, atau isu.
2. Tentukan periode dan kanal; jangan terlalu luas.
3. Susun query dengan variasi keyword, hashtag, handle, kata konteks.
4. Filter kanal, tanggal, bahasa, lokasi.
5. Buang noise: spam, duplikat, keyword yang tidak relevan.
6. Export mention + screenshot/chart.
7. Cluster topik, label sentimen, ambil contoh representatif.
8. Tulis insight: apa yang terjadi, kenapa, dampak, next action.
9. Catat limitasi (jendela histori tool, cakupan).

## Catatan tools

Tool listening apa pun bisa dipakai (mis. Sprinklr, Brand24, Hootsuite). Repo ini tidak menyertakan credential tool klien atau raw export. Demo memakai data sintetis.

## Penting

- Jangan publish mention klien mentah, username, atau screenshot tanpa anonimisasi.
- Selalu tulis limitasi jika data hanya mencakup jendela pendek.
