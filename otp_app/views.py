from django.shortcuts import render
from django.http import JsonResponse
import requests
import random
from datetime import datetime

API_KEY = "05b1bea7-4b89-4d86-af36-21db29a5d443"
DEVICE_ID = "6993f69f433c30448a8e8600"

def home(request):
    return render(request, 'login.html')

def send_otp(request):
    if request.method == "POST":
        phone = request.POST.get('phone')
        otp = str(random.randint(1000, 9999))
        request.session['otp'] = otp
        request.session['phone'] = phone  # Store phone for dashboard
        
        url = f"https://api.textbee.dev/api/v1/gateway/devices/{DEVICE_ID}/send-sms"
        payload = {"recipients": [phone], "message": f"Your OTP is: {otp}"}
        headers = {"x-api-key": API_KEY}
        
        requests.post(url, json=payload, headers=headers)
        return JsonResponse({"status": "success", "msg": "OTP sent successfully!"})

def verify_otp(request):
    if request.method == "POST":
        user_otp = request.POST.get('otp')
        if user_otp == request.session.get('otp'):
            request.session['authenticated'] = True
            return JsonResponse({"status": "success", "msg": "OTP verified successfully!", "redirect_url": "/dashboard/"})
        return JsonResponse({"status": "error", "msg": "Invalid OTP. Please try again."})

def dashboard(request):
    if not request.session.get('authenticated'):
        return render(request, 'login.html')
    
    phone = request.session.get('phone', 'Unknown')
    login_time = datetime.now().strftime('%B %d, %Y at %I:%M %p')
    
    return render(request, 'dashboard.html', {'phone': phone, 'login_time': login_time})

def logout(request):
    if request.method == "POST":
        request.session.flush()
        return JsonResponse({"status": "success"})
