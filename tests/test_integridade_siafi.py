"""Regressões sintéticas, sem rede ou caminhos definitivos."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import duckdb
import pandas as pd

from test_quality_pipeline import complemento, csv_processados, diretorio_temporario, registro_ibge, main
import extract
import load
import quality
import transform
import run_isolated
import config


class TestesIntegridade(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(dir=diretorio_temporario())
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        for modulo in (extract, transform, load, main):
            log = patch.object(modulo, "logger", Mock())
            log.start()
            self.addCleanup(log.stop)

    def test_formatos_nulos_e_invalidos(self):
        _, comp = csv_processados(self.base, ids_comp=(11, 22, 33))
        dados = pd.read_csv(comp, dtype={"id_municipio": "string", "siafi_id": "string"})
        for valor in ("0001", "0401", "1234", pd.NA):
            with self.subTest(valor=str(valor)):
                dados.loc[0, "siafi_id"] = valor
                quality.validar_municipios(dados, "complementares", ibge=False)
        for valor in ("401", "12345", "12A4", " 001", "１２３４", "NULL", "NA", 401):
            with self.subTest(valor=str(valor)):
                atual = dados.astype({"siafi_id": "object"})
                atual.loc[0, "siafi_id"] = valor
                with self.assertRaisesRegex(quality.QualityError, "siafi_id"):
                    quality.validar_municipios(atual, "complementares", ibge=False)

    def test_quatro_camadas_e_nomes_sem_match(self):
        ibge, proc = csv_processados(self.base, ids_ibge=(11, 22, 33, 44),
                                    ids_comp=(11, 22, 33))
        raw = self.base / "raw.csv"
        dados = complemento((11, 22, 33))
        dados["siafi_id"] = ["0001", "0401", "1234"]
        dados["nome"] = ["Cidade 11", "Outro nome", "Cidade 33"]
        dados.to_csv(raw, index=False)
        transform.transformar_municipios_complementares(raw, proc)
        met = load.carregar_dados(ibge, proc, self.base / "etl.db", self.base / "curated" / "c",
                                  caminho_raw_complementares=raw)
        self.assertEqual(0, met["siafi_raw_processed_diferencas"])
        self.assertEqual({"ida": 0, "volta": 0}, met["processed_duckdb_siafi_diferencas"])
        self.assertEqual({"ida": 0, "volta": 0}, met["duckdb_parquet_diferencas"])
        self.assertEqual((3, 2, 1, 1), tuple(met["nomes"][k] for k in
                         ("comparaveis", "iguais", "diferentes", "sem_correspondencia")))
        self.assertEqual("VARCHAR", met["tipo_siafi_parquet"])
        with duckdb.connect(str(self.base / "etl.db"), read_only=True) as db:
            for tabela in ("municipios_complementares", "municipios_consolidados"):
                self.assertEqual("VARCHAR", db.execute(f"SELECT typeof(siafi_id) FROM {tabela} LIMIT 1").fetchone()[0])
            self.assertEqual([(11, "0001"), (22, "0401"), (33, "1234"), (44, None)],
                             db.execute("SELECT id_municipio, siafi_id FROM municipios_consolidados ORDER BY 1").fetchall())
        self.assertEqual(["0001", "0401", "1234"],
                         pd.read_csv(proc, dtype={"siafi_id": "string"})["siafi_id"].tolist())

    def test_perda_zeros_e_ausencia_bloqueiam_promocao(self):
        ibge, proc = csv_processados(self.base)
        raw = self.base / "raw.csv"
        complemento((11,)).to_csv(raw, index=False)
        anterior = proc.read_bytes()
        for alterado in (anterior.replace(b"0001", b"1"),
                         anterior.replace(b"11,Cidade 11", b"33,Cidade 33")):
            proc.write_bytes(alterado)
            with self.assertRaises(quality.QualityError):
                load.carregar_dados(ibge, proc, self.base / "etl.db",
                                    self.base / "curated" / "c",
                                    caminho_raw_complementares=raw)
            self.assertFalse((self.base / "etl.db").exists())

    def test_nulo_opcional_preservado_nas_quatro_camadas(self):
        ibge, proc = csv_processados(self.base)
        raw = self.base / "raw.csv"
        dados = complemento((11,))
        dados["siafi_id"] = pd.NA
        dados.to_csv(raw, index=False)
        transform.transformar_municipios_complementares(raw, proc)
        met = load.carregar_dados(ibge, proc, self.base / "etl.db", self.base / "curated" / "c",
                                  caminho_raw_complementares=raw)
        self.assertEqual(0, met["siafi_raw_processed_diferencas"])
        with duckdb.connect(str(self.base / "etl.db"), read_only=True) as db:
            self.assertEqual(1, db.execute("SELECT COUNT(*) FROM municipios_complementares "
                                            "WHERE siafi_id IS NULL").fetchone()[0])
            self.assertEqual(2, db.execute("SELECT COUNT(*) FROM municipios_consolidados "
                                            "WHERE siafi_id IS NULL").fetchone()[0])
        self.assertEqual({"ida": 0, "volta": 0}, met["duckdb_parquet_diferencas"])

    def test_tokens_nao_sao_convertidos_em_nulo_implicitamente(self):
        raw = self.base / "raw.csv"
        proc = self.base / "proc.csv"
        for valor in ("NULL", "NA"):
            with self.subTest(valor=valor):
                dados = complemento((11,))
                dados["siafi_id"] = valor
                dados.to_csv(raw, index=False)
                with self.assertRaises(RuntimeError) as erro:
                    transform.transformar_municipios_complementares(raw, proc)
                self.assertIsInstance(erro.exception.__cause__, quality.QualityError)
                self.assertFalse(proc.exists())

    def test_bytes_http_e_hash(self):
        corpo = ("  " + json.dumps([registro_ibge(11)], ensure_ascii=False) + "\n").encode()
        class Resposta:
            content = corpo
            url = "https://final.invalid/ibge"
            status_code = 200
            def raise_for_status(self):
                pass
            def json(self):
                return json.loads(self.content)
        destino = self.base / "raw" / "ibge.json"
        met = {}
        with patch.object(extract.requests, "get", return_value=Resposta()):
            extract.extrair_municipios_ibge(destino, met)
        self.assertEqual(corpo, destino.read_bytes())
        self.assertEqual(hashlib.sha256(corpo).hexdigest(), met["sha256_raw"])
        self.assertEqual(len(corpo), met["bytes_raw"])
        self.assertEqual(200, met["http_status"])
        self.assertEqual(Resposta.url, met["url_final"])

    def test_isolamento_e_evidencia_falha(self):
        with patch.dict(config.__dict__, config.__dict__.copy()):
            run_isolated.configurar_isolamento(self.base / "isolado")
            self.assertTrue(str(config.DUCKDB_PATH).startswith(str(self.base)))
            self.assertTrue(str(config.MUNICIPIOS_IBGE_RAW_PATH).startswith(str(self.base)))
            self.assertTrue(str(config.MUNICIPIOS_CONSOLIDADOS_PARQUET_PATH).startswith(str(self.base)))
        from test_quality_pipeline import main
        pasta = self.base / "staging"
        pasta.mkdir()
        with self.assertRaisesRegex(ValueError, "simulada"):
            with main._staging(pasta, True) as evidencias:
                (evidencias / "raw.csv").write_text("evidencia", encoding="utf-8")
                raise ValueError("simulada")
        self.assertEqual("evidencia", (evidencias / "raw.csv").read_text(encoding="utf-8"))
