import random
import string
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Profile, State, City, Statecity, Voter
from django.core.validators import MinValueValidator, MaxValueValidator

GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]

def generate_random_alphanumeric(length):
    """Generate a length-digit random alphanumeric string."""
    chars = string.ascii_uppercase + string.ascii_lowercase + string.digits
    return ''.join(random.choices(chars, k=length))

class RegisterForm(UserCreationForm):
    # fields we want to include and customize in our form
    first_name = forms.CharField(max_length=100,
                                 required=True,
                                 widget=forms.TextInput(attrs={'placeholder': 'First Name',
                                                               'class': 'form-control',
                                                               }))
    last_name = forms.CharField(max_length=100,
                                required=True,
                                widget=forms.TextInput(attrs={'placeholder': 'Last Name',
                                                              'class': 'form-control',
                                                              }))
    username = forms.CharField(max_length=100,
                               required=True,
                               widget=forms.TextInput(attrs={'placeholder': 'Username',
                                                             'class': 'form-control',
                                                             }))
    email = forms.EmailField(required=True,
                             widget=forms.TextInput(attrs={'placeholder': 'Email',
                                                           'class': 'form-control',
                                                           }))
    password1 = forms.CharField(max_length=50,
                                required=True,
                                widget=forms.PasswordInput(attrs={'placeholder': 'Password',
                                                                  'class': 'form-control',
                                                                  'data-toggle': 'password',
                                                                  'id': 'password',
                                                                  }))
    password2 = forms.CharField(max_length=50,
                                required=True,
                                widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password',
                                                                  'class': 'form-control',
                                                                  'data-toggle': 'password',
                                                                  'id': 'password',
                                                                  }))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username',
                  'email', 'password1', 'password2']

