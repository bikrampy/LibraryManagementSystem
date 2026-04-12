from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Book


# Shared dark-theme input classes (kept DRY)
DARK_INPUT = (
    "w-full px-4 py-2 rounded-lg "
    "bg-[rgba(255,255,255,0.02)] border border-[rgba(255,255,255,0.04)] "
    "text-[rgba(230,238,248,0.95)] placeholder-[rgba(230,238,248,0.55)] "
    "focus:outline-none focus:ring-2 focus:ring-[rgba(255,184,107,0.18)]"
)

DARK_FILE = (
    "w-full text-sm rounded-lg px-3 py-2 bg-[rgba(255,255,255,0.02)] "
    "border border-[rgba(255,255,255,0.04)] text-[rgba(230,238,248,0.9)]"
)


class SignUpForm(UserCreationForm):
    is_publisher = forms.ChoiceField(
        choices=[('0', 'User'), ('1', 'Publisher')],
        widget=forms.RadioSelect(attrs={
            # RadioSelect outer container class (the exact markup will depend on Django version)
            'class': 'flex gap-4 items-center text-[rgba(230,238,248,0.85)]'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'is_publisher', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Username
        if 'username' in self.fields:
            self.fields['username'].widget.attrs.update({
                'class': DARK_INPUT,
                'placeholder': 'Choose a username'
            })

        # Email
        if 'email' in self.fields:
            self.fields['email'].widget.attrs.update({
                'class': DARK_INPUT,
                'placeholder': 'you@example.com',
                'type': 'email'
            })

        # Password1
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({
                'class': DARK_INPUT,
                'placeholder': 'Create a password'
            })

        # Password2
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({
                'class': DARK_INPUT,
                'placeholder': 'Confirm password'
            })

        # Radio group: keep labels readable in dark theme
        if 'is_publisher' in self.fields:
            # Add class to individual radio inputs via renderer-friendly attr
            # (some Django versions put attrs on the <ul> wrapper; keep both safe)
            self.fields['is_publisher'].widget.attrs.update({
                'class': 'flex gap-4 items-center text-[rgba(230,238,248,0.85)]'
            })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_publisher = self.cleaned_data.get('is_publisher') == '1'
        if commit:
            user.save()
            if user.is_publisher:
                # create publisher profile if your app uses it
                from .models import PublisherProfile
                PublisherProfile.objects.get_or_create(user=user)
        return user


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ('title', 'description', 'pdf')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': DARK_INPUT,
                'placeholder': 'Book title'
            }),
            'description': forms.Textarea(attrs={
                'class': DARK_INPUT,
                'rows': 5,
                'placeholder': 'Short description or blurb'
            }),
            'pdf': forms.ClearableFileInput(attrs={
                'class': DARK_FILE
            }),
        }


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': DARK_INPUT,
                'placeholder': 'First name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': DARK_INPUT,
                'placeholder': 'Last name'
            }),
            'email': forms.EmailInput(attrs={
                'class': DARK_INPUT,
                'placeholder': 'you@example.com'
            }),
        }


class LoginForm(AuthenticationForm):
    """
    AuthenticationForm with dark-theme widget attributes.
    Django's AuthenticationForm exposes 'username' and 'password' fields.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # username
        if 'username' in self.fields:
            self.fields['username'].widget.attrs.update({
                'class': DARK_INPUT,
                'placeholder': 'Enter your username or email',
                'autocomplete': 'username'
            })

        # password
        if 'password' in self.fields:
            self.fields['password'].widget.attrs.update({
                'class': DARK_INPUT,
                'placeholder': 'Enter your password',
                'autocomplete': 'current-password'
            })