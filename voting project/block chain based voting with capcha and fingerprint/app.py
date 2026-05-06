from flask import Flask, render_template, request, redirect, url_for, flash, session,jsonify
import mysql.connector as mq
from mysql.connector import Error
from markupsafe import Markup
from datetime import datetime
from werkzeug.utils import secure_filename
from datetime import datetime
from collections import Counter
import embeddings
import recognition
import blockchain
from collections import Counter
from flask_mail import Mail, Message
import random
import string
from datetime import date, timedelta
from pyfingerprint.pyfingerprint import PyFingerprint
import time
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key'
myblockchain = blockchain.Blockchain()


# Configure Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = 'ddarshangowda035@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = 'iiayuyzxzogvtkyd'  # Replace with your email password
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
mail = Mail(app)

# OTP storage
otp_store = {}
COM = 'COM3'

# Route to send OTP
@app.route('/send_otp', methods=['POST'])
def send_otp():
    data = request.get_json()
    email = data.get('email')

    # Generate OTP
    otp = ''.join(random.choices(string.digits, k=6))
    otp_store[email] = {'otp': otp, 'expiry': time.time() + 300}  # OTP expires in 5 minutes
    session[email]=otp
    print(otp)

    # Send OTP email
    msg = Message('Your OTP Code', sender='your_email@gmail.com', recipients=[email])
    msg.body = f'Your OTP code is {otp}'
    try:
        mail.send(msg)
        return jsonify({"status": "success"}), 200
    except Exception as e:
        print(str(e))
        return jsonify({"status": "fail"}), 400

# Route to verify OTP
@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    data = request.get_json()
    otp = data.get('otp')
    email = data.get('email')  # Get email from form, or you can pass via the API as well
    otp_store = session[email]
    if email in otp_store:

        return jsonify({"status": "success"}), 200
    else:
        return jsonify({"status": "fail"}), 400
    

def send_otp_email(to_email, otp):
    # Send OTP email
    msg = Message('Your OTP Code', sender='your_email@gmail.com', recipients=[to_email])
    msg.body = f'Your OTP code is {otp}'
    print("otp is",otp)
    try:
        mail.send(msg)
    except Exception as e:
        print(str(e))


def dbconnection():
    con = mq.connect(host='localhost', database='facebvotingwebfp',user='root',password='root')
    return con

@app.route('/')
def home():
    con = dbconnection()
    cursor = con.cursor()
    
    # Get tomorrow's date in YYYY-MM-DD format
    tomorrow = date.today() + timedelta(days=1)
    tomorrow_str = tomorrow.strftime('%Y-%m-%d')
    
    # Fetch elections with date >= tomorrow
    cursor.execute("SELECT * FROM upcomingelections WHERE date >= %s ORDER BY date ASC", (tomorrow_str,))
    elections = cursor.fetchall()
    
    # elections will be a list of tuples
    return render_template('index.html', title='home', elections=elections)

@app.route('/loginpage')
def loginpage():
    return render_template('login.html',title='login')


@app.route('/registerpage')
def registerpage():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from constituencies")
    res = cursor.fetchall()
    return render_template('register.html',res=res)


@app.route('/addcandidatepage')
def addcandidatepage():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from constituencies")
    res = cursor.fetchall()
    return render_template('addcandidate.html',res=res)

@app.route('/addconstituencypage')
def addconstituencypage():
    return render_template('addcons.html')

@app.route('/new_captcha')
def new_captcha():
    import random, string
    captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    session['captcha_text'] = captcha_text
    return captcha_text


@app.route('/verify_voter', methods=['GET', 'POST'])
def verify_voter():
    if request.method == 'GET':
        # Generate random captcha
        captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        session['captcha_text'] = captcha_text
        
        # Generate OTP and send to voter email
        voter_email = session.get('voter_email')
        otp = random.randint(100000, 999999)
        
        session['otp'] = str(otp)
        print("otp is",otp)
        send_otp_email(voter_email, otp)
        
        return render_template('verify_voter.html', captcha=captcha_text)
    
    if request.method == 'POST':
        entered_captcha = request.form['captcha']
        entered_otp = request.form['otp']

        if entered_captcha != session.get('captcha_text'):
            flash(Markup("<h3>Failed! Wrong Captcha. Try again.</h3>"))
            return redirect(url_for('verify_voter'))

        if entered_otp != session.get('otp'):
            flash(Markup("<h3>Failed! Invalid OTP. Check your email.</h3>"))
            return redirect(url_for('verify_voter'))

        # Verification successful, show candidates
        cid = session.get('cid')
        return redirect(url_for('vviewcandidates', cid=cid))
    
