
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
    get_ahp_initial_data,
    calculate_ranking,
    get_ranking_data,
    CRITERIA_LABELS,
    DEFAULT_CRITERIA_TYPES,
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

    return render_template("input_dataset.html")


@main.route("/evaluasi-cluster")
def evaluasi_cluster():
    workflow_id = require_workflow()

    if not workflow_id:
        return redirect(url_for("main.input_dataset"))

    try:
        data = get_evaluation_data(workflow_id)
        return render_template("evaluasi_cluster.html", data=data)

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
            f"{total} wilayah dari cluster terpilih menjadi alternatif TOPSIS.",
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
            flash("Pilih cluster alternatif terlebih dahulu.", "warning")
            return redirect(url_for("main.profil_cluster"))

        if request.method == "POST":
            result = calculate_ranking(
                workflow_id,
                request.form,
            )

            flash(
                "Perhitungan AHP dan TOPSIS berhasil dilakukan.",
                "success",
            )

            return redirect(url_for("main.hasil_ranking"))

        initial_values = get_ahp_initial_data()

        return render_template(
            "konfigurasi_ahp.html",
            initial_values=initial_values,
            criteria_names=[
                "Jumlah Penduduk Miskin",
                "P1",
                "P2",
                "Pendidikan <SD",
                "Tamat SD/SMP",
                ">=SMA",
            ],
            criteria_labels=CRITERIA_LABELS,
            criteria_columns=list(DEFAULT_CRITERIA_TYPES.keys()),
            default_types=DEFAULT_CRITERIA_TYPES,
            total_alternatif=len(state["alternatives"]),
            previous_consistency=state["ahp_consistency"],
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
        data = get_ranking_data(workflow_id)

        return render_template(
            "hasil_ranking.html",
            data=data,
            criteria_labels=CRITERIA_LABELS,
        )

    except Exception as error:
        flash(str(error), "warning")
        return redirect(url_for("main.konfigurasi_ahp"))


@main.route("/health")
def health():
    return {
        "status": "success",
        "message": "SPK Kemiskinan berjalan dengan baik.",
    }
