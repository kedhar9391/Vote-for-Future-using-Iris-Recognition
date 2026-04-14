import json
from django.core.management.base import BaseCommand
from users.models import Statecity,State, City

# class Command(BaseCommand):
#     help = 'Load states and cities from JSON file'

    # def handle(self, *args, **options):
with open('state-city.json') as f:
    data = json.load(f)
    # for state, cities in data.items():
    #     for city in cities:
    #         Statecity.objects.create(state=state, city=city)
    for state_name, cities in data.items():
        state = State.objects.create(name=state_name)
        for city_name in cities:
            City.objects.create(name=city_name, state=state)
