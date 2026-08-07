from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('verify/', views.verify_voter, name='verify_voter'),
    path('vote/', views.cast_vote, name='cast_vote'),
    path('vote/success/', views.vote_success, name='vote_success'),
    path('already-voted/', views.already_voted_page, name='already_voted_page'),
    path('results/', views.live_results, name='live_results'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    # AJAX APIs
    path('api/vote-counts/', views.api_vote_counts, name='api_vote_counts'),
    path('api/districts/', views.api_get_districts, name='api_get_districts'),
    path('api/talukas/', views.api_get_talukas, name='api_get_talukas'),
    path('api/villages/', views.api_get_villages, name='api_get_villages'),
]
