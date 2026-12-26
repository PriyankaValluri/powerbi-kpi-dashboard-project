// Power Query (M) cleaning steps for the sales file.
// In Power BI Desktop: Transform data -> Advanced Editor -> paste this,
// then change the file path to where sales.csv is on your machine.
// The same type checks apply to products.csv, stores.csv and targets.csv.

let
    // 1. Read the CSV. Encoding 65001 is UTF-8.
    Source = Csv.Document(
        File.Contents("C:\data\sales.csv"),
        [Delimiter = ",", Columns = 10, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),

    // 2. Promote the first row to headers.
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    // 3. Set proper types. This step matters: if order_date stays text,
    //    the date table relationship and time intelligence break.
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text},
        {"order_date", type date},
        {"product_id", type text},
        {"store_id", type text},
        {"customer_id", type text},
        {"quantity", Int64.Type},
        {"unit_price", type number},
        {"unit_cost", type number},
        {"discount_pct", type number},
        {"is_return", Int64.Type}
    }),

    // 4. Trim text keys so " P001" and "P001" do not become two products.
    Trimmed = Table.TransformColumns(Typed, {
        {"product_id", Text.Trim, type text},
        {"store_id", Text.Trim, type text},
        {"customer_id", Text.Trim, type text}
    }),

    // 5. Drop exact duplicate rows and rows with no order id.
    Deduped = Table.Distinct(Trimmed),
    Cleaned = Table.SelectRows(Deduped, each [order_id] <> null and [order_id] <> "")
in
    Cleaned
