from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class ProfilePageTests(TestCase):
    def test_profile_requires_login(self):
        response = self.client.get(reverse('perfil'))

        self.assertRedirects(response, reverse('login'))

    def test_logged_in_user_sees_favorite_recipes_section(self):
        user = get_user_model().objects.create_user(
            username='perfil_teste',
            password='senha-segura-123',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('perfil'))

        self.assertContains(response, 'Olá, perfil_teste')
        self.assertContains(response, 'Minhas receitas favoritas')
