-- SIMULATED correction, for testing the incremental load.
-- These are not real Environment Agency figures.
-- Run only after the first full load into bronze.
-- Reverse it with undo_correction.sql.

USE uk_sewage_data;
GO

IF OBJECT_ID('dbo.correction_log', 'U') IS NULL
    CREATE TABLE dbo.correction_log
    (
        correction_id      int IDENTITY(1,1) PRIMARY KEY,
        overflow_return_id int           NOT NULL,
        old_spill_count    nvarchar(100) NULL,
        new_spill_count    nvarchar(100) NULL,
        applied_at         datetime2     NOT NULL DEFAULT SYSUTCDATETIME(),
        undone_at          datetime2     NULL
    );
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;   -- any error undoes everything

DECLARE @started datetime2 = SYSUTCDATETIME();

BEGIN TRANSACTION;

IF EXISTS (SELECT 1 FROM dbo.correction_log WHERE undone_at IS NULL)
    THROW 50001, 'A correction is already in place. Undo it first.', 1;

-- Pick the rows and record the old and new values
INSERT INTO dbo.correction_log (overflow_return_id, old_spill_count, new_spill_count)
SELECT TOP (10)
       overflow_return_id,
       spill_count,
       CONVERT(nvarchar(100),
               CONVERT(int, TRY_CONVERT(decimal(10,2), spill_count)) + 5)
FROM dbo.overflow_return
WHERE source_year = 2024
  AND company_name LIKE 'Anglian%'
  AND TRY_CONVERT(decimal(10,2), spill_count) > 0
ORDER BY overflow_return_id;

IF @@ROWCOUNT <> 10
    THROW 50002, 'Expected 10 rows to correct. Nothing was changed.', 1;

-- Apply the correction
UPDATE r
SET spill_count = l.new_spill_count
FROM dbo.overflow_return AS r
INNER JOIN dbo.correction_log AS l
    ON l.overflow_return_id = r.overflow_return_id
WHERE l.undone_at IS NULL;

-- Check that the trigger moved ModifiedDate
IF EXISTS
(
    SELECT 1
    FROM dbo.overflow_return AS r
    INNER JOIN dbo.correction_log AS l
        ON l.overflow_return_id = r.overflow_return_id
    WHERE l.undone_at IS NULL
      AND (r.ModifiedDate IS NULL OR r.ModifiedDate < DATEADD(SECOND, -5, @started))
)
    THROW 50003, 'ModifiedDate did not change. Check the trigger.', 1;

COMMIT TRANSACTION;

SELECT r.overflow_return_id, r.site_name_ea,
       l.old_spill_count, r.spill_count AS new_spill_count, r.ModifiedDate
FROM dbo.overflow_return AS r
INNER JOIN dbo.correction_log AS l
    ON l.overflow_return_id = r.overflow_return_id
WHERE l.undone_at IS NULL
ORDER BY r.overflow_return_id;