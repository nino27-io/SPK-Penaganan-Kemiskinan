
from pathlib import Path

from flask import (
    Blueprint,
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for,
    current_app,
    send_file,
)
from werkzeug.utils import secure_filename

from src.data_loader import DATA_PATH

from web.services.spk_service import (
    create_workflow,
    get_workflow,
    get_evaluation_data,
    select_k,
    get_cluster_data,
    select_clusters,
    get_ahp_state,
    get_topsis_state,
    calculate_ahp_step,
    calculate_topsis_step,
    generate_template_dataset,
    get_ranking_data,
    CRITERIA_LABELS,
    DEFAULT_CRITERIA_TYPES,
    SAATY_SCALE,
)


main = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"xlsx"}


def get_current_workflow_id():
    return session.get("workflow_id")


def require_workflow():
    workflow_id = get_current_workflow_id()

    if not workflow_id:
        flash("Silakan pilih dataset terlebih dahulu.", "warning")
        return None

    try:
        get_workflow(workflow_id)
    except ValueError:
        session.pop("workflow_id", None)
        flash("Sesi analisis tidak ditemukan. Mulai kembali.", "warning")
        return None

    return workflow_id


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


WORKFLOW_STEP_DEFINITIONS = (
    ("main.input_dataset", "Input Data", "Sumber & validasi data"),
    ("main.evaluasi_cluster", "Evaluasi K-Means", "Silhouette, DBI, inertia"),
    (
        "main.profil_cluster",
        "Penetapan Wilayah Sasaran",
        "Cluster prioritas intervensi",
    ),
    ("main.konfigurasi_ahp", "Pembobotan AHP", "Uji logika penilaian"),
    ("main.konfigurasi_topsis", "Konfigurasi TOPSIS", "Orientasi kriteria"),
    ("main.hasil_ranking", "Hasil Ranking", "Prioritas intervensi"),
)


def _resolve_workflow_state():
    """Ambil state workflow aktif tanpa memicu flash atau redirect."""

    workflow_id = session.get("workflow_id")

    if not workflow_id:
        return None

    try:
        return get_workflow(workflow_id)
    except ValueError:
        return None


def build_stepper_context(state, endpoint):
    """Susun status enam tahapan workflow untuk indikator progres.

    Status hanya diturunkan dari data workflow yang benar-benar tersedia
    (dataset, selected_k, alternatives, ahp_weights + konsistensi, dan
    topsis_results). Tidak membuat state baru dan tidak mengubah guard.
    """

    if state is None:
        completed = [False] * len(WORKFLOW_STEP_DEFINITIONS)
    else:
        ahp_consistency = state.get("ahp_consistency") or {}

        dataset_done = state.get("dataset") is not None
        evaluation_done = dataset_done and state.get("selected_k") is not None
        alternatives_done = (
            evaluation_done and state.get("alternatives") is not None
        )
        ahp_done = (
            alternatives_done
            and state.get("ahp_weights") is not None
            and bool(ahp_consistency.get("Konsisten"))
        )
        topsis_done = ahp_done and state.get("topsis_results") is not None

        completed = [
            dataset_done,
            evaluation_done,
            alternatives_done,
            ahp_done,
            topsis_done,
            topsis_done,
        ]

    endpoints = [definition[0] for definition in WORKFLOW_STEP_DEFINITIONS]

    current = endpoints.index(endpoint) + 1 if endpoint in endpoints else 1

    steps = []

    for index, (_, title, caption) in enumerate(
        WORKFLOW_STEP_DEFINITIONS,
        start=1,
    ):
        if index == current:
            status = "active"
        elif completed[index - 1]:
            status = "completed"
        else:
            status = "locked"

        steps.append({
            "number": index,
            "title": title,
            "caption": caption,
            "status": status,
        })

    return {
        "steps": steps,
        "current": current,
        "total": len(steps),
    }


@main.route("/")
def home():
    return render_template("home.html")


