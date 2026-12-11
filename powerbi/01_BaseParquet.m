// Consulta Power Query: BaseParquet (desabilitar carregamento).
// Crie antes o parâmetro de texto pPastaParquet apontando para a pasta local
// curated/municipios_consolidados da MESMA coleta usada no CSV complementar.
// NÃO colocar um caminho pessoal real neste arquivo público.
let
    Arquivos = Folder.Files(pPastaParquet),
    Parquets = Table.SelectRows(Arquivos,
        each Text.Lower([Extension]) = ".parquet"),
    ComUF = Table.AddColumn(Parquets, "sigla_uf", each
        let
            Partes = Text.Split(
                Text.Replace([Folder Path], Character.FromNumber(92), "/"), "/"),
            Particoes = List.Select(Partes, each Text.StartsWith(_, "sigla_uf="))
        in
            if List.Count(Particoes) <> 1 then
                error "Parquet sem exatamente uma partição sigla_uf=..."
            else Text.AfterDelimiter(Particoes{0}, "="), type text),
    Colunas = {"id_municipio", "municipio", "municipio_complementar",
        "regiao_imediata", "regiao_intermediaria", "uf", "regiao",
        "capital", "codigo_uf", "siafi_id", "ddd", "fuso_horario"},
    Conteudo = Table.AddColumn(ComUF, "dados", each Parquet.Document([Content])),
    Expandido = Table.ExpandTableColumn(Conteudo, "dados", Colunas, Colunas),
    Selecionado = Table.SelectColumns(Expandido, List.Combine({Colunas, {"sigla_uf"}})),
    Tipado = Table.TransformColumnTypes(Selecionado, {
        {"id_municipio", Int64.Type}, {"capital", Int64.Type},
        {"codigo_uf", Int64.Type}, {"ddd", Int64.Type},
        {"municipio", type text}, {"municipio_complementar", type text},
        {"regiao_imediata", type text}, {"regiao_intermediaria", type text},
        {"uf", type text}, {"regiao", type text}, {"sigla_uf", type text},
        {"siafi_id", type text}, {"fuso_horario", type text}
    }),
    Validado = if Table.RowCount(Tipado) = 0 or
        List.Contains(Tipado[id_municipio], null) or
        List.Contains(Tipado[sigla_uf], null) or
        Table.RowCount(Table.Distinct(Tipado, {"id_municipio"})) <> Table.RowCount(Tipado)
        then error "Parquet vazio, partição ausente ou ID nulo/duplicado"
        else Tipado
in
    Validado
