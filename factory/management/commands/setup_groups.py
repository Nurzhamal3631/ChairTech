from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group


GROUPS = [
    'Admin',
    'Директор',
    'Менеджер по закупкам',
    'Менеджер по продажам',
    'Технолог',
    'Бухгалтер',
    'Складской работник',
    'Клиент',
]


class Command(BaseCommand):
    help = 'Create all required Django Groups and a default admin user'

    def handle(self, *args, **options):
        # 1. Create groups
        for group_name in GROUPS:
            group, created = Group.objects.get_or_create(name=group_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✅ Группа создана: {group_name}'))
            else:
                self.stdout.write(f'  — Группа уже существует: {group_name}')

        # 2. Create superuser 'admin' if it doesn't exist
        if not User.objects.filter(username='admin').exists():
            user = User.objects.create_superuser(
                username='admin',
                password='admin123',
                email='admin@chairtech.local',
            )
            self.stdout.write(self.style.SUCCESS(
                f'  ✅ Суперпользователь создан: admin / admin123'
            ))
        else:
            self.stdout.write('  — Пользователь admin уже существует')

        self.stdout.write(self.style.SUCCESS('\nГотово! Группы и пользователь настроены.'))
