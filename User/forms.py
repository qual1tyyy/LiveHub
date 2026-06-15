from django import forms
from .models import LiveHubUser

class SignUpForm(forms.ModelForm):
    password_1 = forms.CharField(widget=forms.PasswordInput, required=True, label='Пароль')
    password_2 = forms.CharField(widget=forms.PasswordInput, required=True, label='Повторите пароль')

    class Meta:
        model = LiveHubUser
        fields = ('username', 'email', 'photo', 'phone_number', 'password_1', 'password_2')


class SignInForm(forms.Form):
    username = forms.CharField(
        label="Логин", 
        widget=forms.TextInput(attrs={'placeholder': 'Введите ваш логин'})
    )
    password = forms.CharField(
        label="Пароль", 
        widget=forms.PasswordInput(attrs={'placeholder': 'Введите ваш пароль'})
    )


class ActivationCodeForm(forms.Form):
    code = forms.CharField(
        max_length=4, 
        min_length=4,
        label="Код подтверждения", 
        widget=forms.TextInput(attrs={'placeholder': 'X X X X', 'autocomplete': 'off'})
    )

    def clean_code(self):
        code = self.cleaned_data.get('code', '').strip()
        if not code.isdigit():
            raise forms.ValidationError("Код подтверждения должен состоять только из цифр.")
        return code