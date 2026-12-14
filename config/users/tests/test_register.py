import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
def test_user_can_register(api_client):
    response = api_client.post('/api/auth/register/', {
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'StrongPass123!',
        'password2': 'StrongPass123!',
    })

    assert response.status_code == status.HTTP_201_CREATED

    user = User.objects.get(username='newuser')

    assert user.email == 'newuser@example.com'
    assert user.check_password('StrongPass123!')


@pytest.mark.django_db
def test_registration_rejects_password_mismatch(api_client):
    response = api_client.post('/api/auth/register/', {
        'username': 'mismatchuser',
        'email': 'mismatch@example.com',
        'password': 'StrongPass123!',
        'password2': 'DifferentPass123!',
    })

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(username='mismatchuser').exists()


@pytest.mark.django_db
def test_registration_rejects_duplicate_email(api_client):
    User.objects.create_user(
        username='existinguser',
        email='same@example.com',
        password='StrongPass123!'
    )

    response = api_client.post('/api/auth/register/', {
        'username': 'newuser2',
        'email': 'SAME@example.com',
        'password': 'StrongPass123!',
        'password2': 'StrongPass123!',
    })

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(username='newuser2').exists()


@pytest.mark.django_db
def test_registration_rejects_weak_password(api_client):
    response = api_client.post('/api/auth/register/', {
        'username': 'weakuser',
        'email': 'weak@example.com',
        'password': '123',
        'password2': '123',
    })

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(username='weakuser').exists()


@pytest.mark.django_db
def test_user_can_login(api_client):
    User.objects.create_user(
        username='loginuser',
        email='login@example.com',
        password='StrongPass123!'
    )

    response = api_client.post('/api/auth/login/', {
        'username': 'loginuser',
        'password': 'StrongPass123!',
    })

    assert response.status_code == status.HTTP_200_OK
    assert 'access' in response.data
    assert 'refresh' in response.data
@pytest.mark.django_db
def test_user_cannot_login_with_wrong_password(api_client):
    User.objects.create_user(
        username='wrongpassuser',
        email='wrongpass@example.com',
        password='StrongPass123!'
    )

    response = api_client.post('/api/auth/login/', {
        'username': 'wrongpassuser',
        'password': 'WrongPassword123!',
    })

    assert response.status_code == status.HTTP_401_UNAUTHORIZED

@pytest.mark.django_db
def test_unauthenticated_user_cannot_access_me(api_client):
    response = api_client.get('/api/auth/me/')

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_authenticated_user_can_access_me(api_client):
    user = User.objects.create_user(
        username='profileuser',
        email='profile@example.com',
        password='StrongPass123!'
    )

    api_client.force_authenticate(user=user)

    response = api_client.get('/api/auth/me/')

    assert response.status_code == status.HTTP_200_OK
    assert response.data['username'] == 'profileuser'
    assert response.data['email'] == 'profile@example.com'