// Consulta Power Query: ControleQualidade (habilitar carregamento).
// UMA linha por ID no universo das duas fontes, sem relacionamento físico
// com Municipios: 'so_complementar' não tem UF no IBGE para receber filtro.
let
    IBGE = Table.SelectColumns(Municipios,
        {"id_municipio", "sigla_uf", "tem_complemento"}),
    SituacaoIBGE = Table.AddColumn(IBGE, "status_chave",
        each if [tem_complemento] then "ambas" else "so_ibge", type text),
    Esquerda = Table.RemoveColumns(SituacaoIBGE, {"tem_complemento"}),
    SoComplementar = Table.NestedJoin(ChavesComplementares,
        {"id_municipio"}, BaseParquet, {"id_municipio"},
        "ibge", JoinKind.LeftAnti),
    SemJuncao = Table.RemoveColumns(SoComplementar, {"ibge"}),
    SemUF = Table.AddColumn(SemJuncao, "sigla_uf", each null, type nullable text),
    Direita = Table.AddColumn(SemUF, "status_chave",
        each "so_complementar", type text),
    Resultado = Table.Combine({Esquerda, Direita})
in
    Resultado
