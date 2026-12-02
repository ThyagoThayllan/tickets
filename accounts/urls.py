from django.urls import path

from .views import Login
from .views import Logout
from .views import SignUp

app_name = 'accounts'

urlpatterns = [
    path('criar/', SignUp.as_view(), name='signup'),
    path('entrar/', Login.as_view(), name='login'),
    path('sair/', Logout.as_view(), name='logout'),
]
