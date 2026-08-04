from django.urls import path
from .views import (
    home, student_login, expert_login, student_signin, student_create,
    expert_list, expert_signin, expert_create, expert_profile, expert_detail, booking_confirm, booking_feedback, feedback_confirm,
    about, contact, logout_view
)

urlpatterns = [
    path('', home, name='home'),
    path('student-login/', student_login, name='student_login'),
    path('expert-login/', expert_login, name='expert_login'),
    path('student-signin/', student_signin, name='student_signin'),
    path('student-create/', student_create, name='student_create'),
    path('expert-list/', expert_list, name='expert_list'),
    path('expert-signin/', expert_signin, name='expert_signin'),
    path('expert-create/', expert_create, name='expert_create'),
    path('expert-profile/', expert_profile, name='expert_profile'),
    path('expert-detail/<int:expert_id>/', expert_detail, name='expert_detail'),
    path('mentors/book/<int:booking_id>/', booking_confirm, name='booking_confirm'),
    path('mentors/book/<int:booking_id>/feedback/', booking_feedback, name='booking_feedback'),
    path('mentors/feedback/<int:feedback_id>/done/', feedback_confirm, name='feedback_confirm'),
    path('logout/', logout_view, name='logout'),
    path('about/', about, name='about'),
    path('contact/', contact, name='contact'),
]