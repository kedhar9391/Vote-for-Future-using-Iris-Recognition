
from django.urls import path
from .views import VoterRegistrationListView, home, profile, RegisterView, VoterRegisterView, voter_login, voter_login1, voter_login2, cast_vote, register_with_iris, register_with_face, load_cities, voter_profile

urlpatterns = [
    path('', home, name='users-home'),
    path('voterslist/', VoterRegistrationListView.as_view(), name='voterslist'),
    path('register/', VoterRegisterView.as_view(), name='users-register'),
    path('register_with_iris/', register_with_iris, name='register_with_iris'),
    path('register_with_face/', register_with_face, name='register_with_face'),
    path('iris/', voter_login2, name='users_iris'),
    path('face/', voter_login1, name='users_face'),
    path('voter_signin/', voter_login, name='users_signin'),
    path('profile/', profile, name='users-profile'),
    path('voter_profile/', voter_profile, name='voter-profile'),
    path('vote/', cast_vote, name='vote_casting'),
    path('ajax/load-cities/', load_cities, name='ajax_load_cities'),
]