@app.route('/viewmynominations')
def viewmynominations():
    # Fetch all nominations
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * FROM nomination where id='{}'".format(session['cid']))
    res = cursor.fetchall()
    return render_template("viewmynomination.html", res=res)

@app.route('/verify_fingerprint', methods=['POST'])
def verify_fingerprint_route():
    try:
        f = PyFingerprint(COM, 57600, 0xFFFFFFFF, 0x00000000)

        if not f.verifyPassword():
            return jsonify({"status": "error"})

        while not f.readImage():
            pass

        f.convertImage(0x01)

        result = f.searchTemplate()

        if result[0] >= 0:
            return jsonify({"status": "success", "id": result[0]})
        else:
            return jsonify({"status": "error"})

    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['user']
        password = request.form['password']
        fpid = request.form["fingerprint_id"]
        ltype = request.form['ltype']
        con = dbconnection()
        cursor = con.cursor()
        if ltype=='eauthority':
            
            cursor.execute("select * from eauthority where userid='{}' and pass='{}'".format(user,password))
            res = cursor.fetchall()
            if res==[]:
                message = Markup("<h3>Failed! Invalid User Id or Password</h3>")
                flash(message)
                return redirect(url_for('loginpage'))
            else:
                return redirect(url_for('addconstituencypage'))
        elif ltype == 'voter':

            cursor.execute("SELECT * FROM voters WHERE voterid=%s AND pass=%s", (user, password))
            res = cursor.fetchone()

            # ❌ Step 1: Validate credentials first
            if not res:
                con.close()
                flash("Invalid voter id or Password")
                return redirect(url_for('loginpage'))

            # ❌ Step 2: Already voted check
            if res[8] == "voted":
                con.close()
                flash("You have already voted")
                return redirect(url_for('loginpage'))

            # ❌ Step 3: Election active check
            cid = res[6]
            cursor.execute("SELECT * FROM constituencies WHERE id=%s", (cid,))
            res2 = cursor.fetchone()

            if not res2 or res2[2] == "Inactive":
                con.close()
                flash("Voting has not started for this constituency")
                return redirect(url_for('loginpage'))

            # ❌ Step 4: Fingerprint validation
            db_fpid = str(res[10])

            if str(fpid) != db_fpid:
                con.close()
                flash("Fingerprint mismatch")
                return redirect(url_for('loginpage'))

            # ❌ Step 5: Face recognition (LAST STEP)
            voterid_detected = recognition.detectPerson()

            if voterid_detected != res[5]:
                con.close()
                flash("Face and Voter ID did not match")
                return redirect(url_for('loginpage'))

            # ✅ SUCCESS
            session['vid'] = res[0]
            session['cid'] = res[6]
            session['voter_email'] = res[9]

            con.close()

            return redirect(url_for('verify_voter'))
        elif ltype=='candidate':
            cursor.execute("select * from nomination where email='{}' and password='{}'".format(user,password))
            res2 = cursor.fetchall()
            if res2==[]:
                message = Markup("<h3>Failed! Invalid Credentials</h3>")
                flash(message)
                return redirect(url_for('loginpage'))
            else:
                session['cid'] = res2[0][0]
                return redirect(url_for('viewmynominations'))
                



@app.route('/savecandidate', methods=['GET', 'POST'])
def savecandidate():
    if request.method == 'POST':
        name = request.form['name']
        party = request.form['party']
        cid = request.form['cid']
        uploaded_file = request.files['photo']
        if uploaded_file.filename != '':
            # Save the uploaded file to a specific folder
            filename = 'static/uploads/partyimages/' + uploaded_file.filename
            onlyfilename=uploaded_file.filename
            print(filename)
            uploaded_file.save(filename)
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("select * from candidates where cname='{}' and party='{}' and cid='{}'".format(name,party,int(cid)))
        res = cursor.fetchall()
        if res==[]:
            cursor.execute("insert into candidates(cname,party,symbol,cid)values('{}','{}','{}',{})".format(name,party,onlyfilename,cid))
            con.commit()
            con.close()
            message = Markup("<h3>Success! Candidate Added!</h3>")
            flash(message)
            return redirect(url_for('addcandidatepage'))
        else:
            message = Markup("<h3>Failed! Candidate Already Exists!</h3>")
            flash(message)
            return redirect(url_for('addcandidatepage'))
        
