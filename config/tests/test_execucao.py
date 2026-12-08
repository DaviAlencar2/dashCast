import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import SimpleTestCase, override_settings


class ConfiguracaoExecucaoTests(SimpleTestCase):
    def configuracao(self, **variaveis):
        ambiente = {
            chave: valor
            for chave, valor in os.environ.items()
            if not chave.startswith(("DJANGO_", "POSTGRES_"))
        }
        ambiente.update(variaveis)
        resultado = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import json; from config import settings; "
                    "print(json.dumps({"
                    "'banco': settings.DATABASES['default'], "
                    "'debug': settings.DEBUG, "
                    "'hosts': settings.ALLOWED_HOSTS, "
                    "'chave': settings.SECRET_KEY}, default=str))"
                ),
            ],
            check=True,
            capture_output=True,
            text=True,
            env=ambiente,
        )
        return json.loads(resultado.stdout)

    def test_comandos_locais_preservam_sqlite_sem_configuracao_postgres(self):
        banco = self.configuracao()["banco"]
        self.assertEqual(banco["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(banco["OPTIONS"]["transaction_mode"], "IMMEDIATE")

    def test_conexao_postgres_e_configuracao_http_vem_do_ambiente(self):
        configuracao = self.configuracao(
            POSTGRES_HOST="db",
            POSTGRES_PORT="5432",
            POSTGRES_DB="dashcast_teste",
            POSTGRES_USER="usuario_teste",
            POSTGRES_PASSWORD="senha_ficticia",
            DJANGO_DEBUG="false",
            DJANGO_ALLOWED_HOSTS="localhost, 127.0.0.1",
            DJANGO_SECRET_KEY="chave-ficticia-do-teste",
        )
        banco = configuracao["banco"]
        self.assertEqual(banco["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(banco["HOST"], "db")
        self.assertEqual(banco["PORT"], "5432")
        self.assertEqual(banco["NAME"], "dashcast_teste")
        self.assertEqual(banco["USER"], "usuario_teste")
        self.assertEqual(banco["PASSWORD"], "senha_ficticia")
        self.assertNotIn("transaction_mode", banco.get("OPTIONS", {}))
        self.assertFalse(configuracao["debug"])
        self.assertEqual(configuracao["hosts"], ["localhost", "127.0.0.1"])
        self.assertEqual(configuracao["chave"], "chave-ficticia-do-teste")

    def test_debug_pode_ser_ativado_explicitamente(self):
        self.assertTrue(self.configuracao(DJANGO_DEBUG="true")["debug"])


class ArquivosEstaticosTests(SimpleTestCase):
    def test_css_chat_e_admin_sao_servidos_sem_debug(self):
        with (
            TemporaryDirectory() as diretorio,
            override_settings(
                DEBUG=False,
                ALLOWED_HOSTS=["testserver"],
                STATIC_ROOT=Path(diretorio),
                WHITENOISE_USE_FINDERS=False,
            ),
        ):
            call_command("collectstatic", interactive=False, verbosity=0)
            for caminho, trecho in [
                ("css/app.css", b".chat-mensagens"),
                ("js/chat.js", b"atualizarChat"),
                ("icons/timeout.svg", b"<svg"),
                ("admin/css/base.css", b"body"),
            ]:
                with self.subTest(caminho=caminho):
                    resposta = self.client.get(f"/static/{caminho}")
                    self.assertEqual(resposta.status_code, 200)
                    self.assertIn(trecho, b"".join(resposta.streaming_content))
                    resposta.close()
