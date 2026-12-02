"""Publicação sintética: nunca usa os caminhos definitivos ou as APIs."""

import json
import io
import logging
import os
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

from test_quality_pipeline import complemento, diretorio_temporario, registro_ibge
import main
import publication
import run_isolated
import config


class TestesPublicacao(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(dir=diretorio_temporario())
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name) / "data"
        self.addCleanup(self._fechar_logs)
        silenciar = patch("sys.stderr", io.StringIO())
        silenciar.start()
        self.addCleanup(silenciar.stop)
        desvio = patch.object(main, "DATA_DIR", self.base)
        desvio.start()
        self.addCleanup(desvio.stop)

    @staticmethod
    def _fechar_logs():
        for nome in ("main", "extract", "transform", "load"):
            logger = logging.getLogger(nome)
            for handler in logger.handlers[:]:
                logger.removeHandler(handler)
                handler.close()

    def executar_sintetico(self, ids=(11, 22)):
        def ibge(caminho, metricas):
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(json.dumps([registro_ibge(i) for i in ids]), encoding="utf-8")
            metricas["registros"] = len(ids)

        def comp(caminho, metricas):
            caminho.parent.mkdir(parents=True, exist_ok=True)
            complemento((ids[0],)).to_csv(caminho, index=False, encoding="utf-8")
            metricas["registros"] = 1

        with patch.object(main, "extrair_municipios_ibge", side_effect=ibge), patch.object(
            main, "extrair_municipios_complementares", side_effect=comp
        ):
            return main.executar_pipeline()

    def test_primeira_segunda_e_reexecucao_sem_mistura(self):
        primeira = self.executar_sintetico()
        self.assertEqual(primeira, publication.atual(self.base))
        self.assertEqual([], logging.getLogger("main").handlers)
        self.assertEqual([], logging.getLogger("load").handlers)
        manifesto = json.loads((primeira / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual("validada", manifesto["status"])
        self.assertEqual(primeira.name, manifesto["run_id"])
        self.assertEqual(2, manifesto["metricas"]["total_registros_consolidados"])
        self.assertIn("raw/municipios_ibge.json", manifesto["arquivos"])
        self.assertIn("etl.db", manifesto["arquivos"])
        self.assertTrue(any(nome.endswith(".parquet") for nome in manifesto["arquivos"]))
        primeiro_json = (primeira / "raw" / "municipios_ibge.json").read_bytes()
        segunda = self.executar_sintetico(ids=(33, 44, 55))
        self.assertNotEqual(primeira, segunda)
        self.assertEqual(segunda, publication.atual(self.base))
        self.assertEqual(3, json.loads((segunda / "manifest.json").read_text(encoding="utf-8"))
                         ["metricas"]["total_registros_consolidados"])
        self.assertEqual(primeiro_json, (primeira / "raw" / "municipios_ibge.json").read_bytes())
        self.assertEqual(primeira, publication.validar_geracao(self.base, primeira.name))

    def test_falha_antes_da_publicacao_preserva_referencia(self):
        anterior = self.executar_sintetico()
        original = (self.base / "current.json").read_bytes()
        with patch.object(main, "extrair_municipios_ibge", side_effect=OSError("falha sintética")):
            with self.assertRaisesRegex(RuntimeError, "publicar"):
                main.executar_pipeline()
        self.assertEqual(anterior, publication.atual(self.base))
        self.assertEqual(original, (self.base / "current.json").read_bytes())
        falhas = [p for p in (self.base / "generations").iterdir() if p != anterior]
        self.assertEqual(1, len(falhas))
        linha = json.loads((falhas[0] / "logs" / "execucoes.jsonl").read_text(encoding="utf-8"))
        self.assertEqual("falha", linha["status"])
        self.assertEqual([], logging.getLogger("main").handlers)
        self.assertEqual([], logging.getLogger("extract").handlers)

    def test_interrupcao_fecha_handlers_e_mantem_referencia(self):
        anterior = self.executar_sintetico()
        referencia = (self.base / "current.json").read_bytes()
        with patch.object(main, "extrair_municipios_ibge", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                main.executar_pipeline()
        self.assertEqual(referencia, (self.base / "current.json").read_bytes())
        falhas = [p for p in (self.base / "generations").iterdir() if p != anterior]
        self.assertEqual(1, len(falhas))
        linha = json.loads((falhas[0] / "logs" / "execucoes.jsonl").read_text(encoding="utf-8"))
        self.assertEqual("interrompida", linha["status"])
        for nome in ("main", "extract", "transform", "load"):
            self.assertEqual([], logging.getLogger(nome).handlers)

    def test_falha_manifesto_e_current_nao_trocam_referencia(self):
        anterior = self.executar_sintetico()
        referencia = (self.base / "current.json").read_bytes()
        with patch.object(publication, "escrever_manifesto", side_effect=OSError("manifesto")):
            with self.assertRaises(RuntimeError):
                self.executar_sintetico()
        self.assertEqual(referencia, (self.base / "current.json").read_bytes())

        replace = os.replace
        def falhar_current(origem, destino):
            if Path(destino) == self.base / "current.json":
                raise PermissionError("ponteiro")
            return replace(origem, destino)
        with patch.object(publication.os, "replace", side_effect=falhar_current):
            with self.assertRaises(RuntimeError):
                self.executar_sintetico()
        self.assertEqual(anterior, publication.atual(self.base))
        self.assertEqual(referencia, (self.base / "current.json").read_bytes())
        self.assertEqual([], list(self.base.glob("current-*.tmp")))

    def test_lock_concorrente_e_abandonado_nao_e_removido(self):
        with publication.bloqueio(self.base):
            with self.assertRaises(RuntimeError) as erro:
                self.executar_sintetico()
            self.assertIsInstance(erro.exception.__cause__, publication.PublicationError)
            self.assertEqual([], list((self.base / "generations").iterdir()) if
                             (self.base / "generations").exists() else [])
        lock = self.base / "publisher.lock"
        lock.write_text('{"pid":0,"token":"abandonado"}', encoding="utf-8")
        with self.assertRaises(publication.PublicationError):
            publication.selecionar_anterior(self.base, "00000000-0000-0000-0000-000000000000")
        self.assertTrue(lock.exists())

    def test_falha_reportada_apos_troca_nao_invalida_geracao_selecionada(self):
        anterior = self.executar_sintetico()
        replace = os.replace
        referencia_aponta = publication.referencia_aponta
        def conferir_lock_antes_do_diagnostico(dados, run_id):
            with self.assertRaises(publication.PublicationError):
                with publication.bloqueio(dados):
                    pass
            return referencia_aponta(dados, run_id)
        def trocar_e_reportar_erro(origem, destino):
            replace(origem, destino)
            if Path(destino) == self.base / "current.json":
                raise OSError("erro reportado após troca")
        with patch.object(publication.os, "replace", side_effect=trocar_e_reportar_erro), patch.object(
            publication, "referencia_aponta", side_effect=conferir_lock_antes_do_diagnostico
        ) as diagnostico:
            with self.assertRaisesRegex(RuntimeError, "pode estar concluída"):
                self.executar_sintetico(ids=(33, 44))
        diagnostico.assert_called_once()
        nova = publication.atual(self.base)
        self.assertNotEqual(anterior, nova)
        self.assertEqual(nova, publication.validar_geracao(self.base, nova.name))
        self.assertEqual(1, len((nova / "logs" / "execucoes.jsonl").read_text(encoding="utf-8").splitlines()))
        caminho_log = nova / "logs" / "pipeline.log"
        antes = caminho_log.read_bytes()
        logging.getLogger("main").error("mensagem após publicar")
        self.assertEqual(antes, caminho_log.read_bytes())
        self.assertEqual(nova, publication.atual(self.base))

    def test_recuperacao_referencia_corrompida_e_geracao_alterada(self):
        primeira = self.executar_sintetico()
        segunda = self.executar_sintetico(ids=(33, 44))
        self.assertEqual(primeira, publication.selecionar_anterior(self.base, primeira.name))
        self.assertEqual(primeira, publication.atual(self.base))
        self.assertEqual(segunda, publication.validar_geracao(self.base, segunda.name))
        with self.assertRaises(publication.PublicationError):
            publication.selecionar_anterior(self.base, "../fora")
        (self.base / "current.json").write_text('{"run_id":"../fora"}', encoding="utf-8")
        with self.assertRaises(publication.PublicationError):
            publication.atual(self.base)
        (primeira / "raw" / "municipios_ibge.json").write_bytes(b"adulterado")
        with self.assertRaises(publication.PublicationError):
            publication.selecionar_anterior(self.base, primeira.name)
        self.assertEqual(segunda, publication.selecionar_anterior(self.base, segunda.name))

    def test_isolado_nao_altera_current(self):
        primeira = self.executar_sintetico()
        referencia = (self.base / "current.json").read_bytes()
        with patch.dict(config.__dict__, config.__dict__.copy()):
            config.PROCESSED_PATH = self.base / "processed"
            with patch.object(main, "executar_pipeline") as executar, redirect_stdout(io.StringIO()):
                self.assertEqual(0, run_isolated.main())
                executar.assert_called_once_with(preservar_staging_falha=True, publicar=False)
        # Executa também o fluxo sem seleção, com funções sintéticas e caminhos
        # locais: não basta conferir apenas o argumento encaminhado pelo wrapper.
        desvios = {"PROCESSED_PATH": self.base / "isolado" / "processed",
                   "LOGS_PATH": self.base / "isolado" / "logs",
                   "MUNICIPIOS_IBGE_RAW_PATH": self.base / "isolado" / "raw" / "ibge.json",
                   "MUNICIPIOS_COMPLEMENTARES_RAW_PATH": self.base / "isolado" / "raw" / "comp.csv",
                   "MUNICIPIOS_IBGE_PROCESSED_PATH": self.base / "isolado" / "processed" / "ibge.csv",
                   "MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH": self.base / "isolado" / "processed" / "comp.csv"}
        from contextlib import ExitStack
        with ExitStack() as stack:
            for nome, caminho in desvios.items():
                stack.enter_context(patch.object(main, nome, caminho))
            stack.enter_context(patch.object(main, "configurar_logger"))
            stack.enter_context(patch.object(main, "logger", Mock()))
            stack.enter_context(patch.object(main, "carregar_dados", return_value={}))
            def escrever(origem, destino=None, metricas=None):
                caminho = origem if destino is None or isinstance(destino, dict) else destino
                caminho.write_bytes(b"sintetico")
            for nome in ("extrair_municipios_ibge", "extrair_municipios_complementares",
                         "transformar_municipios", "transformar_municipios_complementares"):
                stack.enter_context(patch.object(main, nome, side_effect=escrever))
            main.executar_pipeline(publicar=False)
        self.assertEqual(referencia, (self.base / "current.json").read_bytes())
        self.assertEqual(primeira, publication.atual(self.base))
