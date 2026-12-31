USE uk_sewage_data;
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;

UPDATE r
SET spill_count = c.original_spill_count
FROM dbo.overflow_return AS r
JOIN dbo.overflow_return_correction AS c
    ON c.overflow_return_id = r.overflow_return_id;

DROP TABLE dbo.overflow_return_correction;

COMMIT;