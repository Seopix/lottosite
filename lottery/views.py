import random

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import LottoRound, Ticket


def index(request):
    latest_round = LottoRound.objects.order_by('-round_number').first()
    return render(request, 'lottery/index.html', {
        'latest_round': latest_round,
    })


@login_required
def buy_ticket(request):
    latest_round = LottoRound.objects.order_by('-round_number').first()

    if latest_round is None:
        return render(request, 'lottery/buy_ticket.html', {
            'latest_round': None,
            'error': '등록된 회차가 없습니다.',
        })

    if request.method == 'POST':
        mode = request.POST.get('mode')

        if mode == 'auto':
            numbers = sorted(random.sample(range(1, 46), 6))
        else:
            numbers, error = parse_manual_numbers(request.POST)
            if error:
                return render(request, 'lottery/buy_ticket.html', {
                    'latest_round': latest_round,
                    'error': error,
                })

        Ticket.objects.create(
            user=request.user,
            round=latest_round,
            numbers=','.join(map(str, numbers)),
        )

        return redirect('lottery:my_tickets')

    return render(request, 'lottery/buy_ticket.html', {
        'latest_round': latest_round,
    })


@login_required
def my_tickets(request):
    tickets = (
        Ticket.objects
        .filter(user=request.user)
        .select_related('round', 'user')
        .order_by('-created_at')
    )
    ticket_results = build_ticket_results(tickets)

    return render(request, 'lottery/my_tickets.html', {
        'ticket_results': ticket_results,
    })


@staff_member_required
def draw_round(request, round_id):
    lotto_round = get_object_or_404(LottoRound, id=round_id)

    if request.method == 'POST':
        numbers = random.sample(range(1, 46), 7)
        winning_numbers = sorted(numbers[:6])
        bonus_number = numbers[6]

        lotto_round.winning_numbers = ','.join(map(str, winning_numbers))
        lotto_round.bonus_number = bonus_number
        lotto_round.is_drawn = True
        lotto_round.save()

    return redirect('lottery:index')


@staff_member_required
def sales_history(request):
    tickets = (
        Ticket.objects
        .select_related('user', 'round')
        .order_by('-created_at')
    )
    return render(request, 'lottery/sales_history.html', {
        'tickets': tickets,
    })


@staff_member_required
def winning_history(request):
    tickets = (
        Ticket.objects
        .select_related('user', 'round')
        .filter(round__is_drawn=True)
        .order_by('-round__round_number', '-created_at')
    )
    ticket_results = build_ticket_results(tickets)

    return render(request, 'lottery/winning_history.html', {
        'ticket_results': ticket_results,
    })


def parse_manual_numbers(post_data):
    numbers = []

    for index in range(1, 7):
        raw_value = post_data.get(f'number{index}', '').strip()

        if not raw_value:
            return None, '번호 6개를 모두 입력하세요.'

        try:
            number = int(raw_value)
        except ValueError:
            return None, '번호는 숫자로 입력하세요.'

        if number < 1 or number > 45:
            return None, '번호는 1부터 45 사이여야 합니다.'

        numbers.append(number)

    if len(set(numbers)) != 6:
        return None, '중복되지 않는 번호 6개를 입력하세요.'

    return sorted(numbers), None


def build_ticket_results(tickets):
    results = []

    for ticket in tickets:
        rank = '추첨 전'

        if ticket.round.is_drawn:
            rank = check_rank(
                ticket.numbers,
                ticket.round.winning_numbers,
                ticket.round.bonus_number,
            )

        results.append({
            'ticket': ticket,
            'rank': rank,
        })

    return results


def check_rank(ticket_numbers, winning_numbers, bonus_number):
    if not winning_numbers or bonus_number is None:
        return '추첨 전'

    ticket_set = set(map(int, ticket_numbers.split(',')))
    winning_set = set(map(int, winning_numbers.split(',')))

    match_count = len(ticket_set & winning_set)
    has_bonus = bonus_number in ticket_set

    if match_count == 6:
        return '1등'
    if match_count == 5 and has_bonus:
        return '2등'
    if match_count == 5:
        return '3등'
    if match_count == 4:
        return '4등'
    if match_count == 3:
        return '5등'
    return '낙첨'
