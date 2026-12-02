from django.urls import path

from .views import UserLoginView
from .views import UserLogoutView
from .views import UserSignUpView

app_name = 'accounts'

urlpatterns = [
    path('criar/', UserSignUpView.as_view(), name='signup'),
    path('entrar/', UserLoginView.as_view(), name='login'),
    path('sair/', UserLogoutView.as_view(), name='logout'),
]
