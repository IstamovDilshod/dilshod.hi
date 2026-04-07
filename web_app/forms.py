from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Word

class WordForm(forms.ModelForm):
    class Meta:
        model = Word
        fields = ['word', 'meaning', 'example', 'synonym', 'category', 'level']
        widgets = {
            'word': forms.TextInput(attrs={'placeholder': 'Enter word'}),
            'meaning': forms.Textarea(attrs={'placeholder': 'Enter meaning'}),
            'example': forms.Textarea(attrs={'placeholder': 'Enter example sentence'}),
            'synonym': forms.TextInput(attrs={'placeholder': 'Enter synonym'}),
            'category': forms.Select(),
            'level': forms.Select(),
        }


class RegisterForm(UserCreationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter your username'
        })
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter your password'
        })
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Confirm your password'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']