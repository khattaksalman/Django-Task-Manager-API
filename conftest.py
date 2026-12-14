import pytest
from config.tasks.models import Task
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()

from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def user_a(db):
    return User.objects.create_user(
        username='user_a',
        email='usera@example.com',
        password='TestPassword123!'
    )

@pytest.fixture
def user_b(db):
    return User.objects.create_user(
        username='user_b',
        email='userb@example.com',
        password='TestPassword123!'
    )

@pytest.fixture
def auth_client_a(user_a):
    client = APIClient()
    client.force_authenticate(user=user_a)
    return client


@pytest.fixture
def auth_client_b(user_b):
    client = APIClient()
    client.force_authenticate(user=user_b)
    return client

@pytest.fixture
def task_factory():
    def create_task(owner, **kwargs):
        return Task.objects.create(
            owner=owner,
            title=kwargs.pop('title', 'Test Task'),
            **kwargs
        )

    return create_task