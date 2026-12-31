import io
import tempfile
from urllib.parse import parse_qs, urlparse

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .forms import ReceitaForm
from .models import (
    Avaliacao,
    Categoria,
    Favorito,
    HistoricoVisualizacao,
    Receita,
    ReceitaPreparada,
    SugestaoReceita,
)
from .views import _separar_ingredientes


class HomeRouteTests(TestCase):
    def test_home_is_available_at_root_url(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'pages/home.html')

    def test_home_account_controls_follow_authentication_state(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Logar')
        self.assertContains(response, 'Cadastrar')

        user = get_user_model().objects.create_user(
            username='receita_teste',
            password='senha-segura-123',
        )
        self.client.force_login(user)
        response = self.client.get(reverse('home'))

        self.assertContains(response, 'Olá, receita_teste')
        self.assertContains(response, reverse('perfil'))
        self.assertContains(response, reverse('logout'))
        self.assertNotContains(response, 'Cadastrar')


class SepararIngredientesTests(TestCase):
    def test_splits_ingredients_by_commas_and_line_breaks(self):
        ingredientes = 'Farinha\r\nÁgua, sal\n\nFermento'

        self.assertEqual(
            _separar_ingredientes(ingredientes),
            ['Farinha', 'Água', 'sal', 'Fermento'],
        )


class AdicionarReceitaImagemTests(TestCase):
    def test_category_is_required_and_sem_categoria_is_not_selectable(self):
        form = ReceitaForm()

        self.assertTrue(form.fields['categoria'].required)
        category_names = set(form.fields['categoria'].queryset.values_list('nome', flat=True))
        self.assertNotIn('Sem Categoria', category_names)

    def test_legacy_remote_image_url_is_preserved(self):
        url = 'https://example.com/receita.png'
        receita = Receita(imagem=url)

        self.assertEqual(receita.imagem_url, url)

    def test_missing_local_image_uses_placeholder_instead_of_raising(self):
        receita = Receita(
            nome='Receita sem arquivo',
            ingredientes='Farinha',
            modo_preparo='Misture',
            imagem='ADICIONAR',
        )
        receita.save()

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/static/receitas/sem-imagem.svg')

    def test_upload_uses_recipe_id_in_filename(self):
        user = get_user_model().objects.create_user(username='teste', password='senha')
        self.client.force_login(user)
        categoria = Categoria.objects.get(nome='Pão')

        imagem_buffer = io.BytesIO()
        Image.new('RGB', (1, 1), color='red').save(imagem_buffer, format='JPEG')
        imagem = SimpleUploadedFile(
            'prato.jfif',
            imagem_buffer.getvalue(),
            content_type='image/jpeg',
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse('adicionar_receita'),
                    {
                        'nome': 'Receita de teste',
                        'categoria': categoria.pk,
                        'ingredientes': 'Farinha',
                        'modo_preparo': 'Misture',
                        'tempo_preparo': '35 minutos',
                        'rendimento': '8 porções',
                        'dificuldade': 'facil',
                        'nome_pessoa': 'Pessoa teste',
                        'email': 'teste@example.com',
                        'imagem': imagem,
                    },
                )

                self.assertRedirects(response, reverse('adicionar_receita'))
                receita = Receita.objects.get(nome='Receita de teste')
                self.assertEqual(receita.categoria, categoria)
                self.assertEqual(receita.tempo_preparo, '35 minutos')
                self.assertEqual(receita.rendimento, '8 porções')
                self.assertEqual(receita.get_dificuldade_display(), 'Fácil')
                self.assertEqual(
                    receita.imagem.name,
                    f'receitas/receita{receita.pk}.jfif',
                )
                self.assertEqual(
                    receita.imagem_url,
                    f'/media/receitas/receita{receita.pk}.jfif',
                )
                self.assertTrue(receita.imagem.storage.exists(receita.imagem.name))


class RecipeInteractionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='cozinheiro',
            password='senha-segura-123',
        )
        self.receita = Receita.objects.create(
            nome='Bolo de teste',
            ingredientes='Farinha',
            modo_preparo='Misture',
            imagem='https://example.com/bolo.jpg',
        )

    def test_recipe_shares_absolute_link_on_whatsapp(self):
        response = self.client.get(reverse('exibir_receita', args=[self.receita.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertIn('https://wa.me/?text=', response.context['link_whatsapp'])
        self.assertIn(
            f'http://testserver{reverse("exibir_receita", args=[self.receita.pk])}',
            parse_qs(urlparse(response.context['link_whatsapp']).query)['text'][0],
        )

    def test_recipe_displays_additional_information(self):
        categoria = Categoria.objects.create(nome='Sobremesa')
        self.receita.categoria = categoria
        self.receita.tempo_preparo = '40 minutos'
        self.receita.rendimento = '6 porções'
        self.receita.dificuldade = 'media'
        self.receita.save()

        response = self.client.get(reverse('exibir_receita', args=[self.receita.pk]))

        self.assertContains(response, '40 minutos')
        self.assertContains(response, '6 porções')
        self.assertContains(response, 'Média')
        self.assertContains(response, 'Sobremesa')

    def test_favorite_requires_login_and_can_be_toggled(self):
        favorite_url = reverse('alternar_favorito', args=[self.receita.pk])
        response = self.client.post(favorite_url)
        self.assertRedirects(response, f'{reverse("login")}?next={favorite_url}')

        self.client.force_login(self.user)
        response = self.client.post(favorite_url)
        self.assertRedirects(response, reverse('exibir_receita', args=[self.receita.pk]))
        self.assertTrue(Favorito.objects.filter(usuario=self.user, receita=self.receita).exists())
        profile = self.client.get(reverse('perfil'))
        self.assertContains(profile, self.receita.nome)

        self.client.post(favorite_url)
        self.assertFalse(Favorito.objects.filter(usuario=self.user, receita=self.receita).exists())

    def test_logged_in_user_can_rate_and_update_their_comment(self):
        self.client.force_login(self.user)
        review_url = reverse('avaliar_receita', args=[self.receita.pk])

        self.client.post(review_url, {'nota': '5', 'comentario': 'Ficou ótimo!'})
        self.client.post(review_url, {'nota': '4', 'comentario': 'Ficou muito bom.'})

        self.assertEqual(Avaliacao.objects.filter(usuario=self.user, receita=self.receita).count(), 1)
        avaliacao = Avaliacao.objects.get(usuario=self.user, receita=self.receita)
        self.assertEqual(avaliacao.nota, 4)
        self.assertEqual(avaliacao.comentario, 'Ficou muito bom.')

    def test_invalid_rating_does_not_create_review(self):
        self.client.force_login(self.user)

        self.client.post(
            reverse('avaliar_receita', args=[self.receita.pk]),
            {'nota': '6', 'comentario': 'Nota inválida'},
        )

        self.assertFalse(Avaliacao.objects.filter(usuario=self.user, receita=self.receita).exists())

    def test_prepared_mark_and_view_history_are_recorded(self):
        self.client.force_login(self.user)
        detail_url = reverse('exibir_receita', args=[self.receita.pk])

        self.client.get(detail_url)
        self.client.post(reverse('alternar_preparada', args=[self.receita.pk]))

        self.assertTrue(ReceitaPreparada.objects.filter(
            usuario=self.user,
            receita=self.receita,
        ).exists())
        self.assertTrue(HistoricoVisualizacao.objects.filter(
            usuario=self.user,
            receita=self.receita,
        ).exists())

        profile = self.client.get(reverse('perfil'))
        self.assertContains(profile, self.receita.nome)

    def test_community_suggestion_can_be_posted(self):
        self.client.force_login(self.user)
        self.client.post(
            reverse('sugerir_melhoria_receita', args=[self.receita.pk]),
            {'texto': 'Sugiro reduzir o tempo de forno.'},
        )

        sugestao = SugestaoReceita.objects.get(
            usuario=self.user,
            receita=self.receita,
        )
        self.assertEqual(sugestao.texto, 'Sugiro reduzir o tempo de forno.')

    def test_print_route_and_economic_category(self):
        print_url = reverse('imprimir_receita', args=[self.receita.pk])
        response = self.client.get(print_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'receita_print.html')
        self.assertContains(response, self.receita.nome)

        self.receita.economica = True
        self.receita.save()
        economic_response = self.client.get(reverse('receitas_economicas'))
        self.assertContains(economic_response, self.receita.nome)

    def test_homepage_shows_recent_and_popular_lists(self):
        Favorito.objects.create(usuario=self.user, receita=self.receita)

        response = self.client.get(reverse('home'))

        self.assertEqual(list(response.context['receitas_recentes']), [self.receita])
        self.assertEqual(list(response.context['receitas_populares']), [self.receita])
