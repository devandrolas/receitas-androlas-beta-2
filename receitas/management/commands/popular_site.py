from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from urllib.parse import quote

from receitas.models import Avaliacao, Categoria, Favorito, Receita, Sugestao


class Command(BaseCommand):
    help = 'Povoa o site com usuarios demonstrativos, avaliacoes, favoritos e sugestoes.'

    def handle(self, *args, **options):
        usuarios = [
            ('ana.costa', 'ana.costa@example.com', 'Ana'),
            ('bruno.santos', 'bruno.santos@example.com', 'Bruno'),
            ('camila.lima', 'camila.lima@example.com', 'Camila'),
            ('diego.alves', 'diego.alves@example.com', 'Diego'),
            ('luiza.martins', 'luiza.martins@example.com', 'Luiza'),
            ('rafael.oliveira', 'rafael.oliveira@example.com', 'Rafael'),
            ('bia.rocha', 'bia.rocha@example.com', 'Beatriz'),
            ('caio.menezes', 'caio.menezes@example.com', 'Caio'),
            ('gabriela.nunes', 'gabriela.nunes@example.com', 'Gabriela'),
            ('henrique.reis', 'henrique.reis@example.com', 'Henrique'),
            ('lara.freitas', 'lara.freitas@example.com', 'Lara'),
            ('marcos.teixeira', 'marcos.teixeira@example.com', 'Marcos'),
            ('natasha.ramos', 'natasha.ramos@example.com', 'Natasha'),
            ('otavio.castro', 'otavio.castro@example.com', 'Otavio'),
            ('priscila.dias', 'priscila.dias@example.com', 'Priscila'),
            ('thiago.moraes', 'thiago.moraes@example.com', 'Thiago'),
            ('vera.cardoso', 'vera.cardoso@example.com', 'Vera'),
            ('yuri.pinto', 'yuri.pinto@example.com', 'Yuri'),
        ]

        contas = []
        for username, email, nome in usuarios:
            usuario, criado = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'first_name': nome},
            )
            if criado:
                usuario.save()
            contas.append(usuario)

        comentarios = {
            5: [
                'Receita excelente, ficou muito boa e foi simples de preparar.',
                'A textura ficou perfeita. Vou repetir em casa.',
                'Gostei bastante do resultado e das instrucoes claras.',
            ],
            4: [
                'Muito saborosa e bem equilibrada.',
                'A receita ficou bonita e agradou toda a familia.',
                'Preparar foi facil e deu certo na primeira tentativa.',
            ],
            3: [
                'Gostei, mas fiz pequenos ajustes no tempero.',
                'Uma boa receita para variar o cardapio.',
            ],
            2: [
                'A ideia e boa, mas ficou um pouco doce para o meu gosto.',
                'Precisei ajustar o tempo de cozimento.',
            ],
        }

        novas_receitas = [
            ('Quiche de Alho-Poro', 'Massas/salgados', 'receitas/receita26.jpg', '1 hora', '8 fatias', 'media',
             '1 massa de torta pronta\n2 alho-poros em rodelas\n3 ovos\n1 caixa de creme de leite\n100 g de queijo ralado\nSal e noz-moscada',
             'Refogue o alho-poro ate ficar macio.\nMisture ovos, creme de leite, queijo e temperos.\nDespeje sobre a massa e leve ao forno a 180 C por 35 minutos.'),
            ('Torta de Frango', 'Massas/salgados', 'receitas/receita24.webp', '1 hora', '10 fatias', 'media',
             '500 g de peito de frango cozido\n2 xicaras de massa de tomate\n1 massa de torta\n1 lata de milho\nQueijo a gosto\nAzeitonas',
             'Misture o frango desfiado com tomate, milho e azeitonas.\nRecheie a massa, cubra com queijo e asse a 180 C por 40 minutos.'),
            ('Arroz Cremoso', 'Massas/salgados', 'receitas/receita25.jpg', '30 minutos', '6 porcoes', 'facil',
             '2 xicaras de arroz cozido\n1 lata de creme de leite\n100 g de queijo mussarela\n1 cebola picada\nCheiro-verde',
             'Refogue a cebola e misture ao arroz.\nAcrescente creme de leite e mussarela.\nSirva com cheiro-verde.'),
            ('Risoto de Cogumelos', 'Massas/salgados', 'receitas/receita13.jpg', '45 minutos', '4 porcoes', 'media',
             '1 xicara de arroz para risoto\n300 g de cogumelos\n1 cebola\n1 litro de caldo\nQueijo parmesao\nManteiga',
             'Refogue cebola e cogumelos.\nAdicione o arroz e acrescente o caldo aos poucos.\nFinalize com manteiga e parmesao.'),
            ('Nhoque de Batata', 'Massas/salgados', 'receitas/receita11.avif', '1 hora', '4 porcoes', 'media',
             '4 batatas grandes\n2 xicaras de farinha de trigo\n1 ovo\nSal\nMolho de tomate',
             'Cozinhe e amasse as batatas.\nMisture ovo, sal e farinha ate formar massa macia.\nModele, cozinhe em agua fervente e sirva com molho.'),
            ('Lasagna Rapida', 'Massas/salgados', 'receitas/receita28.jpg', '1 hora', '8 porcoes', 'media',
             '500 g de carne moida\n1 pacote de massa para lasanha\nMolho de tomate\nPresunto\nQueijo mussarela',
             'Refogue a carne com o molho.\nMonte camadas de massa, carne, presunto e queijo.\nAsse coberto por 35 minutos e gratine.'),
            ('Creme de Abobora', 'Massas/salgados', 'receitas/receita29.jpg', '35 minutos', '5 porcoes', 'facil',
             '1 abobora media\n1 cebola\n2 dentes de alho\n500 ml de caldo\nCreme de leite',
             'Refogue cebola e alho.\nAcrescente abobora e caldo e cozinhe ate amaciar.\nBata no liquidificador e finalize com creme de leite.'),
            ('Coxinha Fit de Frango', 'Massas/salgados', 'receitas/receita30.webp', '50 minutos', '12 porcoes', 'media',
             '2 xicaras de frango desfiado\n2 batatas cozidas\nTemperos\nAveia\nOvos',
             'Misture frango e batata ate formar massa.\nModele as coxinhas, passe por ovo e aveia.\nAsse ate dourar.'),
            ('Bolo de Fuba', 'Bolo', 'receitas/receita16.jfif', '50 minutos', '12 fatias', 'facil',
             '3 ovos\n2 xicaras de acucar\n1 xicara de oleo\n3 xicaras de leite\n2 xicaras de fuba\n1 xicara de farinha\n1 colher de fermento',
             'Bata ovos, acucar, oleo e leite.\nMisture os secos e o fermento.\nAsse em forma untada a 180 C por 40 minutos.'),
            ('Bolo Prestigio', 'Bolo', 'receitas/receita7.webp', '1 hora', '12 fatias', 'facil',
             'Massa de chocolate pronta\n1 lata de leite condensado\n100 g de coco ralado\nCobertura de chocolate',
             'Prepare e asse a massa.\nMisture leite condensado e coco e espalhe sobre o bolo.\nCubra com chocolate derretido.'),
            ('Bolo Mesclado', 'Bolo', 'receitas/receita20.jfif', '55 minutos', '12 fatias', 'facil',
             '3 ovos\n2 xicaras de acucar\n1 xicara de oleo\n2 xicaras de farinha\n1 xicara de leite\nChocolate em po\nFermento',
             'Bata a massa clara e separe metade.\nMisture chocolate em uma parte.\nIntercale as massas na forma e asse por 40 minutos.'),
            ('Bolo Gelado de Coco', 'Bolo', 'receitas/receita19.jpg', '1 hora', '12 fatias', 'media',
             'Massa de bolo branco\n1 lata de leite condensado\n1 vidro de leite de coco\nCoco ralado',
             'Asse o bolo e corte em quadrados.\nBanhe com a mistura de leite condensado e leite de coco.\nPasse no coco e sirva gelado.'),
            ('Pudim de Leite', 'Sobremesa', 'receitas/receita27.jfif', '1 hora', '10 fatias', 'media',
             '1 lata de leite condensado\n2 latas de leite\n4 ovos\n1 xicara de acucar',
             'Caramelize uma forma.\nBata todos os ingredientes e despeje na forma.\nAsse em banho-maria ate firmar.'),
            ('Mousse de Maracuja', 'Sobremesa', 'receitas/receita23.jfif', '20 minutos', '8 porcoes', 'facil',
             '1 lata de leite condensado\n1 lata de creme de leite\n1 caixa de suco de maracuja',
             'Bata todos os ingredientes no liquidificador.\nDistribua em tacas e leve a geladeira por 2 horas.'),
            ('Tiramisu', 'Sobremesa', 'receitas/receita18.webp', '30 minutos', '8 porcoes', 'media',
             'Biscoitos champagne\nCafe forte\n1 lata de creme de leite\nLeite condensado\nChocolate em po',
             'Misture creme de leite e leite condensado.\nMolhe os biscoitos no cafe e monte camadas.\nCubra com chocolate e gelifique por 4 horas.'),
            ('Manjar de Coco', 'Sobremesa', 'receitas/receita30.webp', '25 minutos', '10 porcoes', 'facil',
             '1 lata de leite condensado\n1 vidro de leite de coco\n1 lata de leite\n4 colheres de amido\nCoco ralado',
             'Misture leite, leite condensado e amido.\nCozinhe ate engrossar e acrescente leite de coco.\nDespeje em forma e leve a geladeira.'),
            ('Pao Australiano', 'Pão', 'receitas/receita31.jpg', '2 horas', '8 porcoes', 'media',
             '500 g de farinha integral\n50 g de cacau\nMelado\nFermento\nSal',
             'Misture os ingredientes e sove por 10 minutos.\nDeixe crescer ate dobrar de volume.\nModele, cresca novamente e asse a 180 C.'),
            ('Brioche Caseiro', 'Pão', 'receitas/receita15.jfif', '2 horas', '12 porcoes', 'dificil',
             '500 g de farinha\n100 g de acucar\n100 g de manteiga\n3 ovos\nLeite morno\nFermento',
             'Misture fermento e leite e espere espumar.\nAdicione farinha, ovos, acucar e manteiga.\nSove, deixe crescer, modele e asse.'),
        ]

        imagens = {
            'Quiche de Alho-Poro': ('Quiche.jpg', 'CC0 1.0'),
            'Torta de Frango': ('Chicken Pie.JPG', 'CC BY-SA 3.0'),
            'Arroz Cremoso': ('Steamed rice in bowl 01.jpg', 'CC0 1.0'),
            'Risoto de Cogumelos': ('-2019-12-22 Mushroom Risotto with onion and herbs finished with Parmesan and Mushroom, Trimingham.JPG', 'Ver licença na fonte'),
            'Nhoque de Batata': ('Making mashed potato gnocchi.jpg', 'CC BY 2.0'),
            'Lasagna Rapida': ('Lasagna 2.jpg', 'CC BY-SA 3.0'),
            'Creme de Abobora': ('Pumpkin Cream Soup.jpg', 'Ver licença na fonte'),
            'Coxinha Fit de Frango': ('Coxinha.jpg', 'Domínio público'),
            'Bolo de Fuba': ('Bolo de fubá.jpg', 'CC BY-SA 4.0'),
            'Bolo Prestigio': ('Almond, Coconut, Chocolate cake - Lost in the Lanes 2025-07-08.jpg', 'CC BY 4.0'),
            'Bolo Mesclado': ('Marble cake.jpg', 'Ver licença na fonte'),
            'Bolo Gelado de Coco': ('A slice of coconut cake.jpg', 'CC BY-SA 2.0'),
            'Pudim de Leite': ('Pudim de leite (3544225805).jpg', 'Ver licença na fonte'),
            'Mousse de Maracuja': ('Mousse de maracujá.jpg', 'Ver licença na fonte'),
            'Tiramisu': ('Tiramisu (1) (24105538446).jpg', 'Ver licença na fonte'),
            'Manjar de Coco': ('Tembleque - coconut pudding.jpg', 'CC BY 2.0'),
            'Pao Australiano': ('Damper (food).jpg', 'CC BY-SA 3.0'),
            'Brioche Caseiro': ('Handmade Brioche and Breads (4592194284).jpg', 'Ver licença na fonte'),
        }
        receitas_economicas = {
            'Arroz Cremoso',
            'Creme de Abobora',
            'Coxinha Fit de Frango',
            'Bolo de Fuba',
            'Manjar de Coco',
        }

        receitas_criadas = 0
        for nome, categoria_nome, imagem, tempo, rendimento, dificuldade, ingredientes, preparo in novas_receitas:
            categoria, _ = Categoria.objects.get_or_create(nome=categoria_nome)
            arquivo_imagem, licenca = imagens[nome]
            fonte = f'https://commons.wikimedia.org/wiki/File:{quote(arquivo_imagem, safe="")}'
            url_imagem = (
                'https://commons.wikimedia.org/wiki/Special:Redirect/file/'
                f'{quote(arquivo_imagem, safe="")}?width=1200'
            )
            _, criado = Receita.objects.update_or_create(
                nome=nome,
                defaults={
                    'categoria': categoria,
                    'imagem': url_imagem,
                    'imagem_credito': f'Wikimedia Commons — {arquivo_imagem}',
                    'imagem_fonte_url': fonte,
                    'imagem_licenca': licenca,
                    'imagem_licenca_url': fonte,
                    'tempo_preparo': tempo,
                    'rendimento': rendimento,
                    'dificuldade': dificuldade,
                    'economica': nome in receitas_economicas,
                    'ingredientes': ingredientes,
                    'modo_preparo': preparo,
                    'nome_pessoa': 'Equipe Sabores Caseiros',
                },
            )
            if criado:
                receitas_criadas += 1

        avaliacoes_criadas = 0
        favoritos_criados = 0

        for receita in Receita.objects.order_by('id'):
            categoria = receita.categoria.nome if receita.categoria else ''
            if categoria == 'Pão':
                receita.tempo_preparo = '1 hora e 30 minutos'
                receita.rendimento = '12 porcoes'
                receita.dificuldade = 'media'
            elif categoria == 'Bolo':
                receita.tempo_preparo = '50 minutos'
                receita.rendimento = '10 fatias'
                receita.dificuldade = 'facil'
            elif categoria == 'Sobremesa':
                receita.tempo_preparo = '40 minutos'
                receita.rendimento = '8 porcoes'
                receita.dificuldade = 'facil'
            else:
                receita.tempo_preparo = '45 minutos'
                receita.rendimento = '6 porcoes'
                receita.dificuldade = 'media'
            receita.save(update_fields=['tempo_preparo', 'rendimento', 'dificuldade'])

            notas = [5, 5, 4, 5, 4, 3, 5, 4, 5, 4, 5, 4, 3, 5, 5, 4, 2, 5]
            offset = receita.id % len(contas)
            for indice, usuario in enumerate(contas):
                conta_indice = (indice + offset) % len(contas)
                usuario = contas[conta_indice]
                nota = notas[(receita.id + indice) % len(notas)]
                lista = comentarios[nota] if nota in comentarios else comentarios[3]
                comentario = lista[(receita.id + indice) % len(lista)]
                _, criado = Avaliacao.objects.update_or_create(
                    usuario=usuario,
                    receita=receita,
                    defaults={'nota': nota, 'comentario': comentario},
                )
                if criado:
                    avaliacoes_criadas += 1

            quantidade_favoritos = min(len(contas), 8 + (receita.id % 7))
            for indice in range(quantidade_favoritos):
                usuario = contas[(receita.id + indice) % len(contas)]
                _, criado = Favorito.objects.get_or_create(
                    usuario=usuario,
                    receita=receita,
                )
                if criado:
                    favoritos_criados += 1

        sugestoes = [
            ('Maria Clara', 'Receitas vegetarianas', 'Gostaria de ver mais receitas sem carne, com ingredientes acessiveis.', 'maria.clara@example.com'),
            ('Joao Pereira', 'Filtro por tempo', 'Seria util filtrar as receitas pelo tempo total de preparo.', 'joao.pereira@example.com'),
            ('Beatriz Souza', 'Receitas fitness', 'Sugiro uma categoria com opcoes mais leves e nutritivas.', 'beatriz.souza@example.com'),
            ('Lucas Fernandes', 'Lista de compras', 'Seria muito pratico gerar uma lista de compras a partir dos ingredientes.', 'lucas.fernandes@example.com'),
            ('Renata Gomes', 'Versao para impressao', 'Um botao para imprimir apenas a receita ajudaria muito na cozinha.', 'renata.gomes@example.com'),
            ('Paulo Mendes', 'Receitas regionais', 'Gostaria de ver mais pratos tradicionais de diferentes regioes do Brasil.', 'paulo.mendes@example.com'),
            ('Isabela Castro', 'Receitas economicas', 'Incluam opcoes com ingredientes baratos e rendimento maior.', 'isabela.castro@example.com'),
            ('Samuel Rocha', 'Sem lactose', 'Gostaria de filtros para receitas sem lactose.', 'samuel.rocha@example.com'),
            ('Helena Prado', 'Receitas infantis', 'Sugiro uma secao dedicada a lanches simples para criancas.', 'helena.prado@example.com'),
            ('Eduardo Lima', 'Videos curtos', 'Seria interessante adicionar videos curtos com os passos principais.', 'eduardo.lima@example.com'),
            ('Tatiane Araujo', 'Compartilhar', 'Gostaria de um botao para compartilhar o link diretamente no celular.', 'tatiane.araujo@example.com'),
            ('Andreia Pires', 'Restaurantes', 'Poderiam listar sugestoes de harmonizacao com bebidas.', 'andreia.pires@example.com'),
            ('Vinicius Barros', 'Custo estimado', 'Calcular um custo aproximado ajudaria no planejamento.', 'vinicius.barros@example.com'),
            ('Carolina Vieira', 'Receitas veganas', 'Adicionem mais receitas veganas com substituicoes simples.', 'carolina.vieira@example.com'),
            ('Rodrigo Sampaio', 'Programacao', 'Seria bom criar planos de preparo antecipado para festas.', 'rodrigo.sampaio@example.com'),
            ('Juliana Teles', 'Avaliacoes', 'Uma media geral nas categorias facilitaria comparar as receitas.', 'juliana.teles@example.com'),
        ]
        sugestoes_criadas = 0
        for nome, assunto, texto, email in sugestoes:
            _, criado = Sugestao.objects.get_or_create(
                nome_pessoa=nome,
                assunto_sugestao=assunto,
                sugestao=texto,
                defaults={'email': email},
            )
            if criado:
                sugestoes_criadas += 1

        self.stdout.write(self.style.SUCCESS(
            f'Povoamento concluido: {receitas_criadas} receitas novas, '
            f'{avaliacoes_criadas} avaliacoes novas, '
            f'{favoritos_criados} favoritos novos e {sugestoes_criadas} sugestoes novas.'
        ))
