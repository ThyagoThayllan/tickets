from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import login
from django.contrib.auth import logout
from django.http import HttpRequest
from django.http import HttpResponse
from django.http import HttpResponseRedirect
from django.shortcuts import redirect
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.generic import TemplateView

from accounts.forms import LoginForm
from accounts.forms import SignUpForm
from accounts.mixins import AnonymousOnlyMixin
from accounts.mixins import RedirectAfterAuthenticationMixin


@method_decorator(sensitive_post_parameters(), name='dispatch')
@method_decorator(never_cache, name='dispatch')
class UserLoginView(AnonymousOnlyMixin, RedirectAfterAuthenticationMixin, TemplateView):
    template_name = 'accounts/login.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        context = {'form': LoginForm(request), 'next_url': self.get_next_url(request)}

        return render(request, self.template_name, context)

    def post(self, request: HttpRequest) -> HttpResponse | HttpResponseRedirect:
        form = LoginForm(request, data=request.POST)

        if not form.is_valid():
            context = {'form': form, 'next_url': self.get_next_url(request)}

            return render(request, self.template_name, context)

        login(request, form.get_user())

        return redirect(self.get_next_url(request))


class UserLogoutView(View):
    def post(self, request: HttpRequest) -> HttpResponseRedirect:
        logout(request)

        messages.info(request, 'Você saiu da sua conta.')

        return redirect(settings.LOGOUT_REDIRECT_URL)


@method_decorator(sensitive_post_parameters(), name='dispatch')
@method_decorator(never_cache, name='dispatch')
class UserSignUpView(AnonymousOnlyMixin, RedirectAfterAuthenticationMixin, TemplateView):
    template_name = 'accounts/signup.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        context = {'form': SignUpForm(), 'next_url': self.get_next_url(request)}

        return render(request, self.template_name, context)

    def post(self, request: HttpRequest) -> HttpResponse | HttpResponseRedirect:
        form = SignUpForm(request.POST)

        if not form.is_valid():
            context = {'form': form, 'next_url': self.get_next_url(request)}

            return render(request, self.template_name, context)

        user = get_user_model().objects.create_user(
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password1'],
            username=form.cleaned_data['username'],
        )

        login(request, user)

        messages.success(request, 'Conta criada com sucesso. Bem-vindo!')

        return redirect(self.get_next_url(request))
