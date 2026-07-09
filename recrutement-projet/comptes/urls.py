from django.contrib.auth.views import LogoutView
from django.urls import path
from . import views

urlpatterns = [
    path('connexion/', views.ConnexionView.as_view(), name='connexion'),
    path('deconnexion/', LogoutView.as_view(), name='deconnexion'),
    path('apres-connexion/', views.redirection_apres_connexion, name='redirection_apres_connexion'),

    path('inscription/', views.inscription_choix, name='inscription_choix'),
    path('inscription/candidat/', views.inscription_candidat, name='inscription_candidat'),
    path('inscription/recruteur/', views.inscription_recruteur, name='inscription_recruteur'),

    path('mon-profil/', views.mon_profil, name='mon_profil'),
]
