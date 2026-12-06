from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse


class ContasTests(TestCase):
    senha = "UmaSenha!Segura2026"

    def cadastro(self, **alteracoes):
        dados = {
            "nome_completo": "Maria da Silva",
            "username": "maria",
            "password1": self.senha,
            "password2": self.senha,
        }
        return self.client.post(reverse("contas:cadastro"), dados | alteracoes)

    def test_cadastro_cria_usuario_com_senha_segura_e_sem_canal(self):
        self.assertEqual(self.client.get(reverse("contas:cadastro")).status_code, 200)
        resposta = self.cadastro()
        self.assertRedirects(resposta, reverse("contas:login"))
        usuario = get_user_model().objects.get(username="maria")
        self.assertEqual(usuario.nome_completo, "Maria da Silva")
        self.assertNotEqual(usuario.password, self.senha)
        self.assertTrue(usuario.check_password(self.senha))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertFalse(hasattr(usuario, "canal"))

    def test_cadastro_recusa_dados_invalidos_sem_criar_usuario(self):
        for dados in [
            {"nome_completo": ""},
            {"username": ""},
            {"username": "nome com espaços"},
            {"password2": "Diferente!2026"},
            {"password1": "123", "password2": "123"},
            {"password1": "", "password2": ""},
        ]:
            with self.subTest(dados=dados):
                resposta = self.cadastro(**dados)
                self.assertEqual(resposta.status_code, 200)
                self.assertTrue(resposta.context["form"].errors)
                self.assertFalse(get_user_model().objects.exists())

    def test_cadastro_recusa_username_duplicado(self):
        self.cadastro()
        resposta = self.cadastro()
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("username", resposta.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_login_e_logout(self):
        self.cadastro()
        self.assertEqual(self.client.get(reverse("contas:login")).status_code, 200)
        resposta = self.client.post(
            reverse("contas:login"), {"username": "maria", "password": self.senha}
        )
        self.assertRedirects(resposta, reverse("transmissoes:inicio"))
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.get(reverse("contas:logout")).status_code, 405)
        self.assertRedirects(
            self.client.post(reverse("contas:logout")), reverse("contas:login")
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_recusa_credenciais_invalidas(self):
        self.cadastro()
        for username, password in [("maria", "incorreta"), ("ausente", self.senha)]:
            with self.subTest(username=username):
                resposta = self.client.post(
                    reverse("contas:login"),
                    {"username": username, "password": password},
                )
                self.assertEqual(resposta.status_code, 200)
                self.assertTrue(resposta.context["form"].errors)
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_nao_redireciona_para_site_externo(self):
        self.cadastro()
        resposta = self.client.post(
            reverse("contas:login") + "?next=https://example.com/",
            {"username": "maria", "password": self.senha},
        )
        self.assertRedirects(resposta, reverse("transmissoes:inicio"))

    def test_cadastro_exige_csrf(self):
        resposta = Client(enforce_csrf_checks=True).post(reverse("contas:cadastro"), {})
        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(get_user_model().objects.exists())
