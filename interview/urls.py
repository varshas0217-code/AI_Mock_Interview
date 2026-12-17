
from django.urls import path
from . import views
from . import auth_views

urlpatterns = [
    path('', auth_views.welcome, name='welcome'),

    path('login/', auth_views.user_login, name='login'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('register/', views.register, name='register'),

    path(
        'interview-setup/',
        views.interview_setup,
        name='interview_setup'
    ),

    path(
        'round/<str:round_name>/',
        views.interview_round,
        name='interview_round'
    ),

    path(
        'round-result/<str:round_name>/',
        views.round_result,
        name='round_result'
    ),

    path(
        'final-result/',
        views.final_result,
        name='final_result'
    ),
]
