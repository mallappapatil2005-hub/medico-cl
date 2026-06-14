from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from patient import views

urlpatterns = [
    path('admin/', admin.site.urls),
path('', views.showindex, name='showindex'),
    path('logcheck', views.logcheck, name='logcheck'),
    path('logout', views.logout, name='logout'),
    path('changepassword', views.changepassword, name='changepassword'),
    path('forgotpassword', views.forgotpassword, name='forgotpassword'),

    # Registration / User Login CRUD
    path('insertregistration', views.insertregistration, name='insertregistration'),
    path('insertuserlogin', views.insertuserlogin, name='insertuserlogin'),
    path('showuserlogin', views.showuserlogin, name='showuserlogin'),
    path('deluserlogin/<int:pk>', views.deluserlogin, name='deluserlogin'),

    # Doctor
    path('insertdoctor', views.insertdoctor, name='insertdoctor'),
    path('viewdoctor', views.viewdoctor, name='viewdoctor'),
    path('deldoctor/<int:pk>', views.deldoctor, name='deldoctor'),
    path('acceptdoctor/<int:pk>', views.acceptdoctor, name='acceptdoctor'),
    path('rejectdoctor/<int:pk>', views.rejectdoctor, name='rejectdoctor'),

    # Patient
    path('insertpatient', views.insertpatient, name='insertpatient'),
    path('viewpatient', views.viewpatient, name='viewpatient'),
    path('delpatient/<int:pk>', views.delpatient, name='delpatient'),

    # Appointment
    path('insertappointment', views.insertappointment, name='insertappointment'),
    path('viewappointment', views.viewappointment, name='viewappointment'),
    path('delappointment/<int:pk>', views.delappointment, name='delappointment'),
    path('acceptappointment/<int:pk>', views.acceptappointment, name='acceptappointment'),
    path('rejectappointment/<int:pk>', views.rejectappointment, name='rejectappointment'),

    # Lab Test
    path('insertlabtest', views.insertlabtest, name='insertlabtest'),
    path('viewlabtest', views.viewlabtest, name='viewlabtest'),
    path('dellabtest/<int:pk>', views.dellabtest, name='dellabtest'),

    # Billing
    path('insertbilling', views.insertbilling, name='insertbilling'),
    path('viewbilling', views.viewbilling, name='viewbilling'),
    path('delbilling/<int:pk>', views.delbilling, name='delbilling'),

    # Medical Record
    path('insertmedicalrecord', views.insertmedicalrecord, name='insertmedicalrecord'),
    path('viewmedicalrecord', views.viewmedicalrecord, name='viewmedicalrecord'),
    path('delmedicalrec/<int:pk>', views.delmedicalrec, name='delmedicalrec'),

    # Document
    path('insertdocument', views.insertdocument, name='insertdocument'),
    path('viewdocument', views.viewdocument, name='viewdocument'),
    path('deldocument/<int:pk>', views.deldocument, name='deldocument'),

    # Feedback
    path('insertfeedback', views.insertfeedback, name='insertfeedback'),
    path('viewfeedback', views.viewfeedback, name='viewfeedback'),
    path('delfeedback/<int:pk>', views.delfeedback, name='delfeedback'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
