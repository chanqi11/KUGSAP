from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from database.mongodb import patients_collection, users_collection
from security.aes_utils import encrypt_data, decrypt_data
from security.hash_utils import generate_hash
from security.rsa_utils import sign_data_hash, verify_signature
from mapreduce.analysis import (
    disease_map_reduce,
    simulate_map_phase,
    simulate_shuffle_phase,
    simulate_reduce_phase
)
import functools

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = "cok_gizli_bir_key_buraya"


# --- LOGIN REQUIRED ---
def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


#
def mask_tc(tc_no):
    if not tc_no or len(tc_no) < 5:
        return "***********"
    return tc_no[:3] + "******" + tc_no[-2:]


def mask_name(name):
    if not name:
        return "ANONIM"
    return name[0] + "***"


# --- LOGIN ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    if request.method == 'POST':
        username_input = request.form['username']
        password_input = request.form['password']

        user = users_collection.find_one({"username": username_input})

        if user:
            if generate_hash(password_input) == user['password']:
                session['logged_in'] = True
                session['user'] = username_input
                session['role'] = user.get("role", "analyst")  
                return redirect(url_for('dashboard'))
            else:
                error = 'Invalid password!'
        else:
            error = 'User not found!'

    return render_template('login.html', error=error)


# --- LOGOUT ---
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# --- DASHBOARD ---
@app.route('/')
@login_required
def dashboard():
    total_patients = patients_collection.count_documents({})
    return render_template(
        'dashboard.html',
        toplam=total_patients,
        user=session.get('user'),
        role=session.get('role') 
    )


# hasta ekleme kısmı
@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_patient():

    disease_list = sorted(patients_collection.distinct("hastalik"))

    if request.method == 'POST':
        raw_tc = request.form.get('tc_no')
        raw_name = request.form.get('isim')
        raw_disease = request.form.get('hastalik')

        encrypted_tc = encrypt_data(raw_tc)
        encrypted_name = encrypt_data(raw_name)

        data_hash = generate_hash(f"{raw_tc}{raw_name}{raw_disease}")
        rsa_signature = sign_data_hash(data_hash)

        patient_document = {
            "tc_no": encrypted_tc,
            "isim": encrypted_name,
            "hastalik": raw_disease,
            "data_hash": data_hash,
            "rsa_signature": rsa_signature
        }

        patients_collection.insert_one(patient_document)
        return redirect(url_for('dashboard'))

    return render_template('add_patient.html', hastaliklar=disease_list)


# --- LIST PATIENTS ---
@app.route('/patients')
@login_required
def list_patients():
    all_patients = list(patients_collection.find({}).limit(100))
    #all_patients = list(patients_collection.find({}).sort("_id", -1).limit(100)) en sona eklenenler buradan yapılır.
    decrypted_patients = []
    role = session.get("role", "analyst")

    for patient in all_patients:
        tc_no = decrypt_data(patient["tc_no"])
        name = decrypt_data(patient["isim"])
        disease = patient["hastalik"]

        current_hash = generate_hash(f"{tc_no}{name}{disease}")

        hash_valid = current_hash == patient.get("data_hash")

        signature_valid = verify_signature(
            patient.get("data_hash", ""),
            patient.get("rsa_signature", "")
        )

        is_valid = hash_valid and signature_valid

       
        if role == "doctor":
            display_tc = mask_tc(tc_no)
            display_name = mask_name(name)
        else:
            display_tc = "ANONIM"
            display_name = "ANONIM"

        decrypted_patients.append({
            "tc_no": display_tc,
            "isim": display_name,
            "hastalik": disease,
            "is_valid": is_valid
        })

    return render_template('patients.html', hastalar=decrypted_patients)


# --- MAPREDUCE ANALYSIS ---
@app.route('/analysis')
@login_required
def show_analysis():
    try:
        results = disease_map_reduce()

        return render_template(
            'analysis.html',
            istatistikler=results
        )

    except Exception as error:
        return "MapReduce Error: " + str(error)


# --- MAPREDUCE DEMO ---
@app.route('/mapreduce-demo')
@login_required
def mapreduce_demo():
    mapped = simulate_map_phase(limit=100)
    shuffled = simulate_shuffle_phase(mapped)
    reduced = simulate_reduce_phase(mapped)

    return render_template(
        'mapreduce_demo.html',
        map_data=mapped,
        shuffle_data=shuffled,
        reduce_data=reduced
    )


# --- RUN ---
if __name__ == '__main__':
    app.run(debug=True)