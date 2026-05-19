from django.urls import path
from . import views

urlpatterns = [
    path('login/',              views.login_view,      name='login'),
    path('logout/',             views.logout_view,     name='logout'),
    path('espace/',             views.espace_etudiant, name='espace_etudiant'),
    path('inscrire/<int:formation_id>/', views.inscrire, name='inscrire'),
    path('desinscrire/',        views.desinscrire,     name='desinscrire'),
]