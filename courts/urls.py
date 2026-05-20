from django.urls import path
from . import views

urlpatterns = [

    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('courts/', views.courts_list, name='courts_list'),

    path('reservations/', views.my_reservations, name='my_reservations'),
    path('reservations/add/', views.add_reservation, name='add_reservation'),
    path('reservations/cancel/<int:reservation_id>/', views.cancel_reservation, name='cancel_reservation'),

    path('profile/', views.profile, name='profile'),
]
