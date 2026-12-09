import os
import shutil
import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase


class AuditoriaDependenciasTests(SimpleTestCase):
    def setUp(self):
        temporario = TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.diretorio = Path(temporario.name)
        self.raiz = Path(__file__).resolve().parents[2]
        for nome in ["pyproject.toml", "uv.lock"]:
            shutil.copyfile(self.raiz / nome, self.diretorio / nome)
        self.captura = self.diretorio / "auditado.txt"
        self.caminho_exportado = self.diretorio / "caminho-exportado.txt"
        binarios = self.diretorio / "bin"
        binarios.mkdir()
        auditor = binarios / "pip-audit"
        auditor.write_text(
            f"#!{sys.executable}\n"
            + textwrap.dedent(
                """\
                import os
                import sys
                from pathlib import Path

                arquivo = Path(sys.argv[sys.argv.index('-r') + 1])
                Path(os.environ['AUDITORIA_TESTE_CAPTURA']).write_text(arquivo.read_text())
                Path(os.environ['AUDITORIA_TESTE_CAMINHO']).write_text(str(arquivo))
                sys.exit(int(os.environ.get('AUDITORIA_TESTE_SAIDA', '0')))
                """
            )
        )
        auditor.chmod(0o755)
        self.ambiente = {
            **os.environ,
            "PATH": f"{binarios}{os.pathsep}{os.environ['PATH']}",
            "TMPDIR": str(self.diretorio),
            "UV_CACHE_DIR": str(self.diretorio / "cache"),
            "UV_PYTHON": sys.executable,
            "UV_OFFLINE": "1",
            "AUDITORIA_TESTE_CAPTURA": str(self.captura),
            "AUDITORIA_TESTE_CAMINHO": str(self.caminho_exportado),
        }

    def auditar(self, saida=0):
        return subprocess.run(
            ["sh", str(self.raiz / "scripts/auditar_dependencias.sh")],
            cwd=self.diretorio,
            env={**self.ambiente, "AUDITORIA_TESTE_SAIDA": str(saida)},
            capture_output=True,
            text=True,
            check=False,
        )

    def test_audita_versoes_do_lock_sem_altera_lo_e_remove_exportacao(self):
        lock = self.diretorio / "uv.lock"
        original = lock.read_bytes()
        resultado = self.auditar()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        requisitos = self.captura.read_text()
        for pacote in tomllib.loads(original.decode())["package"]:
            if "registry" in pacote["source"]:
                self.assertRegex(
                    requisitos,
                    rf"(?m)^{pacote['name']}(?:\[[^\]]+\])?=={pacote['version']}[ ;\\]",
                )
        self.assertIn("--hash=sha256:", requisitos)
        self.assertEqual(lock.read_bytes(), original)
        self.assertFalse(Path(self.caminho_exportado.read_text()).exists())

    def test_falha_da_auditoria_reprova_e_remove_exportacao(self):
        resultado = self.auditar(saida=1)
        self.assertEqual(resultado.returncode, 1, resultado.stderr)
        self.assertTrue(self.captura.exists())
        self.assertFalse(Path(self.caminho_exportado.read_text()).exists())

    def test_lock_desatualizado_interrompe_antes_de_auditar(self):
        projeto = self.diretorio / "pyproject.toml"
        projeto.write_text(
            '[project]\nname = "auditoria-teste"\nversion = "0.1.0"\n'
            'requires-python = ">=3.14"\n'
        )
        subprocess.run(
            ["uv", "lock", "--offline"],
            cwd=self.diretorio,
            env=self.ambiente,
            capture_output=True,
            text=True,
            check=True,
        )
        lock = self.diretorio / "uv.lock"
        original = lock.read_bytes()
        projeto.write_text(projeto.read_text().replace('"0.1.0"', '"0.2.0"'))
        resultado = self.auditar()
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("lockfile", resultado.stderr)
        self.assertEqual(lock.read_bytes(), original)
        self.assertFalse(self.captura.exists())
        self.assertFalse(list(self.diretorio.glob("dashcast-auditoria.*")))
