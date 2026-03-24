from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

# This tells Django to use YOUR CustomUser model instead of the default one!
User = get_user_model()

class CustomRegistrationForm(UserCreationForm):
    # Make the email explicitly required
    email = forms.EmailField(
        required=True, 
        help_text='Required. We will use this to send your booking confirmations.'
    )

    class Meta(UserCreationForm.Meta):
        model = User
        # Add 'email' to the standard list of fields (username, password, etc.)
        fields = UserCreationForm.Meta.fields + ('email',)