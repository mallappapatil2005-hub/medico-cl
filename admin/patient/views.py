from django.shortcuts import render, redirect
import smtplib
from patient.models import (patient, doctor, medicalrecord,
                            labtest, billing, document,
                            feedback, userlogin, appointment,
                            userregistration, securityquestion)


# ─── INDEX / AUTH ────────────────────────────────────────────────────────────

def showindex(request):
    return render(request, "index.html")


def logcheck(request):
    if request.method == "POST":
        username = request.POST.get('t1')
        password = request.POST.get('t2')
        role_type = request.POST.get('type')

        count = userlogin.objects.filter(username=username).count()
        if count >= 1:
            udata = userlogin.objects.filter(username=username).first()
            upass = udata.password
            utype = udata.type

            if role_type and utype.lower() != role_type.lower():
                return render(request, 'login.html', {'msg': f'Invalid role selected. User is a {utype.capitalize()}'})

            if upass == password:
                request.session['username'] = username
                request.session['usertype'] = utype.lower()
                if utype.lower() == 'admin':
                    return render(request, 'admin_home.html', {'usertype': utype.lower(), 'username': username})
                elif utype.lower() == 'doctor':
                    doc_profile = doctor.objects.filter(user=username).first()
                    if not doc_profile:
                        # Doctor has no profile yet — send them to fill in details
                        request.session['temp_username'] = username
                        request.session.pop('username', None)  # Clear main session so insertdoctor treats this as a fresh registration
                        return redirect('insertdoctor')
                    elif doc_profile.status == 'Pending':
                        return render(request, 'login.html', {'msg': 'Your registration request is pending admin approval. Please wait.'})
                    elif doc_profile.status == 'Rejected':
                        return render(request, 'login.html', {'msg': 'Your registration has been rejected by admin. Please contact support.'})
                    return render(request, 'doctor_home.html', {'usertype': utype.lower(), 'username': username})
                elif utype.lower() == 'patient':
                    return render(request, 'patient_home.html', {'usertype': utype.lower(), 'username': username})
                else:
                    return render(request, 'index.html', {'usertype': utype.lower(), 'username': username})
            else:
                return render(request, 'login.html', {'msg': 'Invalid password'})
        else:
            return render(request, 'login.html', {'msg': 'Invalid username'})
    return render(request, 'login.html')


def logout(request):
    request.session.flush()
    return redirect('logcheck')


