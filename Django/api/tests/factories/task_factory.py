from django.utils import timezone
import factory
from factory.django import DjangoModelFactory
import factory.fuzzy

from Django.api.tests.factories.project_factory import ProjectFactory
from api.tests.factories.user_factory import UserFactory
from task.models import Task

class TaskFactory(DjangoModelFactory):
    class Meta:
        model = Task
        skip_postgeneration_save=True

    status = factory.fuzzy.FuzzyChoice(Task.STATUS_TASK, getter=lambda o: o[0])
    created_by = factory.SubFactory(UserFactory)
    project = factory.SubFactory(ProjectFactory)
    name = factory.Sequence(lambda n: f"user{n}")
    description = factory.LazyAttribute(lambda o: f"description-{o.name}")
    deadline = factory.LazyFunction(timezone.now)
    created_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)


    @factory.postgeneration
    def performers(self, create, extracted, **kwargs):
        if not create or not extracted:
            return

        self.performers.add(*extracted)