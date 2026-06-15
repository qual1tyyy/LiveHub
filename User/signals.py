from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.db import transaction
from .models import LiveHubUser, PlayerProfile

@receiver(post_save, sender=LiveHubUser)
def handle_user_post_save(sender, instance, created, **kwargs):
    if created:
        def _after_commit_welcome_email():
            subject = "Добро пожаловать в LiveHub!"
            message = f"""
            Привет, {instance.username}!
            Вы успешно зарегистрировались на платформе LiveHub.
            Сейчас ваш профиль активен в режиме Зрителя. 
            Вы можете повысить свой статус до Игрока в любой момент на главной странице сайта!
            """
            try:
                send_mail(subject, message, None, [instance.email])
            except:
                pass
        transaction.on_commit(_after_commit_welcome_email)

    if instance.role == 'player':
        PlayerProfile.objects.get_or_create(user=instance)