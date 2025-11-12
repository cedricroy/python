import pandas as pd
import os

def excel_to_postgres_sql(excel_path, schema="public", table_suffix="", output_sql_path=None):

    xls = pd.ExcelFile(excel_path)
    sql_statements = []

    for sheet_name in xls.sheet_names:
        df = pd.read_excel(excel_path, sheet_name=sheet_name)
        table_name = f"{sheet_name.lower().replace(' ', '_')}{table_suffix}"

        print(f"🔹 Traitement feuille : {sheet_name} → table {schema}.{table_name}")

        create_stmt = f'CREATE TABLE "{schema}"."{table_name}" (\n'
        for col, dtype in zip(df.columns, df.dtypes):
            if "int" in str(dtype):
                sql_type = "INTEGER"
            elif "float" in str(dtype):
                sql_type = "DOUBLE PRECISION"
            elif "datetime" in str(dtype):
                sql_type = "TIMESTAMP"
            else:
                sql_type = "TEXT"
            create_stmt += f'    "{col}" {sql_type},\n'
        create_stmt = create_stmt.rstrip(",\n") + "\n);\n"
        sql_statements.append(create_stmt)

        for _, row in df.iterrows():
            values = []
            for val in row:
                if pd.isna(val):
                    values.append("NULL")
                elif isinstance(val, str):
                    val = val.replace("'", "''")
                    values.append(f"'{val}'")
                elif isinstance(val, pd.Timestamp):
                    values.append(f"'{val.strftime('%Y-%m-%d %H:%M:%S')}'")
                else:
                    values.append(str(val))
            insert_stmt = f'INSERT INTO "{schema}"."{table_name}" ("' + '", "'.join(df.columns) + f'") VALUES ({", ".join(values)});'
            sql_statements.append(insert_stmt)

        sql_statements.append("")  

    if output_sql_path is None:
        base_name = os.path.splitext(os.path.basename(excel_path))[0]
        output_sql_path = f"{base_name}_all_tables.sql"

    with open(output_sql_path, "w", encoding="utf-8") as f:
        f.write("\n".join(sql_statements))

    print(f"Fichier SQL PostgreSQL généré : {output_sql_path}")

if __name__ == "__main__":
    excel_to_postgres_sql(
        "fichier.xlsx",
        schema="schema_postgresql",
        table_suffix="_suffixe",
        output_sql_path="fichier.sql"
    )
