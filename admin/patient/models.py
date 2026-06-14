from django.db import models

# Create your models here.
# 0. User Registration
class userregistration(models.Model):
    name = models.CharField(max_length=40)
    email = models.CharField(max_length=40)
    password = models.CharField(max_length=40)
    contact = models.CharField(max_length=20)
    city = models.CharField(max_length=30)
    address = models.CharField(max_length=100)
    role = models.CharField(max_length=20)

# 1. User Login
class userlogin(models.Model):
    username = models.CharField(max_length=40)
    password = models.CharField(max_length=20)
    type = models.CharField(max_length=20)

# 2. Patient Table
class patient(models.Model):
    user = models.CharField(max_length=40)
    patient_id = models.CharField(max_length=20)
    date_of_birth = models.CharField(max_length=25)
    gender = models.CharField(max_length=10)
    blood_group = models.CharField(max_length=10)
    height = models.CharField(max_length=10)
    weight = models.CharField(max_length=10)
    allergies = models.CharField(max_length=200)
    emergency_contact = models.CharField(max_length=20)


# 3. Doctor Table
class doctor(models.Model):
    user = models.CharField(max_length=40)
    specialization = models.CharField(max_length=50)
    qualification = models.CharField(max_length=100)
    license_number = models.CharField(max_length=30)
    experience_years = models.CharField(max_length=10)
    hospital = models.CharField(max_length=100)
    consultation_fee = models.CharField(max_length=20)
    available_days = models.CharField(max_length=100)
    status = models.CharField(max_length=20)

# 4. Medical Record Table
class medicalrecord(models.Model):
    patient = models.CharField(max_length=40)
    doctor = models.CharField(max_length=40)
    visit_date = models.CharField(max_length=25)
    diagnosis = models.CharField(max_length=300)
    symptoms = models.CharField(max_length=300)
    treatment = models.CharField(max_length=500)
    prescription = models.FileField(upload_to='documents/', null=True, blank=True)
    notes = models.CharField(max_length=500)
    follow_up_date = models.CharField(max_length=25)

# 6. Lab Test Table
class labtest(models.Model):
    patient = models.CharField(max_length=40)
    doctor = models.CharField(max_length=40)
    test_name = models.CharField(max_length=100)
    test_date = models.CharField(max_length=25)
    result = models.CharField(max_length=300)
    report_file = models.FileField(upload_to='documents/', null=True, blank=True)
    status = models.CharField(max_length=20)

# 7. Billing Table
class billing(models.Model):
    patient = models.CharField(max_length=40)
    doctor = models.CharField(max_length=40)
    medical_record = models.CharField(max_length=40)
    total_amount = models.CharField(max_length=20)
    payment_method = models.CharField(max_length=30)
    billing_date = models.CharField(max_length=25)
    status = models.CharField(max_length=20)


# 9. Document Table
class document(models.Model):
    patient = models.CharField(max_length=40)
    document_type = models.CharField(max_length=50)
    description = models.CharField(max_length=200)
    document_file = models.FileField(upload_to='documents/', null=True, blank=True)
    upload_date = models.CharField(max_length=25)

# 10. Appointment Table
class appointment(models.Model):
    patient = models.CharField(max_length=20)
    doctor = models.CharField(max_length=20)
    appointment_date = models.CharField(max_length=25)
    appointment_time = models.CharField(max_length=20)
    reason = models.CharField(max_length=200)
    status = models.CharField(max_length=20)


# 11. Feedback Table
class feedback(models.Model):
    patient =  models.CharField(max_length=40)
    doctor = models.CharField(max_length=40)
    rating = models.CharField(max_length=10)
    comments = models.CharField(max_length=500)
    feedback_date = models.CharField(max_length=25)

# 12. Security Questions Table (for forgot password verification)
class securityquestion(models.Model):
    username  = models.CharField(max_length=40, unique=True)
    question1 = models.CharField(max_length=200)
    answer1   = models.CharField(max_length=200)
    question2 = models.CharField(max_length=200)
    answer2   = models.CharField(max_length=200)
