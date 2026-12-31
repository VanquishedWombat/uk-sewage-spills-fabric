USE uk_sewage_data;
GO

CREATE TABLE dbo.control_total (
    source_year     smallint      NOT NULL,
    company_name    nvarchar(100) NOT NULL,
    measure         varchar(50)   NOT NULL,
    published_value decimal(18,4) NOT NULL,
    source_file     nvarchar(200) NOT NULL,
    source_row      int           NOT NULL,
    CONSTRAINT PK_control_total PRIMARY KEY (source_year, company_name, measure)
);