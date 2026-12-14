import pytest


@pytest.mark.django_db
def test_stats_returns_correct_total(auth_client_a, user_a, task_factory):
    task_factory(owner=user_a, title='Task 1')
    task_factory(owner=user_a, title='Task 2')
    task_factory(owner=user_a, title='Task 3')

    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200
    assert response.data['total'] == 3


@pytest.mark.django_db
def test_stats_returns_correct_status_counts(
    auth_client_a, user_a, task_factory
):
    task_factory(owner=user_a, status='todo')
    task_factory(owner=user_a, status='todo')
    task_factory(owner=user_a, status='in_progress')
    task_factory(owner=user_a, status='done')

    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200

    assert response.data['by_status'] == {
        'todo': 2,
        'in_progress': 1,
        'done': 1,
    }

@pytest.mark.django_db
def test_stats_returns_correct_priority_counts(
    auth_client_a, user_a, task_factory
):
    task_factory(owner=user_a, priority='low')
    task_factory(owner=user_a, priority='medium')
    task_factory(owner=user_a, priority='medium')
    task_factory(owner=user_a, priority='high')
    task_factory(owner=user_a, priority='high')
    task_factory(owner=user_a, priority='high')

    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200

    assert response.data['by_priority'] == {
        'low': 1,
        'medium': 2,
        'high': 3,
    }


from datetime import date, timedelta


@pytest.mark.django_db
def test_stats_returns_correct_overdue_count(
    auth_client_a, user_a, task_factory
):
    yesterday = date.today() - timedelta(days=1)

    task_factory(
        owner=user_a,
        due_date=yesterday,
        status='todo'
    )

    task_factory(
        owner=user_a,
        due_date=yesterday,
        status='in_progress'
    )

    task_factory(
        owner=user_a,
        due_date=yesterday,
        status='done'
    )

    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200
    assert response.data['overdue'] == 2


@pytest.mark.django_db
def test_stats_returns_correct_due_today_count(
    auth_client_a, user_a, task_factory
):
    today = date.today()

    task_factory(
        owner=user_a,
        due_date=today,
        status='todo'
    )

    task_factory(
        owner=user_a,
        due_date=today,
        status='in_progress'
    )

    task_factory(
        owner=user_a,
        due_date=today + timedelta(days=2)
    )

    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200
    assert response.data['due_today'] == 2


@pytest.mark.django_db
def test_stats_returns_correct_completion_rate(
    auth_client_a, user_a, task_factory
):
    task_factory(owner=user_a, status='done')
    task_factory(owner=user_a, status='done')
    task_factory(owner=user_a, status='todo')
    task_factory(owner=user_a, status='todo')

    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200
    assert response.data['completion_rate'] == 50.0


@pytest.mark.django_db
def test_stats_returns_zero_for_user_without_tasks(auth_client_a):
    response = auth_client_a.get('/api/tasks/stats/')

    assert response.status_code == 200
    assert response.data['total'] == 0
    assert response.data['completion_rate'] == 0


@pytest.mark.django_db
def test_stats_are_separate_for_each_user(
    auth_client_a, auth_client_b, user_a, user_b, task_factory
):
    task_factory(owner=user_a, status='todo')
    task_factory(owner=user_a, status='done')

    task_factory(owner=user_b, status='todo')

    response_a = auth_client_a.get('/api/tasks/stats/')
    response_b = auth_client_b.get('/api/tasks/stats/')

    assert response_a.data['total'] == 2
    assert response_b.data['total'] == 1

    assert response_a.data['by_status']['done'] == 1
    assert response_b.data['by_status']['done'] == 0


@pytest.mark.django_db
def test_unauthenticated_user_cannot_access_stats(api_client):
    response = api_client.get('/api/tasks/stats/')

    assert response.status_code == 401