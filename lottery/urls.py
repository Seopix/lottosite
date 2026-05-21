from django.urls import path

from . import views

app_name = 'lottery'

urlpatterns = [
    path('', views.index, name='index'),
    path('buy/', views.buy_ticket, name='buy_ticket'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('round/<int:round_id>/draw/', views.draw_round, name='draw_round'),
    path('manager/sales/', views.sales_history, name='sales_history'),
    path('manager/winners/', views.winning_history, name='winning_history'),
]
