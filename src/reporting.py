
def summarize_topsis_by_cluster(results):
    summary = (
        results.groupby("cluster")
        .agg(
            jumlah_wilayah=("no", "count"),
            preferensi_min=("nilai_preferensi", "min"),
            preferensi_rata_rata=("nilai_preferensi", "mean"),
            preferensi_maks=("nilai_preferensi", "max"),
        )
        .reset_index()
    )

    return summary
