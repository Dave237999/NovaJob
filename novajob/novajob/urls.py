from django.contrib import admin
from django.urls import path, include
from jobs import views as jobs_views
from users import views as users_views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Routes admin personnalisées EN PREMIER
    path('admin/accueil/', users_views.accueil_administrateur, name='accueil_administrateur'),
    path('admin/dashboard/', users_views.dashboard_super_admin, name='dashboard_super_admin'),
    path('admin/offre/<int:offre_id>/', users_views.detail_offre_admin, name='detail_offre_admin'),
    path('admin/', admin.site.urls),
    
    # Routes publiques et principales
    path('', jobs_views.page_accueil, name='accueil'),
    path('offres/', jobs_views.liste_offres, name='offres'),
    path('', include('users.urls')),
    path('jobs/', include('jobs.urls')),
    
    # Authentification & Inscription
    path('inscription/', users_views.inscription, name='inscription'),
    path('connexion/', users_views.connexion, name='connexion'),
    path('deconnexion/', users_views.deconnexion, name='deconnexion'),
    
    # Gestion des offres (Recruteur)
    path('mes-offres/', jobs_views.mes_offres, name='mes_offres'),
    path('supprimer-offre/<int:offre_id>/', jobs_views.supprimer_offre, name='supprimer_offre'),
    path('offre/<int:offre_id>/candidatures/', jobs_views.voir_candidatures, name='voir_candidatures'),
    path('postuler/<int:offre_id>/', jobs_views.postuler, name='postuler'),
    
    # Route unifiée pour la gestion/modification du profil de TOUS les utilisateurs
    path('profil/', users_views.modifier_profil, name='modifier_profil'),
    
    # Raccourcis de consultation
    path('profil/', users_views.modifier_profil, name='profil_candidat'),
    path('profil-recruteur/', users_views.modifier_profil, name='profil_recruteur'),
    path('offre/<int:pk>/', jobs_views.detail_offre, name='detail_offre'),
    path("recruteur/<int:user_id>/", users_views.detail_recruteur, name="detail_recruteur"),
    path("candidat/<int:user_id>/", users_views.detail_candidat, name="detail_candidat"),
    path("verifier-code/", users_views.verifier_code, name="verifier_code"),
    
    # Flux de réinitialisation de mot de passe (Django Auth)
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="users/password_reset.html",
            email_template_name="users/password_reset_email.html",
            subject_template_name="users/password_reset_subject.txt",
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="users/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "password-reset-confirm/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="users/password_reset_confirm.html"
        ),
        name="password_reset_confirm",
    ),
    path(
        "password-reset-complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="users/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)