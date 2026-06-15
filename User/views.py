from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail  
from django.conf import settings        

from .models import LiveHubUser, ActivationCode
from .forms import SignUpForm, SignInForm, ActivationCodeForm

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})


def signin(request):
    if request.method == 'POST':
        form = SignInForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            user = authenticate(request, username=username, password=password)
            if not user:
                error_message = 'Неверный логин или пароль'
                return render(request, 'signin.html', {'form': form, 'error_message': error_message})
            
            login(request, user)
            return redirect('home')
    else:
        form = SignInForm()
    return render(request, 'signin.html', {'form': form})


@login_required
def signout(request):
    logout(request)
    return redirect('signin')


@login_required
def send_verification_code(request):

    user = request.user
    if not user.email:
        messages.error(request, 'В вашем профиле не указан Email. Некуда отправить код.')
        return redirect('home')

    code_object, raw_code = ActivationCode.create_for_user(user=user)

    print(f"--- СГЕНЕРИРОВАН КОД ВЕРИФИКАЦИИ ДЛЯ {user.username}: {raw_code} ---")
    
    subject = "Код подтверждения статуса Игрока | LiveHub"
    message = f"Привет, {user.username}!\n\nВаш проверочный код для активации статуса Игрока: {raw_code}\nКод действует 15 минут."
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        messages.success(request, f'Код подтверждения успешно отправлен на вашу почту {user.email}!')
    except Exception as e:

        print(f"Ошибка отправки почты через SMTP: {e}")
        messages.warning(request, 'Код создан, но сервер почты выдал ошибку. Возьмите код из консоли терминала!')

    return redirect('verify_code')


@login_required
def verify_code(request):
    """
    Проверяет введенный пользователем код. 
    В случае успеха меняет роль на 'player'.
    """
    if request.method == 'POST':
        form = ActivationCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data.get('code', '').strip()
            
            activation = ActivationCode.objects.filter(
                user=request.user, 
                used=False
            ).order_by('-created_at').first()
            
            if activation:
                is_valid, error_message = activation.check_code(code)
                
                if is_valid:

                    user = request.user
                    user.role = 'player'
                    user.save()  
                    
                    messages.success(request, 'Поздравляем! Ваш статус успешно изменен на "Игрок".')
                    return redirect('home')
                else:
                    form.add_error('code', error_message)
            else:
                form.add_error('code', 'Активных кодов не найдено. Запросите код заново.')
    else:
        form = ActivationCodeForm()
        
    return render(request, 'verify_code.html', {'form': form})