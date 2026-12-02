from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import password_validators_help_text_html
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.forms import CharField
from django.forms import EmailField
from django.forms import PasswordInput

from tickets.forms import BaseForm


class LoginForm(BaseForm, AuthenticationForm):
    pass


class SignUpForm(BaseForm):
    email = EmailField(label='E-mail')

    password1 = CharField(
        help_text=password_validators_help_text_html(),
        label='Senha',
        widget=PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    password2 = CharField(
        help_text='Digite a mesma senha novamente.',
        label='Confirmação da senha',
        widget=PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    username = CharField(
        help_text='Até 150 caracteres. Use apenas letras, números e @/./+/-/_.',
        label='Nome de usuário',
        max_length=150,
        validators=[UnicodeUsernameValidator()],
    )

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password1')

        password_confirmation = cleaned_data.get('password2')

        if not password or not password_confirmation:
            return cleaned_data

        if password != password_confirmation:
            self.add_error('password2', 'As senhas não coincidem.')

            return cleaned_data

        user_for_validation = get_user_model()(
            email=cleaned_data.get('email', ''),
            username=cleaned_data.get('username', ''),
        )

        try:
            validate_password(password, user=user_for_validation)
        except ValidationError as error:
            self.add_error('password1', error)

        return cleaned_data

    def clean_username(self):
        username = self.cleaned_data['username']

        if get_user_model().objects.filter(username__iexact=username).exists():
            raise ValidationError('Já existe um usuário com este nome.')

        return username