@main.route("/input-dataset", methods=["GET", "POST"])
def input_dataset():
    if request.method == "POST":
        source = request.form.get("source")

        try:
            if source == "default":
                workflow_id = create_workflow(
                    DATA_PATH,
                    "Dataset bawaan",
                )

            elif source == "upload":
                uploaded_file = request.files.get("dataset")

                if not uploaded_file or not uploaded_file.filename:
                    raise ValueError("Pilih file Excel terlebih dahulu.")

                if not allowed_file(uploaded_file.filename):
                    raise ValueError("Format file harus .xlsx.")

                upload_dir = Path(current_app.instance_path) / "uploads"
                upload_dir.mkdir(parents=True, exist_ok=True)

                filename = secure_filename(uploaded_file.filename)
                saved_path = upload_dir / filename

                uploaded_file.save(saved_path)

                workflow_id = create_workflow(
                    saved_path,
                    filename,
                )

            else:
                raise ValueError("Sumber dataset tidak valid.")

            session["workflow_id"] = workflow_id

            flash(
                "Dataset berhasil divalidasi dan dievaluasi.",
                "success",
            )

            return redirect(url_for("main.evaluasi_cluster"))

        except Exception as error:
            flash(str(error), "danger")

    return render_template(
        "input_dataset.html",
        stepper=build_stepper_context(
            _resolve_workflow_state(),
            "main.input_dataset",
        ),
    )


@main.route("/evaluasi-cluster")
def evaluasi_cluster():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        data = get_evaluation_data(workflow_id)
        return render_template(
            "evaluasi_cluster.html",
            data=data,
            stepper=build_stepper_context(
                get_workflow(workflow_id),
                "main.evaluasi_cluster",
            ),
        )

    except Exception as error:
        flash(str(error), "danger")
        return redirect(url_for("main.input_dataset"))


@main.route("/pilih-cluster", methods=["POST"])
def pilih_cluster():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        selected_k = request.form.get("selected_k")

        if not selected_k:
            raise ValueError("Pilih nilai K terlebih dahulu.")

        select_k(workflow_id, selected_k)

        flash(
            f"K={selected_k} berhasil dipilih.",
            "success",
        )

        return redirect(url_for("main.profil_cluster"))

    except Exception as error:
        flash(str(error), "danger")
        return redirect(url_for("main.evaluasi_cluster"))


@main.route("/profil-cluster")
def profil_cluster():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        data = get_cluster_data(workflow_id)

        return render_template(
            "profil_cluster.html",
            data=data,
            criteria_labels=CRITERIA_LABELS,
            stepper=build_stepper_context(
                get_workflow(workflow_id),
                "main.profil_cluster",
            ),
        )

    except Exception as error:
        flash(str(error), "danger")
        return redirect(url_for("main.evaluasi_cluster"))


@main.route("/pilih-alternatif", methods=["POST"])
def pilih_alternatif():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        selected_clusters = request.form.getlist("clusters")

        total = select_clusters(
            workflow_id,
            selected_clusters,
        )

        flash(
            f"{total} wilayah sasaran berhasil ditetapkan dari cluster terpilih.",
            "success",
        )

        return redirect(url_for("main.konfigurasi_ahp"))

    except Exception as error:
        flash(str(error), "danger")
        return redirect(url_for("main.profil_cluster"))


