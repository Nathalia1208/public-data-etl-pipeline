"""Falhas controladas: HTTP bloqueado, somente entradas sintéticas em temporários."""

import json
import logging
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from test_quality_pipeline import ROOT, complemento, diretorio_temporario, registro_ibge
import extract
import logging_config
import main
import transform


class Resposta:
    def __init__(self, content, status=200, json_error=None):
        self.content = content
        self.status_code = status
        self.url = "https://exemplo.invalid/resposta"
        self.json_error = json_error

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError("erro HTTP sintético")

    def json(self):
        if self.json_error:
            raise self.json_error
        return json.loads(self.content)


class TestesFalhasEIsolamento(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(dir=diretorio_temporario())
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)

    def test_imports_novos_processos_em_ordens_distintas_sem_arquivos(self):
        destinos = (ROOT / "logs" / "pipeline.log", ROOT / "data" / "raw",
                    ROOT / "data" / "curated")
        antes = [(p.exists(), p.stat().st_mtime_ns if p.exists() else None) for p in destinos]
        for ordem in (("logging_config", "main", "extract", "load", "transform", "run_isolated"),
                      ("run_isolated", "transform", "load", "extract", "main", "logging_config")):
            with self.subTest(ordem=ordem):
                codigo = """
import importlib, sys
from unittest.mock import patch
import requests
sys.path.insert(0, sys.argv[1])
with patch.object(requests.sessions.Session, 'request', side_effect=AssertionError('rede')):
    for nome in sys.argv[2:]:
        importlib.import_module(nome)
"""
                resultado = subprocess.run(
                    [sys.executable, "-B", "-c", codigo, str(ROOT / "src"), *ordem],
                    cwd=self.base, capture_output=True, text=True, check=False,
                )
                self.assertEqual(0, resultado.returncode, resultado.stderr)
                self.assertEqual([], list(self.base.iterdir()))
                self.assertEqual(antes, [(p.exists(), p.stat().st_mtime_ns if p.exists() else None)
                                         for p in destinos])

    def test_logger_explicitamente_configurado_sem_handlers_duplicados(self):
        nome = "teste.logger.isolado"
        logger = logging.getLogger(nome)
        def limpar():
            for handler in logger.handlers[:]:
                logger.removeHandler(handler)
                handler.close()
        self.addCleanup(limpar)
        with patch.object(logging_config, "LOGS_PATH", self.base / "logs"), patch.object(
            logging_config, "LOG_FILE", self.base / "logs" / "pipeline.log"
        ), patch("sys.stderr"):
            self.assertFalse((self.base / "logs").exists())
            logging_config.configurar_logger(nome)
            logging_config.configurar_logger(nome)
            self.assertEqual(2, len(logger.handlers))
            logger.info("mensagem simulada")
            self.assertIn("mensagem simulada", (self.base / "logs" / "pipeline.log").read_text(encoding="utf-8"))

    def test_guardia_http_bloqueia_chamada_nao_simulada(self):
        with self.assertRaisesRegex(AssertionError, "HTTP real proibido"):
            requests.get("https://exemplo.invalid/nao-acessar")

    def test_falhas_http_ibge_e_csv_preservam_raw(self):
        csv_valido = complemento().to_csv(index=False).encode("utf-8")
        casos = (
            (requests.Timeout("timeout"), "API|Tempo limite"),
            (requests.ConnectionError("conexão"), "conectar|conexão"),
            (Resposta(b"erro", 404), "HTTP"),
            (Resposta(b"erro", 500), "HTTP"),
            (Resposta(b""), "processar|validar"),
        )
        for tipo in ("ibge", "csv"):
            for resposta, mensagem in casos:
                with self.subTest(tipo=tipo, resposta=repr(resposta)):
                    destino = self.base / tipo / "raw"
                    destino.parent.mkdir(exist_ok=True)
                    destino.write_bytes(b"raw anterior")
                    log = Mock()
                    with patch.object(extract.requests, "get", side_effect=resposta if isinstance(resposta, Exception) else None,
                                      return_value=None if isinstance(resposta, Exception) else resposta), patch.object(extract, "logger", log):
                        with self.assertRaisesRegex(RuntimeError, mensagem):
                            if tipo == "ibge":
                                extract.extrair_municipios_ibge(destino, {})
                            else:
                                extract.baixar_csv("https://exemplo.invalid/csv", destino, "teste", {})
                    self.assertTrue(log.error.called or log.exception.called)
                    self.assertEqual(b"raw anterior", destino.read_bytes())
        for resposta in (Resposta(b"{invalido", json_error=json.JSONDecodeError("invalido", "{", 0)),
                         Resposta(b'{"chave": 1}')):
            with self.subTest(json=resposta.content):
                destino = self.base / "ibge" / "raw"
                with patch.object(extract.requests, "get", return_value=resposta), patch.object(extract, "logger", Mock()) as log:
                    with self.assertRaises(RuntimeError):
                        extract.extrair_municipios_ibge(destino, {})
                    self.assertTrue(log.exception.called)
                self.assertEqual(b"raw anterior", destino.read_bytes())

        destino = self.base / "csv" / "raw"
        for corpo in (b"codigo_ibge,nome\n11,Cidade\n", csv_valido.replace(b"siafi_id", b"outro_id")):
            with self.subTest(csv=corpo):
                with patch.object(extract.requests, "get", return_value=Resposta(corpo)), patch.object(extract, "logger", Mock()) as log:
                    with self.assertRaisesRegex(RuntimeError, "validar"):
                        extract.baixar_csv("https://exemplo.invalid/csv", destino, "teste")
                    self.assertTrue(log.exception.called)
                self.assertEqual(b"raw anterior", destino.read_bytes())

    def test_falha_gravacao_raw_e_csv_processado_preserva_anteriores(self):
        raw = self.base / "raw.json"
        raw.write_bytes(b"raw anterior")
        resposta = Resposta(json.dumps([registro_ibge()]).encode())
        with patch.object(extract.requests, "get", return_value=resposta), patch.object(extract.os, "replace", side_effect=PermissionError("sem acesso")), patch.object(extract, "logger", Mock()) as log:
            with self.assertRaises(RuntimeError) as erro:
                extract.extrair_municipios_ibge(raw)
            self.assertIsInstance(erro.exception.__cause__, PermissionError)
            self.assertTrue(log.exception.called)
        self.assertEqual(b"raw anterior", raw.read_bytes())
        self.assertEqual([raw], list(self.base.glob("*")))

        raw.write_text(json.dumps([registro_ibge()]), encoding="utf-8")
        destino = self.base / "processed.csv"
        destino.write_bytes(b"csv anterior")
        with patch.object(transform.os, "replace", side_effect=PermissionError("sem acesso")), patch.object(transform, "logger", Mock()) as log:
            with self.assertRaises(RuntimeError) as erro:
                transform.transformar_municipios(raw, destino)
            self.assertIsInstance(erro.exception.__cause__, PermissionError)
            self.assertTrue(log.exception.called)
        self.assertEqual(b"csv anterior", destino.read_bytes())
        self.assertEqual({"raw.json", "processed.csv"}, {p.name for p in self.base.iterdir()})

    def test_oserror_e_interrupcao_de_gravacao_removem_temporarios(self):
        raw = self.base / "ibge.json"
        raw.write_bytes(b"raw antigo")
        for falha in (OSError("erro de I/O sintético"), KeyboardInterrupt()):
            with self.subTest(falha=type(falha).__name__):
                with patch.object(extract.os, "replace", side_effect=falha):
                    with self.assertRaises(type(falha)):
                        extract._gravar_bruto(raw, b"raw novo")
                self.assertEqual(b"raw antigo", raw.read_bytes())
                self.assertEqual([raw], list(self.base.iterdir()))

        destino = self.base / "tratado.csv"
        destino.write_bytes(b"csv antigo")
        with patch.object(transform.os, "replace", side_effect=KeyboardInterrupt()):
            with self.assertRaises(KeyboardInterrupt):
                transform._salvar_csv(complemento(), destino)
        self.assertEqual(b"csv antigo", destino.read_bytes())
        self.assertEqual({"ibge.json", "tratado.csv"}, {p.name for p in self.base.iterdir()})

    def test_interrupcao_de_gravacao_no_pipeline_registra_jsonl(self):
        with ExitStack() as stack:
            log = self._orquestracao(stack)
            destino = self.base / "raw" / "ibge.json"
            destino.parent.mkdir()
            destino.write_bytes(b"raw antigo")
            def gravar_e_interromper(caminho, metricas):
                extract._gravar_bruto(caminho, b"raw novo")
            stack.enter_context(patch.object(main, "extrair_municipios_ibge",
                                       side_effect=gravar_e_interromper))
            stack.enter_context(patch.object(extract.os, "replace",
                                       side_effect=KeyboardInterrupt()))
            with self.assertRaises(KeyboardInterrupt):
                main.executar_pipeline(publicar=False)
            self.assertEqual(b"raw antigo", destino.read_bytes())
            self.assertEqual([destino], list(destino.parent.iterdir()))
            self.assertEqual([], list((self.base / "processed").iterdir()))
            registro = json.loads((self.base / "logs" / "execucoes.jsonl").read_text(encoding="utf-8"))
            self.assertEqual("interrompida", registro["status"])
            self.assertEqual("extracao", registro["etapa"])
            self.assertEqual("KeyboardInterrupt", registro["erros"][0]["tipo"])
            log.warning.assert_called_with("Execução interrompida")

    def _orquestracao(self, stack):
        saidas = {"PROCESSED_PATH": "processed", "LOGS_PATH": "logs",
                  "MUNICIPIOS_IBGE_RAW_PATH": "raw/ibge.json",
                  "MUNICIPIOS_COMPLEMENTARES_RAW_PATH": "raw/comp.csv",
                  "MUNICIPIOS_IBGE_PROCESSED_PATH": "processed/ibge.csv",
                  "MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH": "processed/comp.csv"}
        for nome, caminho in saidas.items():
            stack.enter_context(patch.object(main, nome, self.base / caminho))
        stack.enter_context(patch.object(main, "configurar_logger"))
        log = stack.enter_context(patch.object(main, "logger", Mock()))
        for nome in ("extrair_municipios_ibge", "extrair_municipios_complementares",
                     "transformar_municipios", "transformar_municipios_complementares"):
            def escrever(entrada, saida=None, metricas=None):
                destino = entrada if saida is None or isinstance(saida, dict) else saida
                destino.write_bytes(b"sintetico")
            stack.enter_context(patch.object(main, nome, side_effect=escrever))
        stack.enter_context(patch.object(main, "carregar_dados", return_value={}))
        return log

    def test_falha_jsonl_apos_sucesso_e_apos_falha(self):
        with ExitStack() as stack:
            log = self._orquestracao(stack)
            stack.enter_context(patch.object(main, "registrar_execucao", side_effect=PermissionError("sem acesso")))
            with self.assertRaisesRegex(RuntimeError, "registrar"):
                main.executar_pipeline(publicar=False)
            log.exception.assert_called_with("Falha ao gravar métricas da execução")
            self.assertTrue((self.base / "raw" / "ibge.json").exists())
            self.assertFalse((self.base / "logs" / "execucoes.jsonl").exists())

        with ExitStack() as stack:
            log = self._orquestracao(stack)
            stack.enter_context(patch.object(main, "extrair_municipios_ibge", side_effect=PermissionError("sem acesso")))
            stack.enter_context(patch.object(main, "registrar_execucao", side_effect=PermissionError("sem acesso")))
            with self.assertRaisesRegex(RuntimeError, "concluir") as erro:
                main.executar_pipeline(publicar=False)
            self.assertIsInstance(erro.exception.__cause__, PermissionError)
            self.assertGreaterEqual(log.exception.call_count, 2)

    def test_promocao_parcial_entradas_nao_promete_atomicidade(self):
        with ExitStack() as stack:
            log = self._orquestracao(stack)
            raw = self.base / "raw"
            raw.mkdir()
            for arquivo in ("ibge.json", "comp.csv"):
                (raw / arquivo).write_bytes(b"antigo")
            real_replace = main.os.replace
            def falhar_segunda(origem, destino):
                if Path(destino) == raw / "comp.csv":
                    raise PermissionError("promoção simulada")
                return real_replace(origem, destino)
            stack.enter_context(patch.object(main.os, "replace", side_effect=falhar_segunda))
            with self.assertRaisesRegex(RuntimeError, "concluir"):
                main.executar_pipeline(publicar=False)
            self.assertEqual(b"sintetico", (raw / "ibge.json").read_bytes())
            self.assertEqual(b"antigo", (raw / "comp.csv").read_bytes())
            registro = json.loads((self.base / "logs" / "execucoes.jsonl").read_text(encoding="utf-8"))
            self.assertEqual("falha", registro["status"])
            self.assertEqual("publicacao_entradas", registro["etapa"])
            self.assertTrue(log.exception.called)
