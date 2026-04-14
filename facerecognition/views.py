import os, base64
import cv2
import numpy as np
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.middleware.gzip import GZipMiddleware
from django.views.decorators.csrf import csrf_exempt
from users.views import RegisterView, register_with_face
from users.forms import VoterRegisterForm

face_cascade = cv2.CascadeClassifier('facerecognition/haarcascade_frontalface_default.xml')

# Check if the classifier file is loaded correctly
if face_cascade.empty():
    raise IOError('Unable to load the face cascade classifier file')

# Initialize the webcam
cap = cv2.VideoCapture(0)

@csrf_exempt
def recognize(request):
    # Read the frames from the webcam
    ret, frame = cap.read()

    # Convert the frame to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces in the frame
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    # Draw rectangles around the faces
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

    # Convert the frame to JPEG
    _, jpeg = cv2.imencode('.jpg', frame)

    # encode image as base64 string
    img_base64 = base64.b64encode(jpeg.tobytes()).decode('utf-8')

    form = VoterRegisterForm(request.POST)
    # save user to database
    user = form.save(commit=False)
    user.face_image = img_base64
    user.save()


    # Return the JPEG as HTTP response
    #return HttpResponse(jpeg.tobytes(), content_type='image/jpeg')

    return render(register_with_face)