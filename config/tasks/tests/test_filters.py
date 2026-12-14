import pytest
from config.tasks.models import Task


@pytest.mark.django_db
def test_filter_tasks_by_status(auth_client_a, user_a, task_factory):
    task_factory(owner=user_a, title='Task 1', status='todo')
    task_factory(owner=user_a, title='Task 2', status='done')
    task_factory(owner=user_a, title='Task 3', status='done')

    response = auth_client_a.get('/api/tasks/?status=done')

    assert response.status_code == 200
    assert response.data['count'] == 2

    for task in response.data['results']:
        assert task['status'] == 'done'

@pytest.mark.django_db
def test_filter_tasks_by_priority(auth_client_a, user_a, task_factory):
    task_factory(owner=user_a, title='Task 1', priority='low')
    task_factory(owner=user_a, title='Task 2', priority='high')
    task_factory(owner=user_a, title='Task 3', priority='high')

    response = auth_client_a.get('/api/tasks/?priority=high')

    assert response.status_code == 200
    assert response.data['count'] == 2

    for task in response.data['results']:
        assert task['priority'] == 'high'


from datetime import date, timedelta


@pytest.mark.django_db
def test_filter_tasks_by_due_before(auth_client_a, user_a, task_factory):
    today = date.today()

    task_factory(
        owner=user_a,
        title='Old Task',
        due_date=today - timedelta(days=5)
    )
    task_factory(
        owner=user_a,
        title='Future Task',
        due_date=today + timedelta(days=5)
    )

    response = auth_client_a.get(
        f'/api/tasks/?due_before={today.isoformat()}'
    )

    assert response.status_code == 200
    assert response.data['count'] == 1
    assert response.data['results'][0]['title'] == 'Old Task'


@pytest.mark.django_db
def test_filter_tasks_by_due_after(auth_client_a, user_a, task_factory):
    today = date.today()

    task_factory(
        owner=user_a,
        title='Old Task',
        due_date=today - timedelta(days=5)
    )
    task_factory(
        owner=user_a,
        title='Future Task',
        due_date=today + timedelta(days=5)
    )

    response = auth_client_a.get(
        f'/api/tasks/?due_after={today.isoformat()}'
    )

    assert response.status_code == 200
    assert response.data['count'] == 1
    assert response.data['results'][0]['title'] == 'Future Task'


@pytest.mark.django_db
def test_filter_overdue_tasks(auth_client_a, user_a, task_factory):
    yesterday = date.today() - timedelta(days=1)

    task_factory(
        owner=user_a,
        title='Overdue Task',
        due_date=yesterday,
        status='todo'
    )

    task_factory(
        owner=user_a,
        title='Completed Task',
        due_date=yesterday,
        status='done'
    )

    task_factory(
        owner=user_a,
        title='Future Task',
        due_date=date.today() + timedelta(days=5),
        status='todo'
    )

    response = auth_client_a.get('/api/tasks/?overdue=true')

    assert response.status_code == 200
    assert response.data['count'] == 1
    assert response.data['results'][0]['title'] == 'Overdue Task'


@pytest.mark.django_db
def test_search_tasks_by_title(auth_client_a, user_a, task_factory):
    task_factory(owner=user_a, title='Learn Python')
    task_factory(owner=user_a, title='Study Django')
    task_factory(owner=user_a, title='Practice Java')

    response = auth_client_a.get('/api/tasks/?search=Python')

    assert response.status_code == 200
    assert response.data['count'] == 1
    assert response.data['results'][0]['title'] == 'Learn Python'


@pytest.mark.django_db
def test_search_tasks_by_description(auth_client_a, user_a, task_factory):
    task_factory(
        owner=user_a,
        title='Task One',
        description='Learn Django REST Framework'
    )

    task_factory(
        owner=user_a,
        title='Task Two',
        description='Practice Python'
    )

    response = auth_client_a.get('/api/tasks/?search=Framework')

    assert response.status_code == 200
    assert response.data['count'] == 1
    assert response.data['results'][0]['title'] == 'Task One'


@pytest.mark.django_db
def test_order_tasks_by_due_date(auth_client_a, user_a, task_factory):
    today = date.today()

    task_factory(
        owner=user_a,
        title='Later Task',
        due_date=today + timedelta(days=10)
    )

    task_factory(
        owner=user_a,
        title='Earlier Task',
        due_date=today + timedelta(days=2)
    )

    response = auth_client_a.get('/api/tasks/?ordering=due_date')

    assert response.status_code == 200

    results = response.data['results']

    assert results[0]['title'] == 'Earlier Task'
    assert results[1]['title'] == 'Later Task'


@pytest.mark.django_db
def test_order_tasks_by_due_date_descending(
    auth_client_a, user_a, task_factory
):
    today = date.today()

    task_factory(
        owner=user_a,
        title='Earlier Task',
        due_date=today + timedelta(days=2)
    )

    task_factory(
        owner=user_a,
        title='Later Task',
        due_date=today + timedelta(days=10)
    )

    response = auth_client_a.get('/api/tasks/?ordering=-due_date')

    assert response.status_code == 200

    results = response.data['results']

    assert results[0]['title'] == 'Later Task'
    assert results[1]['title'] == 'Earlier Task'

@pytest.mark.django_db
def test_filter_tasks_by_status_and_priority(
    auth_client_a, user_a, task_factory
):
    task_factory(owner=user_a, title='Task 1', status='todo', priority='high')
    task_factory(owner=user_a, title='Task 2', status='todo', priority='low')
    task_factory(owner=user_a, title='Task 3', status='done', priority='high')

    response = auth_client_a.get(
        '/api/tasks/?status=todo&priority=high'
    )

    assert response.status_code == 200
    assert response.data['count'] == 1

    task = response.data['results'][0]
    assert task['status'] == 'todo'
    assert task['priority'] == 'high'