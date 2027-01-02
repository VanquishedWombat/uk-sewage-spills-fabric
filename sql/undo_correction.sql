-- Puts back the values changed by simulate_correction.sql.
-- The undo is also an update, so the next incremental load picks it up.

USE uk_sewage_data;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRANSACTION;

UPDATE r
SET spill_count = l.old_spill_count
FROM dbo.overflow_return AS r
INNER JOIN dbo.correction_log AS l
    ON l.overflow_return_id = r.overflow_return_id
WHERE l.undone_at IS NULL;

IF @@ROWCOUNT = 0
    THROW 50004, 'There is no correction to undo.', 1;

UPDATE dbo.correction_log
SET undone_at = SYSUTCDATETIME()
WHERE undone_at IS NULL;

COMMIT TRANSACTION;