@app.route('/candnomination', methods=['GET', 'POST'])
def candnomination():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from constituencies")
    res = cursor.fetchall()
    if request.method == 'POST':
        fullname = request.form['fullname']
        age = request.form['age']
        address = request.form['address']
        qualification = request.form['qualification']
        annualincome = request.form['annualincome']
        partyname = request.form['partyname']
        phone = request.form['phone']
        email = request.form['email']
        gender = request.form['gender']
        password = request.form['password']
        cid = request.form['cid']
        uploaded_file = request.files['photo']
        if uploaded_file.filename != '':
            # Save the uploaded file to a specific folder
            filename = 'static/nomination/' + uploaded_file.filename
            onlyfilename=uploaded_file.filename
            print(filename)
            uploaded_file.save(filename)
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("select * from nomination where fullname='{}' and partyname='{}' and cid='{}'".format(fullname,partyname,int(cid)))
        res = cursor.fetchall()
        if res==[]:
            status = "Pending"
            cursor.execute("insert into nomination(fullname,age,address,qualification,annualincome,partyname,candidateimage,phone,email,gender,password,cid,status)values('{}','{}','{}','{}','{}','{}','{}','{}','{}','{}','{}',{},'{}')".format(
                fullname,age,address,qualification,annualincome,partyname,onlyfilename,phone,email,gender,password,cid,status))
            con.commit()
            con.close()
            message = Markup("<h3>Success! Nomination Submited!</h3>")
            flash(message)
            return redirect(url_for('candnomination'))
        else:
            message = Markup("<h3>Failed! Candidate Already Exists!</h3>")
            flash(message)
            return redirect(url_for('candnomination'))
    return render_template('candnomination.html',res=res)

@app.route('/viewnominations')
def view_nominations():
    # Fetch all nominations
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * FROM nomination")
    res = cursor.fetchall()
    return render_template("viewnominations.html", res=res)

@app.route('/update_status', methods=['POST'])
def update_status():
    nid = request.form['id']
    new_status = request.form['status']
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("UPDATE nomination SET status=%s WHERE id=%s", (new_status, nid))
    con.commit()
    #flash(f"Candidate status updated to {new_status}")
    return redirect('/viewnominations')  # replace with your page

@app.route('/addupcomingelecpage', methods=['GET', 'POST'])
def addupcomingelecpage():
    if request.method == 'POST':
        consname = request.form['consname']
        election_date = request.form['election_date']
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("insert into upcomingelections(name,date)values('{}','{}')".format(
            consname,election_date))
        con.commit()
        con.close()
        message = Markup("<h3>Success! Details Added!</h3>")
        flash(message)
        return redirect(url_for('addupcomingelecpage'))
    return render_template('addupcomingelecpage.html')


@app.route('/viewcandidatespage')
def viewcandidatespage():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from candidates inner join constituencies on candidates.cid=constituencies.id")
    res = cursor.fetchall()
    if res==[]:
        message = Markup("<h3>Failed! Details not found</h3>")
        flash(message)
        return render_template('viewcandidates.html', title='candidates')
    else:
        return render_template('viewcandidates.html', title='candidates',res=res)
    
@app.route('/deletec/<int:id>')
def deletec(id):
    id = request.args.get('id', type=int)
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("DELETE FROM votes WHERE cid=%s", (id,))
    con.commit()
    cursor.execute("DELETE FROM candidates WHERE id=%s", (id,))
    con.commit()
    con.close()
    
    blocks = myblockchain.get_blocks()
    new_blocks = [block for block in blocks if block['candidate_id'] != id]
    myblockchain.chain = new_blocks

    flash(Markup("<h3>Success! Candidate deleted</h3>"))
    return redirect(url_for('viewcandidatespage'))


@app.route('/saveconstituency', methods=['GET', 'POST'])
def saveconstituency():
    if request.method == 'POST':
        consname = request.form['consname']
        status = 'Inactive'
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("select * from constituencies where consname='{}'".format(consname))
        res = cursor.fetchall()
        if res==[]:
                cursor.execute("insert into constituencies(consname,status)values('{}','{}')".format(consname,status))
                con.commit()
                con.close()
                message = Markup("<h3>Success! Details Added!</h3>")
                flash(message)
                return redirect(url_for('addconstituencypage'))
        else:
            message = Markup("<h3>Failed! Constitution already exists!</h3>")
            flash(message)
            return redirect(url_for('addconstituencypage'))


@app.route('/viewconstituenciespage')
def viewconstituenciespage():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from constituencies")
    res = cursor.fetchall()
    if res==[]:
        message = Markup("<h3>Failed! Details not found</h3>")
        flash(message)
        return render_template('viewcons.html', title='constitutions')
    else:
        return render_template('viewcons.html', title='constitutions',res=res)
    


    
