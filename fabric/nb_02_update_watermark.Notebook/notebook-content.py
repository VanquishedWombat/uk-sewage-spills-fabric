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

# PARAMETERS CELL ********************

new_watermark = ""

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

if not new_watermark:
    raise ValueError("No watermark was passed in. Run this from the pipeline.")

spark.sql(f"""
    UPDATE control.watermark
    SET last_modified = '{new_watermark}',
        updated_at = current_timestamp()
    WHERE source_table = 'dbo.overflow_return'
""")

spark.sql("SELECT * FROM control.watermark").show(truncate=False)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
