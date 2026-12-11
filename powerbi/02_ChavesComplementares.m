// Consulta Power Query: ChavesComplementares (desabilitar carregamento).
// Parâmetro texto pArquivoComplementar = processed/municipios_complementares_tratados.csv
// da MESMA coleta da pasta Parquet. CSV lido como texto ANTES de tipar IDs;
// não usar este arquivo para converter siafi_id em número.
let
    Fonte = Csv.Document(File.Contents(pArquivoComplementar),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    IDsTexto = Table.SelectColumns(Cabecalho, {"id_municipio"}),
    IDs = Table.TransformColumnTypes(IDsTexto, {{"id_municipio", Int64.Type}}),
    Validado = if Table.RowCount(IDs) = 0 or
        List.Contains(IDs[id_municipio], null) or
        Table.RowCount(Table.Distinct(IDs, {"id_municipio"})) <> Table.RowCount(IDs)
        then error "Fonte complementar vazia ou ID nulo/duplicado"
        else IDs
in
    Validado
