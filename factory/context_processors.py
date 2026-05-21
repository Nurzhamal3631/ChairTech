from .models import Budget

def custom_context(request):
    if request.user.is_authenticated:
        budget = Budget.get_solo()
        groups = request.user.groups.values_list('name', flat=True)
        return {
            'budget_balance': budget.amount,
            'is_admin': request.user.is_superuser or 'Admin' in groups,
            'is_director': 'Директор' in groups,
            'is_buyer': 'Менеджер по закупкам' in groups,
            'is_seller': 'Менеджер по продажам' in groups,
            'is_technologist': 'Технолог' in groups,
            'is_accountant': 'Бухгалтер' in groups,
            'is_warehouse': 'Складской работник' in groups,
            'is_client': 'Клиент' in groups,
        }
    return {}
