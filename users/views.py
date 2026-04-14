from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.urls import reverse_lazy, reverse
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.views.generic import ListView
from users.models import Voter, Vote, City, State
from users.forms import VoterRegisterForm
from django.http import JsonResponse, HttpResponse
from django.core.files.base import ContentFile
from PIL import Image
from django import forms
import cv2
import os
import base64
import numpy as np
import face_recognition

from .forms import RegisterForm, LoginForm, UpdateUserForm, UpdateProfileForm, VoterRegisterForm, VoterRegisterFormWithFace, VoterRegisterFormWithIris, VoterLoginForm, VoterLoginFormWithIris


def custom_logout(request):
    logout(request)
    return redirect('login')


def home(request):
    return render(request, 'users/home.html')


def voter_login(request):
    """Standard username/password voter login."""
    if request.method == 'POST':
        form = VoterLoginForm(request.POST)
        if form.is_valid():
            votername = form.cleaned_data.get('votername')
            password = form.cleaned_data.get('password')

            user = authenticate(request, username=votername, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, 'You have successfully logged in!')
                    return redirect('vote_casting')
                else:
                    messages.error(request, 'Your account is not active.')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = VoterLoginForm()
    return render(request, 'users/voter_signin.html', {'form': form})


def _decode_base64_image(b64_string):
    """Decode a base64-encoded image string (from browser) into a numpy array."""
    # Strip data URL prefix if present: "data:image/jpeg;base64,..."
    if ',' in b64_string:
        b64_string = b64_string.split(',', 1)[1]
    img_bytes = base64.b64decode(b64_string)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return frame


def voter_login1(request):
    """Face-recognition voter login. Accepts base64 image captured in browser."""
    if request.method == 'POST':
        face_data = request.POST.get('face_data', '')
        if not face_data:
            messages.error(request, 'No face image received. Please capture your face first.')
            return redirect('users_face')

        frame = _decode_base64_image(face_data)
        if frame is None:
            messages.error(request, 'Could not decode the captured image.')
            return redirect('users_face')

        face_locations = face_recognition.face_locations(frame)
        if not face_locations:
            messages.error(request, 'No face detected in the captured image. Please try again.')
            return redirect('users_face')

        unknown_encoding = face_recognition.face_encodings(frame, face_locations)[0]

        for voter in Voter.objects.exclude(face_image=''):
            if voter.face_image:
                known_image_path = voter.face_image.path
                known_image = cv2.imread(known_image_path)
                if known_image is None:
                    continue
                known_encodings = face_recognition.face_encodings(known_image)
                if not known_encodings:
                    continue
                known_encoding = known_encodings[0]
                if face_recognition.compare_faces([known_encoding], unknown_encoding)[0]:
                    user = User.objects.filter(username=voter.votername).first()
                    if user:
                        login(request, user)
                        messages.success(request, f'Welcome back, {voter.votername}!')
                        return redirect('vote_casting')
                    else:
                        messages.error(request, 'Matching user account not found.')
                        return redirect('users_face')

        messages.error(request, 'Face not recognized. Please register first.')
        return redirect('users_face')

    return render(request, 'users/face.html')


