
import pandas as pd

from src.topsis import calculate_topsis, CRITERIA_TYPES


def _compare_rankings(baseline, comparison):
    """Membandingkan dua hasil peringkat TOPSIS."""
    ranking_baseline = baseline.set_index("no")["peringkat"]
    ranking_comparison = comparison.set_index("no")["peringkat"]

    top10_baseline = set(
        baseline.nsmallest(10, "peringkat")["no"]
    )
    top10_comparison = set(
        comparison.nsmallest(10, "peringkat")["no"]
    )

    return {
        "spearman": ranking_baseline.corr(
            ranking_comparison,
            method="spearman"
        ),
        "top10_sama": len(top10_baseline & top10_comparison)
    }


def analyze_weight_sensitivity(alternatives, ahp_weights):
    """Menguji perubahan bobot setiap kriteria sebesar -10% dan +10%."""
    baseline = calculate_topsis(alternatives, ahp_weights)

    results = []

    for criterion in ahp_weights["Kriteria"]:
        for change in [0.90, 1.10]:
            test_weights = ahp_weights.copy()

            test_weights.loc[
                test_weights["Kriteria"] == criterion, "Bobot"
            ] *= change

            test_weights["Bobot"] /= test_weights["Bobot"].sum()

            test_result = calculate_topsis(
                alternatives,
                test_weights
            )

            comparison = _compare_rankings(
                baseline,
                test_result
            )

            results.append({
                "kriteria": criterion,
                "perubahan": change,
                "spearman": comparison["spearman"],
                "top10_sama": comparison["top10_sama"]
            })

    return pd.DataFrame(results)


def analyze_orientation_sensitivity(alternatives, ahp_weights):
    """Menguji perubahan orientasi pendidikan SD/SMP menjadi cost."""
    baseline = calculate_topsis(alternatives, ahp_weights)

    test_orientation = CRITERIA_TYPES.copy()
    test_orientation["pendidikan_sd_smp"] = "cost"

    test_result = calculate_topsis(
        alternatives,
        ahp_weights,
        criteria_types=test_orientation
    )

    comparison = _compare_rankings(
        baseline,
        test_result
    )

    return pd.DataFrame([{
        "skenario": "pendidikan_sd_smp menjadi cost",
        "spearman": comparison["spearman"],
        "top10_sama": comparison["top10_sama"]
    }])
