USE uk_sewage_data;
GO

ALTER TABLE dbo.overflow_return
    ADD ModifiedDate datetime2(3) NOT NULL
        CONSTRAINT DF_overflow_return_ModifiedDate DEFAULT SYSUTCDATETIME();
GO

CREATE TRIGGER dbo.trg_overflow_return_modified
ON dbo.overflow_return
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE r
    SET ModifiedDate = SYSUTCDATETIME()
    FROM dbo.overflow_return AS r
    JOIN inserted AS i
        ON i.overflow_return_id = r.overflow_return_id;
END;
GO