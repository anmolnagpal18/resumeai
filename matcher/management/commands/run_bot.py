from django.core.management.base import BaseCommand
from matcher.bot import run_bot

class Command(BaseCommand):
    help = 'Runs the Telegram Bot for Resume Matching'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting Telegram Bot...'))
        run_bot()