@main.route("/konfigurasi-ahp", methods=["GET", "POST"])
def konfigurasi_ahp():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        state = get_workflow(workflow_id)

        if state["alternatives"] is None:
            flash("Tetapkan wilayah sasaran terlebih dahulu.", "warning")
            return redirect(url_for("main.profil_cluster"))

        if request.method == "POST":
            result = calculate_ahp_step(
                workflow_id,
                request.form,
            )

            consistency = result["consistency"]

            if consistency["Konsisten"]:
                flash(
                    "Uji Konsistensi Matriks berhasil. Matriks konsisten "
                    f"(CR = {consistency['Consistency Ratio']:.4f}). "
                    "Bobot prioritas tersedia untuk TOPSIS.",
                    "success",
                )
            else:
                flash(
                    "Uji Konsistensi Matriks: matriks belum konsisten "
                    f"(CR = {consistency['Consistency Ratio']:.4f}). "
                    "Silakan sesuaikan perbandingan hingga CR < 0,10.",
                    "danger",
                )

            return redirect(url_for("main.konfigurasi_ahp"))

        ahp_state = get_ahp_state(workflow_id)

        return render_template(
            "konfigurasi_ahp.html",
            initial_values=ahp_state["initial_values"],
            saaty_scale=SAATY_SCALE,
            criteria_names=[
                "Jumlah Penduduk Miskin",
                "P1",
                "P2",
                "Pendidikan <SD",
                "Tamat SD/SMP",
                ">=SMA",
            ],
            criteria_labels=CRITERIA_LABELS,
            consistency=ahp_state["consistency"],
            consistency_records=ahp_state["consistency_records"],
            is_consistent=ahp_state["is_consistent"],
            cr_value=ahp_state["cr_value"],
            weights=ahp_state["weights"],
            total_alternatif=len(state["alternatives"]),
            stepper=build_stepper_context(
                state,
                "main.konfigurasi_ahp",
            ),
        )

    except Exception as error:
        flash(str(error), "danger")
        return redirect(url_for("main.konfigurasi_ahp"))


@main.route("/konfigurasi-topsis", methods=["GET", "POST"])
def konfigurasi_topsis():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        state = get_workflow(workflow_id)

        if state["alternatives"] is None:
            flash("Tetapkan wilayah sasaran terlebih dahulu.", "warning")
            return redirect(url_for("main.profil_cluster"))

        if (
            state.get("ahp_weights") is None
            or state.get("ahp_consistency") is None
            or not state["ahp_consistency"].get("Konsisten")
        ):
            flash(
                "Selesaikan Uji Logika Penilaian AHP terlebih dahulu "
                "sebelum konfigurasi TOPSIS.",
                "warning",
            )
            return redirect(url_for("main.konfigurasi_ahp"))

        if request.method == "POST":
            calculate_topsis_step(
                workflow_id,
                request.form,
            )

            flash(
                "Perhitungan TOPSIS berhasil dilakukan.",
                "success",
            )

            return redirect(url_for("main.hasil_ranking"))

        topsis_state = get_topsis_state(workflow_id)

        return render_template(
            "konfigurasi_topsis.html",
            criteria_labels=CRITERIA_LABELS,
            criteria_columns=list(DEFAULT_CRITERIA_TYPES.keys()),
            default_types=topsis_state["criteria_types"],
            weights=topsis_state["weights"],
            consistency=topsis_state["consistency"],
            total_alternatif=topsis_state["total_alternatif"],
            selected_clusters=topsis_state["selected_clusters"],
            alternatives=topsis_state["alternatives"],
            stepper=build_stepper_context(
                state,
                "main.konfigurasi_topsis",
            ),
        )

    except Exception as error:
        flash(str(error), "danger")
        return redirect(url_for("main.konfigurasi_ahp"))


@main.route("/hasil-ranking")
def hasil_ranking():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        state = get_workflow(workflow_id)
        data = get_ranking_data(workflow_id)

        return render_template(
            "hasil_ranking.html",
            data=data,
            criteria_labels=CRITERIA_LABELS,
            stepper=build_stepper_context(state, "main.hasil_ranking"),
        )

    except Exception as error:
        flash(str(error), "warning")
        return redirect(url_for("main.konfigurasi_topsis"))


@main.route("/unduh-template")
@main.route("/download-template")
def download_template():
    buffer = generate_template_dataset()

    return send_file(
        buffer,
        as_attachment=True,
        download_name="template_dataset_kemiskinan.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@main.route("/health")
def health():
    return {
        "status": "success",
        "message": "SPK Kemiskinan berjalan dengan baik.",
    }
