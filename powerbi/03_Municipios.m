// Consulta Power Query: Municipios (habilitar carregamento).
// LEFT JOIN apenas nas chaves: valor opcional nulo não significa falta de match.
let
    Juncao = Table.NestedJoin(BaseParquet, {"id_municipio"},
        ChavesComplementares, {"id_municipio"}, "chaves", JoinKind.LeftOuter),
    Flag = Table.AddColumn(Juncao, "tem_complemento",
        each not Table.IsEmpty([chaves]), type logical),
    Resultado = Table.RemoveColumns(Flag, {"chaves"}),
    // Comparar ANTES de carregar no VertiPaq: o dicionário textual do modelo
    // pode substituir grafias que diferem só por caixa, alterando DAX EXACT.
    ComDivergencia = Table.AddColumn(Resultado, "nome_divergente", each
        if [tem_complemento] and
            [municipio] <> null and [municipio_complementar] <> null
        then not Comparer.Equals(Comparer.Ordinal,
            [municipio], [municipio_complementar])
        else null, type nullable logical)
in
    ComDivergencia
