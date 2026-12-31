USE uk_sewage_data;
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;

CREATE TABLE dbo.overflow_return_correction (
    overflow_return_id    int           NOT NULL PRIMARY KEY,
    original_spill_count  nvarchar(500) NOT NULL,
    corrected_spill_count nvarchar(500) NOT NULL
);

-- Simulated revision: 10 Anglian 2024 rows, each with 5 spills added
INSERT INTO dbo.overflow_return_correction
SELECT TOP (10)
       overflow_return_id,
       spill_count,
       CONVERT(nvarchar(500), TRY_CONVERT(int, spill_count) + 5)
FROM dbo.overflow_return
WHERE source_year = 2024
  AND source_sheet = 'Anglian Water 2024'
  AND TRY_CONVERT(int, spill_count) > 0
ORDER BY overflow_return_id;

UPDATE r
SET spill_count = c.corrected_spill_count
FROM dbo.overflow_return AS r
JOIN dbo.overflow_return_correction AS c
    ON c.overflow_return_id = r.overflow_return_id;

COMMIT;