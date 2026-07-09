from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('statistiques/', views.statistiques, name='statistiques'),

    # Côté candidat
    path('offres/', views.liste_offres, name='liste_offres'),
    path('offres/<int:pk>/', views.detail_offre, name='detail_offre'),
    path('offres/<int:pk>/postuler/', views.postuler, name='postuler'),
    path('mes-candidatures/', views.mes_candidatures, name='mes_candidatures'),

    # Côté recruteur
    path('recruteur/tableau-de-bord/', views.tableau_bord_recruteur, name='tableau_bord_recruteur'),
    path('recruteur/offres/creer/', views.creer_offre, name='creer_offre'),
    path('recruteur/offres/<int:pk>/modifier/', views.modifier_offre, name='modifier_offre'),
    path('recruteur/offres/<int:pk>/supprimer/', views.supprimer_offre, name='supprimer_offre'),
    path('recruteur/offres/<int:pk>/candidatures/', views.candidatures_offre, name='candidatures_offre'),
    path('recruteur/candidatures/<int:pk>/', views.detail_candidature, name='detail_candidature'),
]
