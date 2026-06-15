from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('signin/', views.signin, name='signin'),
    path('signout/', views.signout, name='signout'),
    path('send-code/', views.send_verification_code, name='send_verification_code'),
    path('verify/', views.verify_code, name='verify_code'),
]