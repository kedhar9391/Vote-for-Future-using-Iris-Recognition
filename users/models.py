from django.db import models
from django.contrib.auth.models import User, AbstractUser
from PIL import Image
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.validators import MinValueValidator, MaxValueValidator

#class CustomUser(AbstractUser):
  #  iris_data = models.TextField(blank=True)

# Extending User Model Using a One-To-One Link
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    avatar = models.ImageField(default='default1.jpg', upload_to='profile_images')
    bio = models.TextField()

    def __str__(self):
        return self.user.username

    # resizing images
    def save(self, *args, **kwargs):
        super().save()

        img = Image.open(self.avatar.path)

        if img.height > 150 or img.width > 150:
            new_img = (150, 150)
            img.thumbnail(new_img)
            img.save(self.avatar.path)

class Voter(models.Model):
    votername = models.CharField(max_length=100)    
    email = models.CharField(max_length=100)    
    age = models.IntegerField(validators=[
        MinValueValidator(19, message="You must be at least 19 years old"),
        MaxValueValidator(150, message="Please enter a valid age")
    ]) 
    gender = models.CharField(max_length=100)    
    state = models.CharField(max_length=100)    
    city = models.CharField(max_length=100)
    status = models.CharField(max_length=100, default='default')
    voterid = models.CharField(max_length=100, default='default')
    password = models.CharField(max_length=32)
    iris_image = models.ImageField(upload_to='iris_images/')
    face_image = models.ImageField(upload_to='face_images/')
    submit_choice = models.CharField(max_length=100)
    has_voted = models.BooleanField(default=False)

class VoterRegistration(models.Model):
    voter = models.OneToOneField(Voter, on_delete=models.CASCADE)

    class Image(models.Model):
        image = models.ImageField(upload_to='images/')
        
    def __str__(self):
        return self.voter.email

    # resizing images
    def save(self, *args, **kwargs):
        super().save()

class Statecity(models.Model):
    state = models.CharField(max_length=100)    
    city = models.CharField(max_length=100)

class State(models.Model):
    name = models.CharField(max_length=100)
    def __str__(self):
        return self.name

class City(models.Model):
    name = models.CharField(max_length=100)
    state = models.ForeignKey(State, on_delete=models.CASCADE)    
    def __str__(self):
        return self.name    

class Vote(models.Model):
    party = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=1)

    class Meta:
        unique_together = ('user',)  # ensure each user can only vote once