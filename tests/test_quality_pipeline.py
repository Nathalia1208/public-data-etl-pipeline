"""Testes sintéticos: nenhum download nem acesso a data/ ou logs/ do projeto."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import duckdb
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

def _sem_rede(*args, **kwargs):
    raise AssertionError("Acesso HTTP real proibido na suíte offline")


# Bloqueia o transporte HTTP mesmo se um teste esquecer de simular requests.get.
# Os mocks de requests.get em cada cenário continuam funcionando.
_bloqueio_http = patch.object(requests.sessions.Session, "request", side_effect=_sem_rede)
_bloqueio_http.start()

import extract
import load
import main
import quality
import transform


def diretorio_temporario():
    """Usa o diretório de testes aprovado quando disponível, sem fixar SO."""
    aprovado = Path(tempfile.gettempdir()) / "opencode"
    return aprovado if aprovado.is_dir() else None


def registro_ibge(id_municipio=11, nome="Cidade", uf="Estado", sigla="EX", regiao="Região"):
    return {
        "id": id_municipio, "nome": nome,
        "regiao-imediata": {"nome": "Imediata", "regiao-intermediaria": {
            "nome": "Intermediária", "UF": {"nome": uf, "sigla": sigla,
                                          "regiao": {"nome": regiao}}}},
    }


def complemento(ids=(11,)):
    return pd.DataFrame([{"codigo_ibge": item, "nome": f"Cidade {item}",
                          "capital": 0, "codigo_uf": 1, "siafi_id": "0001",
                          "ddd": 11, "fuso_horario": "UTC-3"} for item in ids],
                        columns=["codigo_ibge", "nome", "capital", "codigo_uf",
                                 "siafi_id", "ddd", "fuso_horario"])


def csv_processados(base: Path, ids_ibge=(11, 22), ids_comp=(11,)):
    ibge = base / "ibge.csv"
    comp = base / "comp.csv"
    ibge_rows = [{"id_municipio": i, "municipio": f"Cidade {i}",
                  "regiao_imediata": "Imediata", "regiao_intermediaria": "Intermediária",
                  "uf": "Estado", "sigla_uf": "EX", "regiao": "Região"}
                 for i in ids_ibge]
    pd.DataFrame(ibge_rows, columns=quality.COLUNAS_IBGE).to_csv(ibge, index=False)
    complemento(ids_comp).rename(columns={"codigo_ibge": "id_municipio",
                                         "nome": "municipio_complementar"}).to_csv(comp, index=False)
    return ibge, comp


class TestesQualidade(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory(dir=diretorio_temporario())
        self.addCleanup(self.pasta.cleanup)
        self.base = Path(self.pasta.name)
        for modulo in (extract, load, main, transform):
            log = patch.object(modulo, "logger", Mock())
            log.start()
            self.addCleanup(log.stop)

    def test_dados_validos_e_atributos_opcionais(self):
        ibge, comp = csv_processados(self.base)
        dados = pd.read_csv(ibge, dtype={"id_municipio": "string"})
        self.assertEqual(2, len(quality.validar_municipios(dados, "IBGE", ibge=True)))
        c = pd.read_csv(comp, dtype={"id_municipio": "string", "siafi_id": "string"})
        c.loc[0, "capital"] = None
        metricas = {}
        quality.validar_municipios(c, "complementar", ibge=False, metricas=metricas)
        self.assertEqual(1, metricas["atributos_complementares_nulos"]["capital"])

    def test_fonte_vazia(self):
        with self.assertRaisesRegex(quality.QualityError, "vazia"):
            quality.validar_municipios(pd.DataFrame(columns=quality.COLUNAS_IBGE), "IBGE", ibge=True)

    def test_coluna_obrigatoria_ausente(self):
        ibge, _ = csv_processados(self.base)
        dados = pd.read_csv(ibge).drop(columns="sigla_uf")
        with self.assertRaisesRegex(quality.QualityError, "sigla_uf"):
            quality.validar_municipios(dados, "IBGE", ibge=True)

    def test_id_nulo(self):
        ibge, _ = csv_processados(self.base)
        dados = pd.read_csv(ibge, dtype={"id_municipio": "string"})
        dados.loc[0, "id_municipio"] = pd.NA
        metricas = {}
        with self.assertRaises(quality.QualityError):
            quality.validar_municipios(dados, "IBGE", ibge=True, metricas=metricas)
        self.assertEqual(1, metricas["ids_invalidos"])

    def test_id_nao_conversivel_e_decimal(self):
        ibge, _ = csv_processados(self.base)
        dados = pd.read_csv(ibge, dtype={"id_municipio": "string"})
        for valor in ("abc", "11.0", "", "9223372036854775808"):
            with self.subTest(valor=valor):
                dados.loc[0, "id_municipio"] = valor
                with self.assertRaises(quality.QualityError):
                    quality.validar_municipios(dados, "IBGE", ibge=True)

    def test_tipo_incompativel_no_id(self):
        ibge, _ = csv_processados(self.base)
        dados = pd.read_csv(ibge)
        for valor in (11.0, True, [11], {"id": 11}):
            with self.subTest(valor=valor):
                atual = dados.copy().astype({"id_municipio": "object"})
                atual.at[0, "id_municipio"] = valor
                with self.assertRaises(quality.QualityError):
                    quality.validar_municipios(atual, "IBGE", ibge=True)

    def test_duplicado_ibge(self):
        ibge, _ = csv_processados(self.base, ids_ibge=(11, 11))
        with self.assertRaisesRegex(quality.QualityError, "duplicados") as erro:
            quality.validar_municipios(pd.read_csv(ibge, dtype={"id_municipio": "string"}),
                                       "IBGE", ibge=True)
        self.assertEqual([11], erro.exception.detalhes["amostra_ids"])

    def test_duplicado_complementar(self):
        _, comp = csv_processados(self.base, ids_comp=(11, 11))
        with self.assertRaisesRegex(quality.QualityError, "duplicados"):
            quality.validar_municipios(pd.read_csv(comp, dtype={"id_municipio": "string"}),
                                       "complementar", ibge=False)

    def test_geografia_nula_ou_vazia(self):
        ibge, _ = csv_processados(self.base)
        dados = pd.read_csv(ibge, dtype={"id_municipio": "string"})
        for coluna, valor in (("uf", None), ("municipio", "  "),
                              ("sigla_uf", ""), ("regiao", None)):
            with self.subTest(coluna=coluna):
                atual = dados.copy()
                atual.loc[0, coluna] = valor
                with self.assertRaisesRegex(quality.QualityError, "geográficos"):
                    quality.validar_municipios(atual, "IBGE", ibge=True)

    def test_transformacao_nao_substitui_csv_valido(self):
        raw, saida = self.base / "raw.json", self.base / "antigo.csv"
        saida.write_text("conteudo anterior", encoding="utf-8")
        raw.write_text(json.dumps([registro_ibge(11), registro_ibge(11)]), encoding="utf-8")
        with self.assertRaises(RuntimeError):
            transform.transformar_municipios(raw, saida)
        self.assertEqual("conteudo anterior", saida.read_text(encoding="utf-8"))

    def test_download_vazio_nao_substitui_arquivo_raw_anterior(self):
        destino = self.base / "raw.csv"
        destino.write_bytes(b"csv anterior")
        class RespostaVazia:
            content = b""
            def raise_for_status(self):
                return None
        with patch.object(extract.requests, "get", return_value=RespostaVazia()):
            with self.assertRaises(RuntimeError):
                extract.baixar_csv("https://exemplo.invalid/csv", destino, "teste")
        self.assertEqual(b"csv anterior", destino.read_bytes())

    def test_join_com_match_e_sem_match_e_complementar_exclusivo(self):
        ibge, comp = csv_processados(self.base, ids_comp=(11, 33))
        metricas = load.carregar_dados(ibge, comp, self.base / "etl.db",
                                       self.base / "curated" / "municipios_consolidados")
        self.assertEqual(2, metricas["total_registros_consolidados"])
        self.assertEqual(2, metricas["ids_distintos_consolidados"])
        self.assertEqual(1, metricas["sem_correspondencia"])
        self.assertEqual(1, metricas["complementares_sem_ibge"])
        self.assertEqual(.5, metricas["taxa_cobertura"])
        with duckdb.connect(str(self.base / "etl.db"), read_only=True) as banco:
            self.assertEqual(1, banco.execute(
                "SELECT COUNT(*) FROM municipios_consolidados "
                "WHERE id_municipio = 22 AND capital IS NULL"
            ).fetchone()[0])

    def test_multiplicacao_de_linhas_bloqueada_no_sql(self):
        with duckdb.connect(":memory:") as banco:
            banco.execute("CREATE TABLE municipios_ibge AS SELECT * FROM "
                          "(VALUES (11,'C','I','M','U','EX','R')) "
                          "t(id_municipio,municipio,regiao_imediata,regiao_intermediaria,uf,sigla_uf,regiao)")
            banco.execute("CREATE TABLE municipios_complementares AS SELECT * FROM "
                          "(VALUES (11,'C',0,1,1,11,'UTC'), (11,'C',0,1,1,11,'UTC')) "
                          "t(id_municipio,municipio_complementar,capital,codigo_uf,siafi_id,ddd,fuso_horario)")
            with self.assertRaisesRegex(quality.QualityError, "multiplicou"):
                load.integrar_municipios(banco, {"total_municipios_ibge": 1})

    def test_preflight_impede_substituicao_do_duckdb_e_parquet(self):
        ibge, comp = csv_processados(self.base)
        db = self.base / "etl.db"
        parquet = self.base / "curated" / "municipios_consolidados"
        load.carregar_dados(ibge, comp, db, parquet)
        anterior = {p.relative_to(parquet): p.read_bytes() for p in parquet.rglob("*.parquet")}
        comp.write_text(comp.read_text(encoding="utf-8") + "11,C,0,1,1,11,UTC-3\n", encoding="utf-8")
        with self.assertRaises(quality.QualityError):
            load.carregar_dados(ibge, comp, db, parquet)
        self.assertEqual(anterior, {p.relative_to(parquet): p.read_bytes()
                                    for p in parquet.rglob("*.parquet")})
        with duckdb.connect(str(db), read_only=True) as banco:
            self.assertEqual(2, banco.execute("SELECT COUNT(*) FROM municipios_consolidados").fetchone()[0])

    def test_reexecucao_substitui_particao_antiga_em_diretorio_isolado(self):
        ibge, comp = csv_processados(self.base)
        db = self.base / "etl.db"
        parquet = self.base / "curated" / "municipios_consolidados"
        load.carregar_dados(ibge, comp, db, parquet)
        self.assertEqual({"sigla_uf=EX"}, {p.name for p in parquet.iterdir()})
        dados = pd.read_csv(ibge)
        dados["sigla_uf"] = "YZ"
        dados.to_csv(ibge, index=False)
        load.carregar_dados(ibge, comp, db, parquet)
        self.assertEqual({"sigla_uf=YZ"}, {p.name for p in parquet.iterdir()})

    def test_erro_na_promocao_do_banco_restaura_parquet_anterior(self):
        ibge, comp = csv_processados(self.base)
        db = self.base / "etl.db"
        parquet = self.base / "curated" / "municipios_consolidados"
        load.carregar_dados(ibge, comp, db, parquet)
        anterior = {p.relative_to(parquet): p.read_bytes() for p in parquet.rglob("*.parquet")}
        real_replace = load.os.replace
        def falhar_no_banco(origem, destino):
            if Path(destino) == db:
                raise OSError("falha simulada na promoção do banco")
            return real_replace(origem, destino)
        with patch.object(load.os, "replace", side_effect=falhar_no_banco):
            with self.assertRaises(load.LoadError):
                load.carregar_dados(ibge, comp, db, parquet)
        self.assertEqual(anterior, {p.relative_to(parquet): p.read_bytes()
                                    for p in parquet.rglob("*.parquet")})
        with duckdb.connect(str(db), read_only=True) as banco:
            self.assertEqual(2, banco.execute("SELECT COUNT(*) FROM municipios_consolidados").fetchone()[0])

    def test_json_lines_sucesso_e_falha_na_orquestracao(self):
        raw = [registro_ibge(11), registro_ibge(22)]
        class Resposta:
            def __init__(self, conteudo, ibge=False):
                self.content = conteudo
                self._ibge = ibge
            def raise_for_status(self):
                return None
            def json(self):
                return raw
        def executar(complementar):
            def resposta(url, timeout):
                return Resposta(json.dumps(raw).encode() if "ibge.gov.br" in url
                                else complementar.to_csv(index=False).encode())
            with patch.object(extract.requests, "get", side_effect=resposta):
                main.executar_pipeline(publicar=False)

        patches = [patch.object(main, chave, self.base / caminho) for chave, caminho in {
            "PROCESSED_PATH": "processed", "LOGS_PATH": "logs",
            "MUNICIPIOS_IBGE_RAW_PATH": "raw/ibge.json",
            "MUNICIPIOS_COMPLEMENTARES_RAW_PATH": "raw/comp.csv",
            "MUNICIPIOS_IBGE_PROCESSED_PATH": "processed/ibge.csv",
            "MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH": "processed/comp.csv",
        }.items()]
        patches += [patch.object(load, "DUCKDB_PATH", self.base / "etl.db"),
                     patch.object(load, "MUNICIPIOS_CONSOLIDADOS_PARQUET_PATH",
                                  self.base / "curated" / "consolidado"),
                    patch.object(main, "configurar_logger")]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        executar(complemento((11,)))
        antes = (self.base / "processed" / "ibge.csv").read_bytes()
        with self.assertRaises(RuntimeError):
            executar(complemento((11, 11)))
        with self.assertRaises(RuntimeError):
            executar(complemento(("invalido",)))
        with patch.object(main, "extrair_municipios_ibge", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                executar(complemento((11,)))
        self.assertEqual(antes, (self.base / "processed" / "ibge.csv").read_bytes())
        linhas = [json.loads(l) for l in (self.base / "logs" / "execucoes.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(["sucesso", "falha", "falha", "interrompida"],
                         [l["status"] for l in linhas])
        self.assertEqual(1, linhas[0]["carga"]["sem_correspondencia"])
        self.assertIsNone(linhas[1]["carga"]["total_registros_consolidados"])
        self.assertEqual(1, linhas[1]["transformacao"]["complementares"]["ids_duplicados"])
        self.assertTrue(linhas[1]["erros"][0]["detalhes"]["amostra_ids"])
        self.assertEqual(1, linhas[2]["transformacao"]["complementares"]["ids_invalidos"])
        self.assertIsNone(linhas[3]["extracao"]["ibge"]["registros"])
        self.assertNotEqual(linhas[0]["id_execucao"], linhas[1]["id_execucao"])


if __name__ == "__main__":
    unittest.main()
