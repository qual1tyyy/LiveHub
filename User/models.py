from django.db import models
from django.contrib.auth.models import AbstractUser
import random
from django.utils import timezone
from datetime import timedelta

class LiveHubUser(AbstractUser):

    email = models.EmailField( 
        blank=False, 
        null=False, 
        verbose_name="Электронная почта"
    )
    photo = models.ImageField(
        blank=True,
        null=True,
        help_text="Аватар профиля (рекомендуемый размер 400x400)",
        upload_to='user_photos/'
    )
    USER_ROLES = (
        ('owner', "Владелец"),
        ('player', "Игрок"),
        ('viewer', "Зритель"),
    )
    role = models.CharField(max_length=20, choices=USER_ROLES, default='viewer')
    phone_number = models.CharField(max_length=32, blank=True, null=True)

    def is_owner(self):
        return self.role == "owner"

    def is_player(self):
        return self.role == "player"

    def is_viewer(self):
        return self.role == "viewer"
        
    def __str__(self):
        return self.username


class PlayerProfile(models.Model):
    user = models.OneToOneField(LiveHubUser, on_delete=models.CASCADE, related_name='player_profile')
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    total_wins = models.IntegerField(default=0)
    
    def __str__(self):
        return f"Игрок: {self.user.username} | Баланс: {self.balance}"


class ActivationCode(models.Model):
    user = models.ForeignKey(LiveHubUser, on_delete=models.CASCADE, related_name='activation_codes')
    code = models.CharField(max_length=4)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    attemps = models.PositiveBigIntegerField(default=0)

    @classmethod
    def random_code(cls):
        raw_code = str(random.randint(1000, 9999))
        return raw_code
    
    @classmethod
    def create_for_user(cls, user, lifetime_minutes=15):
        raw_code = cls.random_code()
        obj = cls.objects.create(
            user=user,
            code=raw_code,
            expires_at=timezone.now() + timedelta(minutes=lifetime_minutes)
        )
        return obj, raw_code

    def check_code(self, input_code, max_attemps=5):
        if self.used:
            return False, 'Код использован'

        if timezone.now() > self.expires_at:
            return False, 'Время истекло'
        
        if self.attemps >= max_attemps:
            return False, 'Количество попыток превышает норму'

        if self.code == input_code:
            self.used = True
            self.save() 
            return True, None

        self.attemps += 1
        self.save()
        return False, 'Неверный код'