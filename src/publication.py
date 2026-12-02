"""Seleção local de gerações validadas; não é uma transação entre filesystem e leitores."""

import json
import os
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID, uuid4


class PublicationError(RuntimeError):
    """Geração inválida, publicador ocupado ou referência inacessível."""


def _id(valor):
    try:
        if str(UUID(valor)) != valor:
            raise ValueError("UUID não canônico")
    except (TypeError, ValueError, AttributeError) as erro:
        raise PublicationError("Identificador de geração inválido") from erro
    return valor


@contextmanager
def bloqueio(dados: Path):
    """Lock exclusivo local; um lock órfão exige investigação manual."""
    dados.mkdir(parents=True, exist_ok=True)
    caminho = dados / "publisher.lock"
    token = str(uuid4())
    try:
        fd = os.open(caminho, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as erro:
        raise PublicationError(f"Publicador ocupado; investigar lock {caminho}") from erro
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
            json.dump({"pid": os.getpid(), "token": token}, arquivo)
        yield
    finally:
        # Nunca remover um lock que não seja exatamente o desta tentativa.
        try:
            if json.loads(caminho.read_text(encoding="utf-8"))["token"] == token:
                caminho.unlink()
        except (OSError, ValueError, KeyError):
            pass


def criar_geracao(dados: Path, run_id: str) -> Path:
    _id(run_id)
    pasta = dados / "generations" / run_id
    pasta.parent.mkdir(parents=True, exist_ok=True)
    pasta.mkdir()  # Nunca reutilizar/sobrescrever uma execução anterior.
    return pasta


def _arquivos(pasta: Path):
    if pasta.is_symlink() or (pasta.parent).is_symlink():
        raise PublicationError("Geração contém link simbólico")
    obrigatorios = {
        "raw/municipios_ibge.json", "raw/municipios_complementares.csv",
        "processed/municipios_tratados.csv", "processed/municipios_complementares_tratados.csv",
        "etl.db", "logs/execucoes.jsonl",
    }
    arquivos = {}
    for arquivo in pasta.rglob("*"):
        if arquivo.is_symlink():
            raise PublicationError("Geração contém link simbólico")
        if arquivo.is_file() and arquivo.name != "manifest.json":
            relativo = arquivo.relative_to(pasta).as_posix()
            arquivos[relativo] = {"bytes": arquivo.stat().st_size,
                                  "sha256": sha256(arquivo.read_bytes()).hexdigest()}
    if not obrigatorios.issubset(arquivos) or not any(
        nome.startswith("curated/municipios_consolidados/") and nome.endswith(".parquet")
        for nome in arquivos
    ) or any(arquivos[nome]["bytes"] == 0 for nome in obrigatorios):
        raise PublicationError("Geração incompleta ou vazia")
    return arquivos


def escrever_manifesto(pasta: Path, registro: dict) -> None:
    """JSONL guarda os detalhes completos; manifesto indexa sem duplicar todo o registro."""
    dados = {"schema": 1, "run_id": _id(pasta.name), "status": "validada",
             "inicio_utc": registro["inicio_utc"], "fim_utc": registro["fim_utc"],
             "origem": registro["origem"], "metricas": registro["carga"],
             "proveniencia": "logs/execucoes.jsonl", "arquivos": _arquivos(pasta)}
    with (pasta / "manifest.json").open("x", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2, default=str)


def validar_geracao(dados: Path, run_id: str) -> Path:
    pasta = dados / "generations" / _id(run_id)
    try:
        manifesto = json.loads((pasta / "manifest.json").read_text(encoding="utf-8"))
        if (manifesto["schema"] != 1 or manifesto["run_id"] != run_id
                or manifesto["status"] != "validada"
                or manifesto["proveniencia"] != "logs/execucoes.jsonl"
                or manifesto["arquivos"] != _arquivos(pasta)):
            raise PublicationError("Manifesto ou arquivos divergentes")
    except (OSError, ValueError, KeyError, TypeError) as erro:
        raise PublicationError("Geração incompleta ou manifesto inválido") from erro
    return pasta


def _trocar_atual(dados: Path, run_id: str) -> None:
    temporario = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8", dir=dados, prefix="current-",
                                suffix=".tmp", delete=False) as arquivo:
            temporario = Path(arquivo.name)
            json.dump({"run_id": run_id, "manifest": f"generations/{run_id}/manifest.json"}, arquivo)
            arquivo.flush()
            os.fsync(arquivo.fileno())
        os.replace(temporario, dados / "current.json")
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)


def publicar(dados: Path, run_id: str) -> Path:
    """Sob bloqueio: validar antes da única troca da referência."""
    pasta = validar_geracao(dados, run_id)
    _trocar_atual(dados, run_id)
    return pasta


def referencia_aponta(dados: Path, run_id: str) -> bool:
    """Diagnóstico pós-troca sem alterar arquivos da geração."""
    try:
        return json.loads((dados / "current.json").read_text(encoding="utf-8")) == {
            "run_id": _id(run_id), "manifest": f"generations/{run_id}/manifest.json"
        }
    except (OSError, ValueError, TypeError, PublicationError):
        return False


def atual(dados: Path) -> Path:
    """Leitores resolvem uma vez e usam apenas caminhos desta geração."""
    try:
        referencia = json.loads((dados / "current.json").read_text(encoding="utf-8"))
        run_id = _id(referencia["run_id"])
        if referencia != {"run_id": run_id,
                          "manifest": f"generations/{run_id}/manifest.json"}:
            raise PublicationError("Referência inválida")
        return validar_geracao(dados, run_id)
    except (OSError, ValueError, KeyError, TypeError) as erro:
        raise PublicationError("current.json ausente ou inválido") from erro


def selecionar_anterior(dados: Path, run_id: str) -> Path:
    """Retorno explícito a uma geração existente e novamente verificada."""
    with bloqueio(dados):
        return publicar(dados, run_id)


if __name__ == "__main__":
    import argparse
    from config import DATA_DIR
    parser = argparse.ArgumentParser(description="Consulta ou seleciona geração validada")
    parser.add_argument("--selecionar", metavar="RUN_ID", help="selecionar geração antiga validada")
    args = parser.parse_args()
    print(selecionar_anterior(DATA_DIR, args.selecionar) if args.selecionar else atual(DATA_DIR))
