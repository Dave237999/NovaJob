from django.urls import path
from . import views

urlpatterns = [
    path('admin-dashboard/', views.dashboard_super_admin, name='dashboard_super_admin'),
    path('admin/accueil/', views.accueil_administrateur, name='accueil_administrateur'),
]