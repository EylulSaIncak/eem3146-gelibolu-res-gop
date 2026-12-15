import numpy as np
import pandas as pd


def strateji_degerlendir(veri: pd.DataFrame, teklif_sutunu: str, ceza_orani: float = 0.0) -> dict:
    q_gercek = veri["gen_mwh"].fillna(0.0).clip(lower=0.0).values
    q_teklif = veri[teklif_sutunu].fillna(0.0).clip(lower=0.0).values
    ptf = veri["PTF"].fillna(0.0).values
    smf = veri["SMF"].fillna(0.0).values
    pdf_fiyat = veri["Pozitif Dengesizlik Fiyatı (TL/MWh)"].fillna(0.0).values
    ndf_fiyat = veri["Negatif Dengesizlik Fiyatı (TL/MWh)"].fillna(0.0).values

    gop_gelir = q_teklif * ptf
    dengesizlik = q_gercek - q_teklif
    mahsup = np.where(dengesizlik >= 0.0, dengesizlik * pdf_fiyat, dengesizlik * ndf_fiyat)
    ceza = np.abs(dengesizlik) * np.maximum(ptf, smf) * ceza_orani
    net_gelir = gop_gelir + mahsup - ceza

    return {
        "GOP_Geliri_M_TL": round(gop_gelir.sum() / 1e6, 2),
        "Dengesizlik_Mahsup_M_TL": round(mahsup.sum() / 1e6, 2),
        "Ceza_Tutari_M_TL": round(ceza.sum() / 1e6, 2),
        "Net_Gelir_M_TL": round(net_gelir.sum() / 1e6, 2),
        "Mutlak_Dengesizlik_GWh": round(np.abs(dengesizlik).sum() / 1e3, 2),
        "MAE_MWh": round(float(np.mean(np.abs(q_gercek - q_teklif))), 2),
        "RMSE_MWh": round(float(np.sqrt(np.mean((q_gercek - q_teklif) ** 2))), 2),
    }


def calistir():
    df = pd.read_csv("veri_seti/gelibolu_res_2025_epias_veri.csv")
    df["dt"] = pd.to_datetime(df["dt"])
    df = df.sort_values("dt").reset_index(drop=True)
    df["saat"] = df["dt"].dt.hour

    df["gecikme_48s"] = df["gen_mwh"].shift(48)
    df["gecikme_168s"] = df["gen_mwh"].shift(168)
    df["saatlik_ort_14g"] = df.groupby("saat")["gen_mwh"].transform(
        lambda s: s.shift(2).rolling(14, min_periods=1).mean()
    )
    df["saatlik_std_14g"] = df.groupby("saat")["gen_mwh"].transform(
        lambda s: s.shift(2).rolling(14, min_periods=2).std().fillna(10.0)
    )

    df["tahmin_uretim"] = (
        0.55 * df["saatlik_ort_14g"].fillna(df["gen_mwh"].expanding().mean().shift(1).fillna(df["gen_mwh"].iloc[0]))
        + 0.25 * df["gecikme_48s"].fillna(df["saatlik_ort_14g"]).fillna(0.0)
        + 0.20 * df["gecikme_168s"].fillna(df["gecikme_48s"]).fillna(0.0)
    ).clip(lower=0.0)

    ptf_bek = df["PTF"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values
    pdf_bek = df["Pozitif Dengesizlik Fiyatı (TL/MWh)"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values
    ndf_bek = df["Negatif Dengesizlik Fiyatı (TL/MWh)"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values

    mu = df["tahmin_uretim"].values
    sigma = np.clip(df["saatlik_std_14g"].values, 5.0, 45.0)
    ceza_orani = 0.0

    rng = np.random.default_rng(42)
    z = rng.standard_normal((len(df), 200))
    senaryolar = np.clip(mu[:, None] + sigma[:, None] * z, 0.0, None)

    k_adaylar = np.linspace(-0.6, 0.6, 25)
    opt_teklif = np.zeros(len(df))
    for i in range(len(df)):
        aday_q = np.clip(mu[i] + k_adaylar * sigma[i], 0.0, None)
        imb_s = senaryolar[i][None, :] - aday_q[:, None]
        mahsup_s = np.where(imb_s >= 0.0, imb_s * pdf_bek[i], imb_s * ndf_bek[i])
        getiri = aday_q[:, None] * ptf_bek[i] + mahsup_s
        opt_teklif[i] = aday_q[np.argmax(getiri.mean(axis=1))]

    df["bid_base"] = df["gecikme_48s"].fillna(df["tahmin_uretim"]).clip(lower=0.0)
    df["bid_point"] = df["tahmin_uretim"].clip(lower=0.0)
    df["bid_opt"] = opt_teklif

    ozet = pd.DataFrame([
        {"Strateji": "Baz Senaryo (48s Gecikmeli)", **strateji_degerlendir(df, "bid_base", ceza_orani)},
        {"Strateji": "Nokta Tahmin Teklifi", **strateji_degerlendir(df, "bid_point", ceza_orani)},
        {"Strateji": "Optimize Edilmiş Teklif", **strateji_degerlendir(df, "bid_opt", ceza_orani)},
    ])
    print(ozet.to_string(index=False))
    ozet.to_csv("cikti_sonuclar/strateji_ozet_tablosu.csv", index=False)


if __name__ == "__main__":
    calistir()
