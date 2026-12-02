from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import redirect
from django.shortcuts import resolve_url
from django.utils.http import url_has_allowed_host_and_scheme


class AnonymousOnlyMixin:
    """Sends users that are already logged in away from the login and sign up pages."""

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(settings.LOGIN_REDIRECT_URL)

        return super().dispatch(request, *args, **kwargs)


class RedirectAfterAuthenticationMixin:
    """Resolves where to send the user once authenticated, ignoring unsafe `next` values."""

    def get_next_url(self, request):
        next_url = request.POST.get('next') or request.GET.get('next', '')

        is_safe_url = url_has_allowed_host_and_scheme(
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
            url=next_url,
        )

        return next_url if is_safe_url else resolve_url(settings.LOGIN_REDIRECT_URL)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Anonymous users go to the login page; logged users that are not staff get a 403."""

    def test_func(self):
        return self.request.user.is_staff
