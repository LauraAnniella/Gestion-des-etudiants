from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('etudiant/', views.etudiant, name='etudiant-list'),
    path('etudiant/<int:pk>/', views.etudiant_detail, name='etudiant-detail'),
    path('etudiant/ajouter/', views.etudiant_create, name='etudiant-create'),
    path('etudiant/<int:pk>/modifier/', views.etudiant_update, name='etudiant-update'),
    path('etudiant/<int:pk>/supprimer/', views.etudiant_delete, name='etudiant-delete'),
    path('inscription/', views.inscription, name='inscription-list'),
    path('filiere/', views.filiere, name='filiere-list'),
    path('cours/', views.cours, name='cours-list'),
    path('enseignant/', views.enseignant, name='enseignant-list'),
    path('note/', views.note, name='note-list'),
    path('absence/', views.absence, name='absence-list'),
    path('emploi/', views.emploi, name='emploi-list'),
    path('examen/', views.examen, name='examen-list'),
    path('paiement/', views.paiement, name='paiement-list'),
    path('document/', views.document, name='document-list'),
    path('rapport/', views.rapport, name='rapport-list'),
    path('parametres/', views.parametres, name='parametres'),
]