def changepassword(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if request.method == 'POST':
        old = request.POST.get('t1', '')
        new = request.POST.get('t2', '')
        confirm = request.POST.get('t3', '')
        try:
            u = userlogin.objects.get(username=username)
            if u.password != old:
                return render(request, 'changepassword.html',
                              {'msg': 'Old password is incorrect', 'usertype': usertype})
            if new != confirm:
                return render(request, 'changepassword.html',
                              {'msg': 'New passwords do not match', 'usertype': usertype})
            u.password = new
            u.save()
            return render(request, 'changepassword.html',
                          {'msg': 'Password changed successfully', 'usertype': usertype})
        except Exception:
            return render(request, 'changepassword.html',
                          {'msg': 'User not found', 'usertype': usertype})
    return render(request, 'changepassword.html', {'usertype': usertype})


def forgotpassword(request):
    from email.mime.text import MIMEText

    if request.method == "POST":
        step = request.POST.get('step', '1')

        # ── STEP 1: Verify email, show security questions ────────────────
        if step == '1':
            email_input = request.POST.get('t1', '').strip()
            reg = userregistration.objects.filter(email=email_input).first()
            if not reg:
                return render(request, 'forgotpassword.html',
                              {'msg': 'Email not found. Please check your email address.', 'step': 1})

            sq = securityquestion.objects.filter(username=reg.name).first()
            if not sq:
                return render(request, 'forgotpassword.html',
                              {'msg': 'No security questions found for this account.', 'step': 1})

            # Show step 2 — the user's 2 security questions
            return render(request, 'forgotpassword.html', {
                'step': 2,
                'email': email_input,
                'q1': sq.question1,
                'q2': sq.question2,
            })

        # ── STEP 2: Verify answers, send password by email ───────────────
        elif step == '2':
            email_input = request.POST.get('email', '').strip()
            a1_input    = request.POST.get('a1', '').strip().lower()
            a2_input    = request.POST.get('a2', '').strip().lower()

            reg = userregistration.objects.filter(email=email_input).first()
            if not reg:
                return render(request, 'forgotpassword.html',
                              {'msg': 'Session expired. Please try again.', 'step': 1})

            sq = securityquestion.objects.filter(username=reg.name).first()
            if not sq:
                return render(request, 'forgotpassword.html',
                              {'msg': 'Security questions not found.', 'step': 1})

            # Validate both answers (case-insensitive)
            wrong = []
            if a1_input != sq.answer1.lower():
                wrong.append(sq.question1)
            if a2_input != sq.answer2.lower():
                wrong.append(sq.question2)

            if wrong:
                return render(request, 'forgotpassword.html', {
                    'step': 2,
                    'email': email_input,
                    'q1': sq.question1,
                    'q2': sq.question2,
                    'msg': 'One or more answers are incorrect. Please try again.',
                    'msg_color': 'red',
                })

            # Both correct — send password via email
            login_record = userlogin.objects.filter(username=reg.name).first()
            password = login_record.password if login_record else reg.password

            mail_msg = MIMEText(
                f"Hello {reg.name},\n\n"
                f"Your security questions were verified successfully.\n\n"
                f"Your LifeLine Record login details:\n"
                f"  Username : {reg.name}\n"
                f"  Password : {password}\n\n"
                f"- LifeLine Record Team"
            )
            mail_msg['Subject'] = 'LifeLine Record - Your Password'
            mail_msg['From']    = 'mallubpatil21@gmail.com'
            mail_msg['To']      = email_input

            try:
                mail = smtplib.SMTP('smtp.gmail.com', 587)
                mail.ehlo()
                mail.starttls()
                mail.login('mallubpatil21@gmail.com', 'iyzbixtamevvepta')
                mail.sendmail('mallubpatil21@gmail.com', email_input, mail_msg.as_string())
                mail.close()
                return render(request, 'login.html',
                              {'msg': 'Password sent to your email successfully!'})
            except Exception as e:
                return render(request, 'forgotpassword.html',
                              {'msg': f'Error sending email: {str(e)}', 'step': 1})

    return render(request, 'forgotpassword.html', {'step': 1})
# ─── USER REGISTRATION / LOGIN CRUD ─────────────────────────────────────────

# Pool of all possible security questions
SECURITY_QUESTIONS = [
    "What is your date of birth?",
    "What is your favorite animal?",
    "What is your school name?",
    "What is your mother's maiden name?",
    "What is your favorite color?",
    "What city were you born in?",
    "What is your pet's name?",
    "What is your favorite sport?",
]

def insertregistration(request):
    import random
    usertype = request.session.get('usertype', '')

    if request.method == "POST":
        s1 = request.POST.get('t1')   # name/username
        s2 = request.POST.get('t2')   # email
        s3 = request.POST.get('t3')   # password
        s4 = request.POST.get('t4')   # contact
        s5 = request.POST.get('t5')   # city
        s6 = request.POST.get('t6')   # address
        s7 = request.POST.get('t7')   # role
        q1 = request.POST.get('q1')   # security question 1
        a1 = request.POST.get('a1', '').strip().lower()   # answer 1
        q2 = request.POST.get('q2')   # security question 2
        a2 = request.POST.get('a2', '').strip().lower()   # answer 2

        if userlogin.objects.filter(username=s1).exists():
            questions = random.sample(SECURITY_QUESTIONS, 2)
            return render(request, 'registration.html', {
                'msg': 'Username already exists', 'usertype': usertype,
                'q1': questions[0], 'q2': questions[1]
            })

        if s7.lower() == 'admin':
            if userlogin.objects.filter(type__icontains='admin').exists():
                questions = random.sample(SECURITY_QUESTIONS, 2)
                return render(request, 'registration.html', {
                    'msg': 'An admin is already registered. Only one admin is allowed.',
                    'usertype': usertype, 'q1': questions[0], 'q2': questions[1]
                })

        if not a1 or not a2:
            questions = [q1 or SECURITY_QUESTIONS[0], q2 or SECURITY_QUESTIONS[1]]
            return render(request, 'registration.html', {
                'msg': 'Please answer both security questions.',
                'usertype': usertype, 'q1': questions[0], 'q2': questions[1]
            })

        userregistration.objects.create(name=s1, email=s2, password=s3, contact=s4,
                                        city=s5, address=s6, role=s7)
        userlogin.objects.create(username=s1, password=s3, type=s7)

        # Save security questions (answers stored lowercase for case-insensitive comparison)
        securityquestion.objects.create(
            username=s1, question1=q1, answer1=a1, question2=q2, answer2=a2
        )

        if s7.lower() == 'doctor':
            request.session['temp_username'] = s1
            return redirect('insertdoctor')

        return render(request, 'registration.html', {'msg': 'Registered successfully', 'usertype': usertype})

    # GET — pick 2 random questions to show
    questions = random.sample(SECURITY_QUESTIONS, 2)
    return render(request, 'registration.html', {
        'usertype': usertype, 'q1': questions[0], 'q2': questions[1]
    })


def insertuserlogin(request):
    usertype = request.session.get('usertype', '')
    if request.method == "POST":
        s1 = request.POST.get('t1')
        s2 = request.POST.get('t2')
        s3 = request.POST.get('t3')
        userlogin.objects.create(username=s1, password=s2, type=s3)
        return render(request, 'userlogin.html', {'msg': 'Login credentials saved', 'usertype': usertype})
    return render(request, 'userlogin.html', {'usertype': usertype})


def showuserlogin(request):
    usertype = request.session.get('usertype', '')
    userdict = userlogin.objects.all()
    return render(request, 'viewuserlogin.html', {'userdict': userdict, 'usertype': usertype})


def deluserlogin(request, pk):
    userlogin.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = userlogin.objects.all()
    return render(request, 'viewuserlogin.html', {'userdict': userdict, 'usertype': usertype})


# ─── DOCTOR ──────────────────────────────────────────────────────────────────

def insertdoctor(request):
    usertype = request.session.get('usertype', '')
    temp_user = request.session.get('temp_username', '')

    if temp_user:
        username = temp_user
        usertype = ''  # Hide navigation menus during registration flow
    else:
        username = request.session.get('username', '')

    # Guard: if the doctor already has a profile, block re-submission
    if username:
        existing_profile = doctor.objects.filter(user=username).first()
        if existing_profile:
            if existing_profile.status == 'Pending':
                return render(request, 'login.html', {
                    'msg': 'Your registration request is already submitted and pending admin approval. Please wait.'
                })
            elif existing_profile.status == 'Rejected':
                return render(request, 'login.html', {
                    'msg': 'Your registration has been rejected by admin. Please contact support.'
                })
            # Accepted — they should not be here, redirect to login
            return redirect('logcheck')

    if request.method == "POST":
        s1 = request.POST.get('t1', '')
        s2 = request.POST.get('t2', '')
        s3 = request.POST.get('t3', '')
        s4 = request.POST.get('t4', '')
        s5 = request.POST.get('t5', '')
        s6 = request.POST.get('t6', '')
        s7 = request.POST.get('t7', '')
        s8 = request.POST.get('t8', '')
        s9 = 'Pending'
        doctor.objects.create(user=s1, specialization=s2, qualification=s3,
                              license_number=s4, experience_years=s5, hospital=s6,
                              consultation_fee=s7, available_days=s8, status=s9)

        if temp_user:
            del request.session['temp_username']
            return render(request, 'login.html', {'msg': 'Profile submitted successfully. Waiting for admin approval.'})
        else:
            return render(request, 'doctor.html', {'msg': 'Doctor profile saved.', 'usertype': usertype, 'username': username})

    return render(request, 'doctor.html', {'usertype': usertype, 'username': username})


def viewdoctor(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        # Doctor sees only their own profile
        userdict = doctor.objects.filter(user=username)
    else:
        # Admin and patients can see all approved doctors
        userdict = doctor.objects.all()
    return render(request, 'viewdoctor.html', {'userdict': userdict, 'usertype': usertype})


def deldoctor(request, pk):
    doctor.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = doctor.objects.all()
    return render(request, 'viewdoctor.html', {'userdict': userdict, 'usertype': usertype})


def acceptdoctor(request, pk):
    doc = doctor.objects.get(id=pk)
    doc.status = 'Accepted'
    doc.save()
    usertype = request.session.get('usertype', '')
    userdict = doctor.objects.all()
    return render(request, 'viewdoctor.html', {'userdict': userdict, 'usertype': usertype, 'msg': 'Doctor Appointed'})


def rejectdoctor(request, pk):
    doc = doctor.objects.get(id=pk)
    doc.status = 'Rejected'
    doc.save()
    usertype = request.session.get('usertype', '')
    userdict = doctor.objects.all()
    return render(request, 'viewdoctor.html', {'userdict': userdict, 'usertype': usertype, 'msg': 'Doctor Rejected'})


# ─── PATIENT ─────────────────────────────────────────────────────────────────

def insertpatient(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')

    # Load existing profile if it exists
    existing = patient.objects.filter(user=username).first()

    # Generate a new Patient ID only if no profile exists yet
    if existing:
        pid = existing.patient_id
    else:
        count = patient.objects.count()
        pid = f"PID{1001 + count}"

    if request.method == "POST":
        s1 = request.POST.get('t1')
        s2 = request.POST.get('t2')  # patient_id (read-only, kept as-is)
        s3 = request.POST.get('t3')
        s4 = request.POST.get('t4')
        s5 = request.POST.get('t5')
        s6 = request.POST.get('t6')
        s7 = request.POST.get('t7')
        s8 = request.POST.get('t8')
        s9 = request.POST.get('t9')

        if existing:
            # UPDATE existing profile — keep the same patient_id
            existing.date_of_birth = s3
            existing.gender = s4
            existing.blood_group = s5
            existing.height = s6
            existing.weight = s7
            existing.allergies = s8
            existing.emergency_contact = s9
            existing.save()
            msg = 'Patient profile updated successfully'
        else:
            # CREATE new profile for first-time submission
            patient.objects.create(user=s1, patient_id=s2, date_of_birth=s3, gender=s4,
                                   blood_group=s5, height=s6, weight=s7, allergies=s8,
                                   emergency_contact=s9)
            msg = 'Patient profile saved successfully'

        # Reload after save so form reflects latest data
        existing = patient.objects.filter(user=username).first()
        return render(request, 'patient.html', {
            'msg': msg, 'usertype': usertype, 'username': username,
            'pid': existing.patient_id if existing else pid,
            'profile': existing
        })

    return render(request, 'patient.html', {
        'usertype': usertype, 'username': username,
        'pid': pid, 'profile': existing
    })


def viewpatient(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'patient':
        # Patient sees only their own profile
        userdict = patient.objects.filter(user=username)
    elif usertype == 'doctor':
        # Doctor sees only patients who have an accepted appointment with them
        my_patients = appointment.objects.filter(doctor=username, status='Accepted') \
                                         .values_list('patient', flat=True).distinct()
        userdict = patient.objects.filter(user__in=my_patients)
    else:
        # Admin sees all patients
        userdict = patient.objects.all()
    return render(request, 'viewpatient.html', {'userdict': userdict, 'usertype': usertype})


def delpatient(request, pk):
    patient.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = patient.objects.all()
    return render(request, 'viewpatient.html', {'userdict': userdict, 'usertype': usertype})


# ─── APPOINTMENT ─────────────────────────────────────────────────────────────

def insertappointment(request):
    import json
    from django.db.models import Count

    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')

    # Only show Accepted doctors in the dropdown
    doctors = doctor.objects.filter(status='Accepted')

    # Build slot_data: { doctor_user: { days, specialization, date_map: {date: accepted_count} } }
    slot_data = {}
    for d in doctors:
        accepted_counts = (
            appointment.objects
            .filter(doctor=d.user, status='Accepted')
            .values('appointment_date')
            .annotate(cnt=Count('id'))
        )
        date_map = {row['appointment_date']: row['cnt'] for row in accepted_counts}
        slot_data[d.user] = {
            'days': d.available_days,
            'specialization': d.specialization,
            'date_map': date_map,
        }
    slot_data_json = json.dumps(slot_data)

    if request.method == "POST":
        s1 = request.POST.get('t1')
        s2 = request.POST.get('t2')
        s3 = request.POST.get('t3')
        s4 = request.POST.get('t4')
        s5 = request.POST.get('t5')
        s6 = 'Pending'
        appointment.objects.create(patient=s1, doctor=s2, appointment_date=s3,
                                   appointment_time=s4, reason=s5, status=s6)
        return render(request, 'appointment.html',
                      {'msg': 'Appointment booked successfully', 'usertype': usertype,
                       'doctors': doctors, 'username': username,
                       'slot_data_json': slot_data_json})
    return render(request, 'appointment.html',
                  {'usertype': usertype, 'doctors': doctors, 'username': username,
                   'slot_data_json': slot_data_json})


def viewappointment(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    
    if usertype == 'doctor':
        userdict = appointment.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = appointment.objects.filter(patient=username)
    else:
        userdict = appointment.objects.all()
        
    return render(request, 'viewappointment.html', {'userdict': userdict, 'usertype': usertype})


def delappointment(request, pk):
    appointment.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = appointment.objects.all()
    return render(request, 'viewappointment.html', {'userdict': userdict, 'usertype': usertype})


def acceptappointment(request, pk):
    """Accept an appointment — sets status to Accepted."""
    apt = appointment.objects.get(id=pk)
    apt.status = 'Accepted'
    apt.save()
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        userdict = appointment.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = appointment.objects.filter(patient=username)
    else:
        userdict = appointment.objects.all()
    return render(request, 'viewappointment.html',
                  {'userdict': userdict, 'usertype': usertype, 'msg': 'Appointment Accepted'})


def rejectappointment(request, pk):
    """Reject an appointment — sets status to Rejected."""
    apt = appointment.objects.get(id=pk)
    apt.status = 'Rejected'
    apt.save()
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        userdict = appointment.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = appointment.objects.filter(patient=username)
    else:
        userdict = appointment.objects.all()
    return render(request, 'viewappointment.html',
                  {'userdict': userdict, 'usertype': usertype, 'msg': 'Appointment Rejected'})


# ─── LAB TEST ────────────────────────────────────────────────────────────────

def insertlabtest(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')

    # Patients who have an ACCEPTED appointment with this doctor
    my_patients = list(
        appointment.objects.filter(doctor=username, status='Accepted')
        .values_list('patient', flat=True)
        .distinct()
    )

    if request.method == "POST":
        s1 = request.POST.get('t1')   # patient (from dropdown)
        s2 = request.POST.get('t2')   # doctor  (hidden, login name)
        s3 = request.POST.get('t3')   # test_name
        s4 = request.POST.get('t4')   # test_date
        s5 = request.POST.get('t5')   # result
        s6 = request.FILES.get('t6')  # report_file
        s7 = request.POST.get('t7')   # status
        labtest.objects.create(patient=s1, doctor=s2, test_name=s3,
                               test_date=s4, result=s5, report_file=s6, status=s7)
        return render(request, 'labtest.html', {
            'msg': 'Lab test saved successfully',
            'usertype': usertype, 'username': username,
            'my_patients': my_patients
        })
    return render(request, 'labtest.html', {
        'usertype': usertype, 'username': username,
        'my_patients': my_patients
    })


def viewlabtest(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        userdict = labtest.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = labtest.objects.filter(patient=username)
    else:
        userdict = labtest.objects.all()
    return render(request, 'viewlabtest.html', {'userdict': userdict, 'usertype': usertype})


def dellabtest(request, pk):
    labtest.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = labtest.objects.all()
    return render(request, 'viewlabtest.html', {'userdict': userdict, 'usertype': usertype})


# ─── BILLING ─────────────────────────────────────────────────────────────────

def insertbilling(request):
    import json
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')

    # Patients who have an ACCEPTED appointment with this doctor
    my_patients = list(
        appointment.objects.filter(doctor=username, status='Accepted')
        .values_list('patient', flat=True)
        .distinct()
    )

    # Build patient → patient_id map for auto-fill in billing form
    record_map = {}
    for pat in my_patients:
        pat_profile = patient.objects.filter(user=pat).first()
        record_map[pat] = pat_profile.patient_id if pat_profile else ''
    record_map_json = json.dumps(record_map)

    if request.method == "POST":
        s1 = request.POST.get('t1')   # patient (from dropdown)
        s2 = request.POST.get('t2')   # doctor  (hidden, login name)
        s3 = request.POST.get('t3')   # medical_record
        s4 = request.POST.get('t4')   # total_amount
        s5 = request.POST.get('t5')   # payment_method
        s6 = request.POST.get('t6')   # billing_date
        s7 = request.POST.get('t7')   # status
        billing.objects.create(patient=s1, doctor=s2, medical_record=s3,
                               total_amount=s4, payment_method=s5,
                               billing_date=s6, status=s7)
        return render(request, 'billing.html', {
            'msg': 'Bill generated successfully',
            'usertype': usertype, 'username': username,
            'my_patients': my_patients,
            'record_map_json': record_map_json
        })
    return render(request, 'billing.html', {
        'usertype': usertype, 'username': username,
        'my_patients': my_patients,
        'record_map_json': record_map_json
    })


def viewbilling(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        userdict = billing.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = billing.objects.filter(patient=username)
    else:
        userdict = billing.objects.all()
    return render(request, 'viewbilling.html', {'userdict': userdict, 'usertype': usertype})


def delbilling(request, pk):
    billing.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = billing.objects.all()
    return render(request, 'viewbilling.html', {'userdict': userdict, 'usertype': usertype})


# ─── MEDICAL RECORD ──────────────────────────────────────────────────────────

def insertmedicalrecord(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')

    # Patients who have an ACCEPTED appointment with this doctor
    my_patients = list(
        appointment.objects.filter(doctor=username, status='Accepted')
        .values_list('patient', flat=True)
        .distinct()
    )

    if request.method == "POST":
        s1 = request.POST.get('t1')   # patient (from dropdown)
        s2 = request.POST.get('t2')   # doctor  (hidden, login name)
        s3 = request.POST.get('t3')   # visit_date
        s4 = request.POST.get('t4')   # diagnosis
        s5 = request.POST.get('t5')   # symptoms
        s6 = request.POST.get('t6')   # treatment
        s7 = request.FILES.get('t7')  # prescription file
        s8 = request.POST.get('t8')   # notes
        s9 = request.POST.get('t9')   # follow_up_date
        medicalrecord.objects.create(patient=s1, doctor=s2, visit_date=s3, diagnosis=s4,
                                     symptoms=s5, treatment=s6, prescription=s7, notes=s8, follow_up_date=s9)
        return render(request, 'medicalrecord.html', {
            'msg': 'Medical record saved successfully',
            'usertype': usertype, 'username': username,
            'my_patients': my_patients
        })
    return render(request, 'medicalrecord.html', {
        'usertype': usertype, 'username': username,
        'my_patients': my_patients
    })


def viewmedicalrecord(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        userdict = medicalrecord.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = medicalrecord.objects.filter(patient=username)
    else:
        userdict = medicalrecord.objects.all()
    return render(request, 'viewmedicalrecord.html', {'userdict': userdict, 'usertype': usertype})


def delmedicalrec(request, pk):
    medicalrecord.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = medicalrecord.objects.all()
    return render(request, 'viewmedicalrecord.html', {'userdict': userdict, 'usertype': usertype})


# ─── DOCUMENT ────────────────────────────────────────────────────────────────

def insertdocument(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if request.method == "POST":
        s1 = request.POST.get('t1')
        s2 = request.POST.get('t2')
        s3 = request.POST.get('t3')
        s4 = request.FILES.get('t4')  # FileField — fixed from text
        s5 = request.POST.get('t5')
        document.objects.create(patient=s1, document_type=s2, description=s3,
                                document_file=s4, upload_date=s5)
        return render(request, 'document.html',
                      {'msg': 'Document uploaded successfully', 'usertype': usertype})
    return render(request, 'document.html', {'usertype': usertype, 'username': username})


def viewdocument(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'patient':
        userdict = document.objects.filter(patient=username)
    elif usertype == 'doctor':
        # Doctors see documents of their patients (via appointments)
        from patient.models import appointment as Appointment
        my_patients = Appointment.objects.filter(doctor=username, status='Accepted').values_list('patient', flat=True)
        userdict = document.objects.filter(patient__in=my_patients)
    else:
        userdict = document.objects.all()
    return render(request, 'viewdocument.html', {'userdict': userdict, 'usertype': usertype})


def deldocument(request, pk):
    document.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = document.objects.all()
    return render(request, 'viewdocument.html', {'userdict': userdict, 'usertype': usertype})


# ─── FEEDBACK ────────────────────────────────────────────────────────────────

def insertfeedback(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')

    # Only doctors who have an ACCEPTED appointment with this patient
    accepted_doctors = list(
        appointment.objects.filter(patient=username, status='Accepted')
        .values_list('doctor', flat=True)
        .distinct()
    )

    if request.method == "POST":
        s1 = request.POST.get('t1')
        s2 = request.POST.get('t2')
        s3 = request.POST.get('t3')
        s4 = request.POST.get('t4')
        s5 = request.POST.get('t5')

        # Validate rating
        try:
            rating_val = int(s3)
            if not (0 <= rating_val <= 5):
                raise ValueError
        except (ValueError, TypeError):
            return render(request, 'feedback.html', {
                'msg': 'Rating must be a number between 0 and 5.',
                'usertype': usertype, 'username': username,
                'accepted_doctors': accepted_doctors
            })

        feedback.objects.create(patient=s1, doctor=s2, rating=rating_val, comments=s4, feedback_date=s5)
        return render(request, 'feedback.html', {
            'msg': 'Feedback submitted successfully',
            'usertype': usertype, 'username': username,
            'accepted_doctors': accepted_doctors
        })

    return render(request, 'feedback.html', {
        'usertype': usertype, 'username': username,
        'accepted_doctors': accepted_doctors
    })


def viewfeedback(request):
    usertype = request.session.get('usertype', '')
    username = request.session.get('username', '')
    if usertype == 'doctor':
        userdict = feedback.objects.filter(doctor=username)
    elif usertype == 'patient':
        userdict = feedback.objects.filter(patient=username)
    else:
        userdict = feedback.objects.all()
    return render(request, 'viewfeedback.html', {'userdict': userdict, 'usertype': usertype})


def delfeedback(request, pk):
    feedback.objects.get(id=pk).delete()
    usertype = request.session.get('usertype', '')
    userdict = feedback.objects.all()
    return render(request, 'viewfeedback.html', {'userdict': userdict, 'usertype': usertype})
