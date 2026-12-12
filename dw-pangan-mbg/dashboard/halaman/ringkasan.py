"""Halaman Ringkasan: gambaran besar dalam satu layar (KPI, indeks harga, temuan utama)."""
import pandas as pd
import plotly.express as px
import streamlit as st

import data
import tema


def _kpi(d):
    hl, yoy, sa = d["v_harga_lengkap"], d["v_harga_yoy"], d["v_status_acuan"]
    kel, sp = d["v_kelengkapan"], d["v_sppg_snapshot"]
    p_akhir = data.periode_terbaru(d)
    t_akhir = hl["tanggal"].max()

    yoy_nas = yoy[(yoy["level_wilayah"] == "nasional") & (yoy["periode_bulan"] == p_akhir)]
    rata_yoy = yoy_nas["perubahan_yoy_pct"].mean()

    sa_akhir = sa[(sa["tanggal"] == sa["tanggal"].max()) & (sa["level_wilayah"] == "kab_kota")]
    n_atas = int((sa_akhir["status_acuan"] == "Di atas acuan").sum())
    pct_atas = 100 * n_atas / len(sa_akhir) if len(sa_akhir) else float("nan")

    pct_lengkap = 100 * kel["periode_terisi"].sum() / kel["periode_seharusnya"].sum()
    kab = kel[kel["level_wilayah"] == "kab_kota"]
    pct_kab = 100 * kab["periode_terisi"].sum() / kab["periode_seharusnya"].sum()

    nas = sp[sp["level_wilayah"] == "nasional"].sort_values("tanggal_snapshot")
    prov = sp[sp["level_wilayah"] == "provinsi"].groupby("tanggal_snapshot")["jumlah_sppg"].agg(["sum", "count"])
    prov = prov[prov["count"] >= 30]
    kandidat = []
    if len(nas):
        kandidat.append((nas["tanggal_snapshot"].iloc[-1], nas["jumlah_sppg"].iloc[-1], "angka nasional"))
    if len(prov):
        kandidat.append((prov.index[-1], prov["sum"].iloc[-1], "jumlah %d provinsi" % prov["count"].iloc[-1]))
    sppg = max(kandidat, key=lambda x: x[0]) if kandidat else None

    hari_mbg = int(hl["hari_sejak_mbg"].max())
    tema.baris_kartu([
        ("Periode data terbaru", tema.tanggal_id(t_akhir, pendek=True), "%s hari sejak MBG dimulai" % tema.angka(hari_mbg)),
        ("Kenaikan harga tahunan", tema.persen(rata_yoy, tanda=True), "rata-rata 10 komoditas, nasional"),
        ("Kab/kota di atas HAP/HET", tema.persen(pct_atas),
         "%s dari %s pasangan kab/kota–komoditas" % (tema.angka(n_atas), tema.angka(len(sa_akhir)))),
        ("Kelengkapan data", tema.persen(pct_lengkap), "kab/kota %s" % tema.persen(pct_kab)),
        ("SPPG beroperasi", tema.angka(sppg[1]) if sppg else "-",
         ("%s (%s)" % (tema.tanggal_id(sppg[0], pendek=True), sppg[2])) if sppg else ""),
    ])


def _temuan(d):
    yoy, sa = d["v_harga_yoy"], d["v_status_acuan"]
    dis, sv = d["v_disparitas_provinsi"], d["v_harga_vs_sppg_provinsi"]
    p_akhir = data.periode_terbaru(d)
    baris = []

    y = yoy[(yoy["level_wilayah"] == "nasional") & (yoy["periode_bulan"] == p_akhir)].dropna(subset=["perubahan_yoy_pct"])
    if len(y):
        naik = y.loc[y["perubahan_yoy_pct"].idxmax()]
        turun = y.loc[y["perubahan_yoy_pct"].idxmin()]
        baris.append("Kenaikan tahunan tertinggi: <b>%s</b> (%s), terendah: <b>%s</b> (%s)."
                     % (naik["nama_komoditas"], tema.persen(naik["perubahan_yoy_pct"], tanda=True),
                        turun["nama_komoditas"], tema.persen(turun["perubahan_yoy_pct"], tanda=True)))

    s = sa[(sa["tanggal"] == sa["tanggal"].max()) & (sa["level_wilayah"] == "kab_kota")]
    if len(s):
        porsi = s.assign(atas=s["status_acuan"] == "Di atas acuan").groupby("nama_komoditas")["atas"].mean()
        k = porsi.idxmax()
        baris.append("Komoditas paling sering melewati acuan harga: <b>%s</b>, di %s kab/kota yang diamati."
                     % (k, tema.persen(100 * porsi.max())))

    dd = dis[dis["periode_bulan"] == p_akhir]
    if len(dd):
        r = dd.loc[dd["koef_variasi_antarprov_pct"].idxmax()]
        baris.append("Selisih harga antarprovinsi paling lebar: <b>%s</b> (koefisien variasi %s; "
                     "termurah %s, termahal %s)." % (r["nama_komoditas"], tema.persen(r["koef_variasi_antarprov_pct"]),
                                                    tema.rupiah(r["harga_terendah"]), tema.rupiah(r["harga_tertinggi"])))

    if len(sv):
        kor = sv.groupby("nama_komoditas").apply(
            lambda g: g["jumlah_sppg"].corr(g["perubahan_yoy_pct"]), include_groups=False).dropna()
        if len(kor):
            baris.append("Hubungan jumlah SPPG dengan kenaikan harga paling kuat pada <b>%s</b> (r = %s). "
                         "Korelasi ini belum membuktikan sebab-akibat." % (kor.idxmax(), tema.angka(kor.max(), 2)))
    tema.temuan("<br>".join("• " + b for b in baris) if baris else "Belum ada temuan.")