def compare_iris(iris_img1, iris_img2):
    """Compare two iris images (numpy BGR arrays). Returns True if they match."""
    gray1 = cv2.cvtColor(iris_img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(iris_img2, cv2.COLOR_BGR2GRAY)
    gray1 = cv2.equalizeHist(gray1)
    gray2 = cv2.equalizeHist(gray2)

    _, bin1 = cv2.threshold(gray1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, bin2 = cv2.threshold(gray2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    bitwise_xor = cv2.bitwise_xor(bin1, bin2)
    score = np.count_nonzero(bitwise_xor == 255) / float(bitwise_xor.size)
    return score < 0.2


def voter_login2(request):
    """Iris-based voter login."""
    form = VoterLoginFormWithIris()
    if request.method == 'POST':
        form = VoterLoginFormWithIris(request.POST, request.FILES)
        if form.is_valid():
            votername = form.cleaned_data.get('votername')
            iris_image_file = form.cleaned_data.get('iris_image')

            # Read the uploaded iris image into a numpy array
            file_bytes = np.frombuffer(iris_image_file.read(), np.uint8)
            uploaded_iris = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

            if uploaded_iris is None:
                messages.error(request, 'Could not read the uploaded iris image.')
                return render(request, 'users/iris.html', {'form': form})

            voters = Voter.objects.filter(votername=votername, registration_type='iris')
            for voter in voters:
                if voter.iris_image:
                    stored_iris = cv2.imread(voter.iris_image.path)
                    if stored_iris is not None and compare_iris(stored_iris, uploaded_iris):
                        user = User.objects.filter(username=voter.votername).first()
                        if user:
                            login(request, user)
                            messages.success(request, f'Welcome, {votername}!')
                            return redirect('vote_casting')

            messages.error(request, 'Invalid credentials or iris not recognized.')
    return render(request, 'users/iris.html', {'form': form})


def cast_vote(request):
    """Allow an authenticated voter to cast exactly one vote."""
    user = request.user

    if not user.is_authenticated:
        return redirect('users_face')

    # Check if the user has already voted
    already_voted = Vote.objects.filter(user=user).exists()

    if request.method == 'POST':
        if already_voted:
            messages.error(request, 'You have already voted.')
            return redirect('users-home')

        party = request.POST.get('party')
        if not party:
            messages.error(request, 'Please select a party to vote for.')
            return render(request, 'users/votecasting.html')

        vote = Vote(party=party, user=user)
        vote.save()
        
        # Update Voter model flag for consistency
        voter = Voter.objects.filter(votername=user.username).first()
        if voter:
            voter.has_voted = True
            voter.save()
            
        messages.success(request, 'Your vote has been cast successfully!')
        return redirect('users-home')

    if already_voted:
        messages.info(request, 'You have already voted.')
        return redirect('users-home')

    return render(request, 'users/votecasting.html')


def is_staff_user(user):
    """Returns True only for staff / admin accounts."""
    return user.is_authenticated and user.is_staff


class VoterRegistrationListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Admin-only: list of all registered voters."""
    model = Voter
    template_name = 'users/voterslist.html'
    context_object_name = 'registrations'

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to view that page.')
        return redirect('users-home')


class RegisterView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Admin-only: create a standard Django User account."""
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to access that page.')
        return redirect('users-home')

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')
            return redirect(to='login')
        return render(request, self.template_name, {'form': form})


class VoterRegisterView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Admin-only: register a new voter."""
    form_class = VoterRegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to access that page.')
        return redirect('users-home')

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)
        if form.is_valid():
            name = form.cleaned_data.get('votername')
            if Voter.objects.filter(votername=name).exists():
                messages.error(request, 'Voter is already registered')
            else:
                form.save()
                email = form.cleaned_data.get('email')
                password = form.cleaned_data.get('password')
                user, created = User.objects.get_or_create(username=name, email=email)
                if created and password:
                    user.set_password(password)
                    user.save()
                messages.success(request, f'Voter account created for {email}')
                return redirect(to='users-home')
        else:
            print(form.errors)
        return render(request, self.template_name, {'form': form})


@user_passes_test(is_staff_user, login_url='users_signin')
def register_with_iris(request):
    """Admin-only: register a voter using iris image."""
    form = VoterRegisterFormWithIris()
    if request.method == 'POST':
        form = VoterRegisterFormWithIris(request.POST, request.FILES)
        if form.is_valid():
            voter_name = form.cleaned_data.get('votername')
            if Voter.objects.filter(votername=voter_name).exists():
                messages.warning(request, 'This voter is already registered!')
            else:
                voter = form.save(commit=False)
                voter.registration_type = 'iris'
                voter.save()
                user, created = User.objects.get_or_create(username=voter_name, email=voter.email)
                if created:
                    user.set_password(voter.password or 'password')
                    user.save()
                messages.success(request, 'Voter registered with iris successfully!')
                return redirect('users-home')
    return render(request, 'users/register_with_iris.html', {'form': form})


@user_passes_test(is_staff_user, login_url='users_signin')
def register_with_face(request):
    """Admin-only: register voter with face captured via browser WebRTC (base64)."""
    if request.method == 'POST':
        form = VoterRegisterFormWithFace(request.POST)
        face_data = request.POST.get('face_data', '')

        if form.is_valid():
            voter = form.save(commit=False)
            voter.registration_type = 'face'

            if face_data:
                # Decode and validate the face image
                frame = _decode_base64_image(face_data)
                if frame is not None:
                    face_locations = face_recognition.face_locations(frame)
                    if not face_locations:
                        messages.error(request, 'No face detected in the captured image. Please try again.')
                        return render(request, 'users/register_with_face.html', {'form': form})

                    # Encode as JPEG and save through Django's ImageField
                    _, buffer = cv2.imencode('.jpg', frame)
                    image_content = ContentFile(buffer.tobytes(), name=f'face_{voter.votername}.jpg')
                    voter.face_image.save(f'face_{voter.votername}.jpg', image_content, save=False)
                else:
                    messages.error(request, 'Could not decode face image.')
                    return render(request, 'users/register_with_face.html', {'form': form})
            else:
                messages.error(request, 'No face image received. Please capture your face.')
                return render(request, 'users/register_with_face.html', {'form': form})

            voter.save()
            user, created = User.objects.get_or_create(username=voter.votername, email=voter.email)
            if created:
                user.set_password(voter.password or 'password')
                user.save()
            messages.success(request, 'Registration successful!')
            return redirect('login')
        else:
            print(form.errors)
    else:
        form = VoterRegisterFormWithFace()

    return render(request, 'users/register_with_face.html', {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality
class CustomLoginView(LoginView):
    form_class = LoginForm

    def get_success_url(self):
        """Staff go to home (admin panel accessible); voters go straight to vote."""
        if self.request.user.is_staff:
            return reverse_lazy('users-home')
        return reverse_lazy('vote_casting')

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')
        if not remember_me:
            self.request.session.set_expiry(0)
            self.request.session.modified = True
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = ("We've emailed you instructions for setting your password, "
                       "if an account exists with the email you entered. You should receive them shortly. "
                       "If you don't receive an email, "
                       "please make sure you've entered the address you registered with, and check your spam folder.")
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        # FIX: pass request.FILES (not request.FILES['image']) so the form
        # receives the entire files dict; let the form find its own field name.
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=request.user.profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})


def load_cities(request):
    state_name = request.GET.get('state')
    cities = City.objects.filter(state__name=state_name).order_by('name')
    return render(request, 'users/city_dropdown_list_options.html', {'cities': cities})


@login_required
def voter_profile(request):
    """Show the logged-in voter's personal details and voting status."""
    user = request.user
    voter = Voter.objects.filter(votername=user.username).first()
    
    # Source of truth for voting status is the Vote model
    has_voted = Vote.objects.filter(user=user).exists()
    
    # Sync Voter model if needed (optional but good for data integrity)
    if voter and voter.has_voted != has_voted:
        voter.has_voted = has_voted
        voter.save()

    return render(request, 'users/voter_profile.html', {
        'voter': voter,
        'has_voted': has_voted
    })
