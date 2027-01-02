# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "036d71de-bbd0-42e3-9a3f-5202e5401d0e",
# META       "default_lakehouse_name": "uk_sewage_spills",
# META       "default_lakehouse_workspace_id": "c7706707-48bf-4be7-bb63-435f336eb92d",
# META       "known_lakehouses": [
# META         {
# META           "id": "036d71de-bbd0-42e3-9a3f-5202e5401d0e"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

SOURCE_TABLE = "dbo.overflow_return"
START_WATERMARK = "2026-12-31T09:58:59.628"

spark.sql("CREATE SCHEMA IF NOT EXISTS control")

spark.sql("""
    CREATE TABLE IF NOT EXISTS control.watermark (
        source_table  STRING,
        last_modified STRING,
        updated_at    TIMESTAMP
    ) USING DELTA
""")

# Add the starting row only if this table has no watermark yet
spark.sql(f"""
    MERGE INTO control.watermark AS t
    USING (SELECT '{SOURCE_TABLE}' AS source_table,
                  '{START_WATERMARK}' AS last_modified) AS s
    ON t.source_table = s.source_table
    WHEN NOT MATCHED THEN
        INSERT (source_table, last_modified, updated_at)
        VALUES (s.source_table, s.last_modified, current_timestamp())
""")

spark.sql("SELECT * FROM control.watermark").show(truncate=False)
spark.sql("SELECT MAX(ModifiedDate) AS bronze_max FROM bronze.overflow_return").show(truncate=False)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