def tampil(d, info):
    hl = d["v_harga_lengkap"]
    per = data.daftar_periode(d)
    tema.banner(
        "Dashboard data warehouse",
        "Pemantauan Harga Pangan & Program MBG",
        "Harga 10 komoditas strategis PIHPS Bank Indonesia di 145 wilayah Indonesia, "
        "dikaitkan dengan jumlah SPPG program Makan Bergizi Gratis.",
        chips=["%s – %s" % (tema.periode_id(per[0]), tema.periode_id(per[-1])),
               "%d komoditas" % hl["nama_komoditas"].nunique(),
               "%d wilayah" % hl["wilayah_key"].nunique(),
               "%s baris harga" % tema.angka(len(hl)),
               "Sumber: %s" % info["sumber"]],
    )
    _kpi(d)

    tema.judul_bagian("Indeks harga nasional per komoditas",
                      "Harga Januari 2024 = 100. Garis putus-putus menandai dimulainya MBG (6 Januari 2025); "
                      "angka di samping nama = indeks periode terbaru.")
    nas = data.indeks_harga(hl[hl["level_wilayah"] == "nasional"])
    urut = (nas.sort_values("tanggal").groupby("nama_komoditas")["indeks"].last()
            .sort_values(ascending=False).index.tolist())
    fig = px.line(nas, x="tanggal", y="indeks", facet_col="nama_komoditas", facet_col_wrap=5,
                  category_orders={"nama_komoditas": urut}, facet_row_spacing=0.16, facet_col_spacing=0.03,
                  labels={"tanggal": "", "indeks": ""}, custom_data=["nama_komoditas", "harga_rp"])
    fig.update_traces(line=dict(color=tema.HIJAU["daun"], width=2.2),
                      hovertemplate="<b>%{customdata[0]}</b><br>%{x|%d %b %Y}<br>Indeks %{y:.1f}"
                                    "<br>Harga Rp%{customdata[1]:,.0f}<extra></extra>")
    terakhir = nas.sort_values("tanggal").groupby("nama_komoditas")["indeks"].last()

    def judul_panel(a):
        kom = a.text.split("=")[-1]
        a.update(text="<b>%s</b>  %s" % (kom, tema.angka(terakhir.get(kom), 1)), font=dict(size=14))

    fig.for_each_annotation(judul_panel)
    fig.add_hline(y=100, line_color=tema.HIJAU["pucat"], line_width=1)
    fig.add_vline(x="2025-01-06", line_dash="dash", line_color=tema.HIJAU["hutan"], line_width=1)
    fig.update_yaxes(matches=None, showticklabels=True, tickfont=dict(size=10))
    fig.update_xaxes(tickformat="%b %y", nticks=4, tickfont=dict(size=10))
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10))
    tema.tampilkan(fig, 520)

    kiri, kanan = st.columns([1.1, 1])
    with kiri:
        tema.judul_bagian("Perubahan harga tahunan", "Periode terbaru dibanding bulan yang sama tahun lalu, nasional")
        p_akhir = per[-1]
        y = d["v_harga_yoy"]
        y = y[(y["level_wilayah"] == "nasional") & (y["periode_bulan"] == p_akhir)].sort_values("perubahan_yoy_pct")
        fig = px.bar(y, x="perubahan_yoy_pct", y="nama_komoditas", orientation="h",
                     color="perubahan_yoy_pct", color_continuous_scale=tema.SKALA_HIJAU[1:],
                     text=y["perubahan_yoy_pct"].map(lambda v: tema.persen(v, tanda=True)),
                     labels={"perubahan_yoy_pct": "Perubahan tahunan (%)", "nama_komoditas": ""})
        fig.update_traces(textposition="outside", cliponaxis=False,
                          hovertemplate="<b>%{y}</b><br>%{x:.2f}%<extra></extra>")
        lo, hi = min(y["perubahan_yoy_pct"].min(), 0), max(y["perubahan_yoy_pct"].max(), 0)
        lebar = hi - lo
        fig.update_xaxes(range=[lo - 0.18 * lebar, hi + 0.2 * lebar])
        fig.update_layout(coloraxis_showscale=False, margin=dict(t=20))
        tema.tampilkan(fig, 400)
    with kanan:
        tema.judul_bagian("Temuan utama", "Dihitung otomatis dari data terbaru")
        _temuan(d)

    tema.judul_bagian("Harga nasional terbaru", "Harga per satuan standar dan perubahannya")
    nas_all = hl[hl["level_wilayah"] == "nasional"].sort_values("tanggal")
    tabel = []
    for kom, g in nas_all.groupby("nama_komoditas"):
        g = g.set_index("periode_bulan")["harga_rp"]
        akhir = g.iloc[-1]
        lalu = g.iloc[-2] if len(g) > 1 else float("nan")
        th_lalu = g.get("%d%s" % (int(per[-1][:4]) - 1, per[-1][4:]), float("nan"))
        tabel.append({"Komoditas": kom,
                      "Harga terbaru": tema.rupiah(akhir),
                      "vs bulan sebelumnya": tema.persen(100 * (akhir / lalu - 1), tanda=True),
                      "vs tahun lalu": tema.persen(100 * (akhir / th_lalu - 1), tanda=True),
                      "Satuan": nas_all.loc[nas_all["nama_komoditas"] == kom, "satuan_standar"].iloc[0]})
    st.dataframe(pd.DataFrame(tabel), hide_index=True)
