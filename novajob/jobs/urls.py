from django.urls import path
from . import views

urlpatterns = [
    # Route unifiée pour la publication / création d'offre
    path('publier/', views.creer_offre, name='publier_offre'),
    
    # Autres routes
    path('creer-offre/', views.creer_offre, name='creer_offre'), # Gardé en doublon de sécurité si utilisé ailleurs
    path('offre/<int:offre_id>/candidatures/', views.voir_candidatures, name='voir_candidatures'),
    path('offre/<int:pk>/', views.detail_offre, name='detail_offre'),
]