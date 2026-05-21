from django.contrib.auth.models import User
from django.db import models


class LottoRound(models.Model):
    round_number = models.IntegerField(unique=True)
    draw_date = models.DateField()
    winning_numbers = models.CharField(max_length=50, blank=True)
    bonus_number = models.IntegerField(null=True, blank=True)
    is_drawn = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.round_number}회차"


class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    round = models.ForeignKey(LottoRound, on_delete=models.CASCADE)
    numbers = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.round.round_number}회차"
