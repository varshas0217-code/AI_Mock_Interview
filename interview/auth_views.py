
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages


def welcome(request):
    return render(request, 'interview/welcome.html')


def user_login(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        else:
            messages.error(
                request,
                "Invalid username or password. Please try again."
            )

    return render(request, 'interview/login.html')