@app.route('/deactivate')
def deactivate():
    id =request.args.get('id')
    status = 'Inactive'
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("update constituencies set status='{}' where id={}".format(status,int(id)))
    con.commit()
    con.close()
    message = Markup("<h3>Success! constituency Deactivated</h3>")
    flash(message)
    return redirect(url_for('viewconstituenciespage'))

@app.route('/activate')
def activate():
    print("active")
    id =request.args.get('id')
    status = 'Active'
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("update constituencies set status='{}' where id={}".format(status,int(id)))
    con.commit()
    con.close()
    message = Markup("<h3>Success! constituency Activated</h3>")
    flash(message)
    return redirect(url_for('viewconstituenciespage'))




fingerprint_status = {"msg": "Idle", "status": "idle"}
stop_flag = False
fingerprint_sensor = None

def enroll_fingerprint():
    global fingerprint_status, stop_flag, fingerprint_sensor

    try:
        f = PyFingerprint(COM, 57600, 0xFFFFFFFF, 0x00000000)
        fingerprint_sensor = f

        if not f.verifyPassword():
            fingerprint_status = {"status": "error", "msg": "Sensor error"}
            return

        # STEP 1
        fingerprint_status = {"status": "process", "msg": "Place your finger..."}

        while True:
            if stop_flag:
                fingerprint_status = {"status": "stopped", "msg": "Stopped by user"}
                return

            if f.readImage():
                break

        f.convertImage(0x01)

        result = f.searchTemplate()
        if result[0] >= 0:
            fingerprint_status = {"status": "exists", "id": result[0], "msg": "Already exists"}
            return

        # STEP 2
        fingerprint_status = {"status": "process", "msg": "Remove finger..."}
        time.sleep(2)

        while True:
            if stop_flag:
                fingerprint_status = {"status": "stopped", "msg": "Stopped by user"}
                return

            if not f.readImage():
                break

        # STEP 3
        fingerprint_status = {"status": "process", "msg": "Place same finger again..."}

        while True:
            if stop_flag:
                fingerprint_status = {"status": "stopped", "msg": "Stopped by user"}
                return

            if f.readImage():
                break

        f.convertImage(0x02)

        if f.compareCharacteristics() == 0:
            fingerprint_status = {"status": "error", "msg": "Finger mismatch. Try again"}
            return

        f.createTemplate()
        positionNumber = f.storeTemplate()

        fingerprint_status = {"status": "success", "id": positionNumber, "msg": "Fingerprint saved"}
        return

    except Exception as e:
        fingerprint_status = {"status": "error", "msg": str(e)}

    finally:
        # 🔥 VERY IMPORTANT CLEANUP
        try:
            if fingerprint_sensor:
                fingerprint_sensor.close()
        except:
            pass

        fingerprint_sensor = None   # 🔥 RELEASE PORT
        stop_flag = False           # 🔥 RESET FLAG


fingerprint_running = False
@app.route('/start_fingerprint', methods=['POST'])
def start_fingerprint():
    global stop_flag, fingerprint_running

    if fingerprint_running:
        return jsonify({"status": "already_running"})

    stop_flag = False
    fingerprint_running = True

    def run():
        global fingerprint_running
        enroll_fingerprint()
        fingerprint_running = False

    thread = threading.Thread(target=run, daemon=True)
    thread.start()

    return jsonify({"status": "started"})

@app.route('/fingerprint_status')
def fingerprint_status_route():
    return jsonify(fingerprint_status)

@app.route('/stop_fingerprint', methods=['POST'])
def stop_fingerprint():
    global stop_flag, fingerprint_sensor

    stop_flag = True

    try:
        if fingerprint_sensor:
            try:
                fingerprint_sensor.close()
            except:
                pass
            fingerprint_sensor = None

        # 🔥 FORCE RESET ALWAYS
        time.sleep(0.3)
        try:
            temp = PyFingerprint(COM, 57600, 0xFFFFFFFF, 0x00000000)
            temp.close()
        except:
            pass

    except Exception as e:
        print("Stop error:", e)

    fingerprint_status.update({"status": "stopped", "msg": "Stopped by user"})

    return jsonify({"status": "stopped"})

