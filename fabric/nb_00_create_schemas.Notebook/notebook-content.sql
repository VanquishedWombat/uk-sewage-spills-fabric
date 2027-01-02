-- Fabric notebook source

-- METADATA ********************

-- META {
-- META   "kernel_info": {
-- META     "name": "synapse_pyspark"
-- META   },
-- META   "dependencies": {
-- META     "lakehouse": {
-- META       "default_lakehouse": "036d71de-bbd0-42e3-9a3f-5202e5401d0e",
-- META       "default_lakehouse_name": "uk_sewage_spills",
-- META       "default_lakehouse_workspace_id": "c7706707-48bf-4be7-bb63-435f336eb92d",
-- META       "known_lakehouses": [
-- META         {
-- META           "id": "036d71de-bbd0-42e3-9a3f-5202e5401d0e"
-- META         }
-- META       ]
-- META     }
-- META   }
-- META }

-- MARKDOWN ********************

-- # Make the schemas
-- 
-- Can do this by hand but if we use a notebook then it gets stored in the repo.

-- CELL ********************

-- MAGIC %%pyspark
-- MAGIC for schema in ["bronze", "silver", "gold"]:
-- MAGIC     spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema}")
-- MAGIC 
-- MAGIC spark.sql("SHOW SCHEMAS").show()


-- METADATA ********************

-- META {
-- META   "language": "python",
-- META   "language_group": "synapse_pyspark"
-- META }
