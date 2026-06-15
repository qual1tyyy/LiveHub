from django.db import models

class Tournament(models.Model):
    external_id = models.IntegerField(
        unique=True,
        verbose_name="ID PandaScore"
    )

    name = models.CharField(
        max_length=255
    )

    slug = models.SlugField(
        max_length=255,
        blank=True
    )

    game = models.CharField(
        max_length=50,
        default="csgo"
    )

    tier = models.CharField(
        max_length=100,
        blank=True
    )

    prize_pool = models.CharField(
        max_length=255,
        blank=True
    )

    start_date = models.DateTimeField(
        null=True,
        blank=True
    )

    end_date = models.DateTimeField(
        null=True,
        blank=True
    )

    image_url = models.URLField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name

class Team(models.Model):
    external_id = models.IntegerField(
        unique=True
    )

    name = models.CharField(
        max_length=255
    )

    acronym = models.CharField(
        max_length=20,
        blank=True
    )

    image_url = models.URLField(
        blank=True
    )

    location = models.CharField(
        max_length=100,
        blank=True
    )

    current_rank = models.IntegerField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name

class Match(models.Model):

    STATUS_CHOICES = [
        ("not_started", "Не начался"),
        ("running", "Идет"),
        ("finished", "Завершен"),
        ("cancelled", "Отменен"),
    ]

    external_id = models.IntegerField(
        unique=True
    )

    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        related_name="matches"
    )

    team_1 = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        related_name="team_1_matches"
    )

    team_2 = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        related_name="team_2_matches"
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="not_started"
    )

    score_1 = models.IntegerField(
        default=0
    )

    score_2 = models.IntegerField(
        default=0
    )

    winner = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="won_matches"
    )

    best_of = models.IntegerField(
        default=3
    )

    starts_at = models.DateTimeField(
        null=True,
        blank=True
    )

    finished_at = models.DateTimeField(
        null=True,
        blank=True
    )

    stream_url = models.URLField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.team_1} vs {self.team_2}"