'''@app.route('/register_fingerprint', methods=['POST'])
def register_fingerprint():
    result = enroll_fingerprint()
    return jsonify(result)'''

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        aadharid = request.form['aadharid']
        voterid = request.form['voterid']
        gender = request.form['gender']
        cid = request.form['cid']
        password = request.form['password']
        email = request.form['email']
        fpid = request.form["fingerprint_id"]
        status="notvoted"
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("select * from voters where aadharid='{}' or voterid='{}' or fpid='{}'".format(aadharid,voterid,fpid))
        res = cursor.fetchall()
        if res==[]:
            try:
                embeddings.trainPerson(voterid,aadharid)
                cursor.execute("insert into voters(name,phone,gender,aadharid,voterid,cid,pass,status,email,fpid)values('{}','{}','{}','{}','{}',{},'{}','{}','{}','{}')".format(
                    name,phone,gender,aadharid,voterid,int(cid),password,status,email,fpid))
                con.commit()
                con.close()
                message = Markup("<h3>Registration Success</h3>")
                flash(message)
                return redirect(url_for('registerpage'))
            except Exception as e:
                print("An error occurred:", e)
                message = Markup("<h3Could not complete registration</h3>")
                flash(message)
                return redirect(url_for('registerpage'))
        else:
            message = Markup("<h3>Failed! aadharid or voterid or fingerpirnt id already exists</h3>")
            flash(message)
            return redirect(url_for('registerpage'))
    
@app.route('/vviewcandidates/<int:cid>')
def vviewcandidates(cid):
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from candidates inner join constituencies on candidates.cid=constituencies.id where candidates.cid={}".format(int(cid)))
    res = cursor.fetchall()
    if res==[]:
        message = Markup("<h3>Failed! Details not found</h3>")
        flash(message)
        return render_template('vviewcandidates.html', title='candidates')
    else:
        return render_template('vviewcandidates.html', title='candidates',res=res)

@app.route('/savemyvote')
def savemyvote():
    #print("hello")
    cid =request.args.get('id')
    status = "voted"
    vid = session['vid']
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("update voters set status='{}' where id={}".format(status,int(vid)))
    con.commit()
    myblockchain.add_block(cid, "yes", vid)
    blocks = myblockchain.get_blocks()
    for block in blocks:
        print(block)
    message = Markup("<h3>Sucess! Thank you for voting your vote is safe in blockchain</h3>")
    flash(message)
    return redirect(url_for('loginpage'))

@app.route('/viewvotecountspage')
def viewvotecountspage():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from candidates")
    res = cursor.fetchall()

    votes = []
    blocks = myblockchain.get_blocks()

    # Collect votes from blocks
    for block in blocks:
        if block[2] is not None:  # Ensure block[2] is not None
            votes.append(block[2])

    counter = Counter(votes)
    unique_ids = list(counter.keys())
    frequencies = list(counter.values())
    finalresult = []

    for number, frequency in zip(unique_ids, frequencies):
        if number is not None:  # Ensure number is not None before processing
            cursor.execute("select * from candidates inner join constituencies on candidates.cid=constituencies.id where candidates.id={}".format(int(number)))
            res1 = cursor.fetchall()
            for sublist in res1:
                modified_sublist = list(sublist)
                modified_sublist.append(str(frequency))
                finalresult.append(modified_sublist)

    print(finalresult)
    return render_template('viewvotecount.html', title='votes', res=finalresult)


@app.route('/search_cons', methods=['POST'])
def search_cons():
    data = request.get_json()
    search_term = data['searchTerm'].lower()  # Get the search term from the request
    con = dbconnection()
    cursor = con.cursor()
    
    # Query to filter candidates based on constituency name
    cursor.execute("""
        SELECT candidates.id AS cid, candidates.cname AS candidate_name, candidates.party AS party, 
               constituencies.consname AS constituency_name 
        FROM candidates 
        INNER JOIN constituencies ON candidates.cid = constituencies.id 
        WHERE LOWER(constituencies.consname) LIKE %s
    """, ('%' + search_term + '%',))
    
    results = cursor.fetchall()
    final_result = []
    
    # Process results to include vote counts
    votes = [block[2] for block in myblockchain.get_blocks()]  # Extract candidate IDs from blockchain votes
    counter = Counter(votes)
    
    for candidate in results:
        cid = candidate[0]
        candidate_name = candidate[1]  # Adjust based on the selected fields
        party = candidate[2]
        constituency_name = candidate[3]
        
        # Get vote count from the counter
        vote_count = counter.get(str(candidate[0]), 0)  # Make sure you pass the correct ID for counting
        
        # Add the required data to the final result
        final_result.append([candidate_name, party, constituency_name, str(vote_count)])

    return jsonify(final_result)  # Return results as JSON


@app.teardown_appcontext
def shutdown_session(exception=None):
    myblockchain.save_chain()  # Save the blockchain data when the app context is torn down


                



if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0',port=5000)