class VoterRegisterForm(forms.ModelForm):
    # fields we want to include and customize in our form
    votername = forms.CharField(max_length=100,
                                required=True,
                                widget=forms.TextInput(attrs={'placeholder': 'Full Name',
                                                              'class': 'form-control',
                                                              }))
    age = forms.IntegerField(validators=[
                            MinValueValidator(19),
                            MaxValueValidator(150)
                          ],
                          required=True,
                          widget=forms.TextInput(attrs={'placeholder': 'Age',
                                                        'class': 'form-control',
                                                        }))
    email = forms.EmailField(required=True,
                             widget=forms.TextInput(attrs={'placeholder': 'Email',
                                                           'class': 'form-control',
                                                           }))

    gender = forms.ChoiceField(
        choices=GENDER_CHOICES, widget=forms.RadioSelect)
    state = forms.ModelChoiceField(queryset=State.objects.all().order_by(
        'name'), empty_label="Select a state", to_field_name="name", widget=forms.Select(attrs={'style': 'width: 275px;'}))
    city = forms.ModelChoiceField(queryset=City.objects.all().order_by(
        'name'), empty_label="Select a city", to_field_name="name", widget=forms.Select(attrs={'style': 'width: 275px;'}))
    password = forms.CharField(
        label='Password', max_length=32, widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-control', 'data-toggle': 'password1','id': 'password1'}), required=False)
    voterid = forms.CharField(
        widget=forms.HiddenInput(), initial='Iris', required=False)
    status = forms.CharField(
        widget=forms.HiddenInput(), initial='Status', required=False)
    submit_choice = forms.CharField(widget=forms.HiddenInput(), required=False)

    def __init__(self, *args, **kwargs):
        super(VoterRegisterForm, self).__init__(*args, **kwargs)
        self.fields['submit_choice'].initial = None

    class Meta:
        model = Voter
        fields = ['votername', 'age', 'email',
                  'gender', 'state', 'city', 'password', 'status',
                    'submit_choice', 
                    'voterid']
    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['voterid'] = generate_random_alphanumeric(6)
        cleaned_data['status'] = cleaned_data.get('submit_choice')
        print(cleaned_data)
        return cleaned_data

class VoterRegisterFormWithIris(forms.ModelForm):
    # fields we want to include and customize in our form
    votername = forms.CharField(max_length=100,
                                required=True,
                                widget=forms.TextInput(attrs={'placeholder': 'Full Name',
                                                              'class': 'form-control',
                                                              }))
    age = forms.IntegerField(validators=[
                            MinValueValidator(19),
                            MaxValueValidator(150)
                          ],
                          required=True,
                          widget=forms.TextInput(attrs={'placeholder': 'Age',
                                                        'class': 'form-control',
                                                        }))
    email = forms.EmailField(required=True,
                             widget=forms.TextInput(attrs={'placeholder': 'Email',
                                                           'class': 'form-control',
                                                           }))

    gender = forms.ChoiceField(
        choices=GENDER_CHOICES, widget=forms.RadioSelect, required=False)
    state = forms.ModelChoiceField(queryset=State.objects.all().order_by(
        'name'), empty_label="Select a state", to_field_name="name", widget=forms.Select(attrs={'style': 'width: 275px;'}), required=False)
    city = forms.ModelChoiceField(queryset=City.objects.all().order_by(
        'name'), empty_label="Select a city", to_field_name="name", widget=forms.Select(attrs={'style': 'width: 275px;'}), required=False)
    voterid = forms.CharField(
        widget=forms.HiddenInput(), initial='Iris', required=False)
    iris_image = forms.ImageField(label='Select an iris image', required=True)
    
    status = forms.CharField(
        widget=forms.HiddenInput(), initial='Status', required=False)
    submit_choice = forms.CharField(widget=forms.HiddenInput(), required=False)

    def __init__(self, *args, **kwargs):
        super(VoterRegisterFormWithIris, self).__init__(*args, **kwargs)
        self.fields['submit_choice'].initial = None

    class Meta:
        model = Voter
        fields = ['votername', 'age', 'email',
                  'gender', 'state', 'city', 'status',
                    'iris_image', 'submit_choice', 
                    'voterid']
    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['voterid'] = generate_random_alphanumeric(6)
        cleaned_data['status'] = cleaned_data.get('submit_choice')
        print(cleaned_data)
        return cleaned_data

class VoterRegisterFormWithFace(forms.ModelForm):
    # fields we want to include and customize in our form
    votername = forms.CharField(max_length=100,
                                required=True,
                                widget=forms.TextInput(attrs={'placeholder': 'Full Name',
                                                              'class': 'form-control',
                                                              }))
    age = forms.IntegerField(validators=[
                            MinValueValidator(19),
                            MaxValueValidator(150)
                          ],
                          required=False,
                          widget=forms.TextInput(attrs={'placeholder': 'Age',
                                                        'class': 'form-control',
                                                        }))
    email = forms.EmailField(required=False,
                             widget=forms.TextInput(attrs={'placeholder': 'Email',
                                                           'class': 'form-control',
                                                           }))

    gender = forms.ChoiceField(
        choices=GENDER_CHOICES, widget=forms.RadioSelect, required=False)
    state = forms.ModelChoiceField(queryset=State.objects.all().order_by(
        'name'), empty_label="Select a state", to_field_name="name", widget=forms.Select(attrs={'style': 'width: 275px;'}), required=False)
    city = forms.ModelChoiceField(queryset=City.objects.all().order_by(
        'name'), empty_label="Select a city", to_field_name="name", widget=forms.Select(attrs={'style': 'width: 275px;'}), required=False)
    voterid = forms.CharField(
        widget=forms.HiddenInput(), initial='Face', required=False)
    face_image = forms.ImageField(label='Select an face image', required=False)
    status = forms.CharField(
        widget=forms.HiddenInput(), initial='Status', required=False)
    submit_choice = forms.CharField(widget=forms.HiddenInput(), required=False)

    def __init__(self, *args, **kwargs):
        super(VoterRegisterFormWithFace, self).__init__(*args, **kwargs)
        self.fields['submit_choice'].initial = None

    class Meta:
        model = Voter
        fields = ['votername', 'age', 'email',
                  'gender', 'state', 'city', 'status',
                    'face_image',
                    'submit_choice', 
                    'voterid']
    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['voterid'] = generate_random_alphanumeric(6)
        cleaned_data['status'] = cleaned_data.get('submit_choice')
        print(cleaned_data)
        return cleaned_data

class LoginForm(AuthenticationForm):
    username = forms.CharField(max_length=100,
                               required=True,
                               widget=forms.TextInput(attrs={'placeholder': 'Full Name / Username',
                                                             'class': 'form-control',
                                                             }))
    password = forms.CharField(max_length=50,
                               required=True,
                               widget=forms.PasswordInput(attrs={'placeholder': 'Password',
                                                                 'class': 'form-control',
                                                                 }))
    remember_me = forms.BooleanField(required=False)

    class Meta:
        model = User
        fields = ['username', 'password', 'remember_me']

class VoterLoginForm(forms.Form):
    """Simple login form for voters using their voter name and password."""
    votername = forms.CharField(max_length=100,
                               required=True,
                               widget=forms.TextInput(attrs={'placeholder': 'Votername',
                                                             'class': 'form-control',
                                                             }))
    password = forms.CharField(max_length=50,
                               required=True,
                               widget=forms.PasswordInput(attrs={'placeholder': 'Password',
                                                                 'class': 'form-control',
                                                                 }))
    remember_me = forms.BooleanField(required=False)

class VoterLoginFormWithIris(forms.Form):
    votername = forms.CharField(
        label='Voter Name',
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Enter voter name'})
    )
    iris_image = forms.ImageField(
        label='Iris Image',
        widget=forms.FileInput(attrs={'accept': 'image/*'})
    )

class UpdateUserForm(forms.ModelForm):
    username = forms.CharField(max_length=100,
                               required=True,
                               widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True,
                             widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email']


class UpdateProfileForm(forms.ModelForm):
    avatar = forms.ImageField(widget=forms.FileInput(
        attrs={'class': 'form-control-file'}))
    bio = forms.CharField(widget=forms.Textarea(
        attrs={'class': 'form-control', 'rows': 5}))

    class Meta:
        model = Profile
        fields = ['avatar', 'bio']
