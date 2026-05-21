from django.contrib import admin

from .models import LottoRound, Ticket


@admin.register(LottoRound)
class LottoRoundAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'draw_date', 'winning_numbers', 'bonus_number', 'is_drawn')
    list_filter = ('is_drawn',)
    search_fields = ('round_number',)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'round', 'numbers', 'created_at')
    list_filter = ('round', 'created_at')
    search_fields = ('user__username', 'numbers')
