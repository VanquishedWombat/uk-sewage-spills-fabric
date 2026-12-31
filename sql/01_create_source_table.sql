USE uk_sewage_data;
GO


CREATE TABLE dbo.overflow_return (
    overflow_return_id            int IDENTITY(1,1) NOT NULL
        CONSTRAINT PK_overflow_return PRIMARY KEY,

    -- Where the row came from
    source_year                   smallint      NOT NULL,
    source_file                   nvarchar(200) NOT NULL,
    source_sheet                  nvarchar(100) NOT NULL,
    source_row                    int           NOT NULL,

    -- Identifiers, site and permit
    unique_id                     nvarchar(500) NULL,
    old_unique_id                 nvarchar(500) NULL,
    company_name                  nvarchar(500) NULL,
    site_name_ea                  nvarchar(500) NULL,
    site_name_company             nvarchar(500) NULL,
    permit_ref_ea                 nvarchar(500) NULL,
    permit_ref_company            nvarchar(500) NULL,
    activity_ref                  nvarchar(500) NULL,
    asset_type                    nvarchar(500) NULL,

    -- Location and receiving water
    outlet_grid_ref               nvarchar(500) NULL,
    waterbody_id                  nvarchar(500) NULL,
    waterbody_name                nvarchar(500) NULL,
    receiving_water               nvarchar(500) NULL,
    shellfish_water               nvarchar(500) NULL,
    bathing_water                 nvarchar(500) NULL,
    treatment_method              nvarchar(500) NULL,

    -- Spills
    spill_duration                nvarchar(500) NULL,
    spill_count                   nvarchar(500) NULL,
    long_term_avg_spills          nvarchar(500) NULL,
    years_of_data                 nvarchar(500) NULL,
    data_start_year               nvarchar(500) NULL,

    -- Monitor operation
    edm_commission_date           nvarchar(500) NULL,
    edm_operational_pct           nvarchar(500) NULL,
    low_operation_reason          nvarchar(4000) NULL,
    low_operation_action          nvarchar(4000) NULL,

    -- High spill frequency
    high_spill_reason             nvarchar(4000) NULL,
    high_spill_reason_single_year nvarchar(4000) NULL,
    high_spill_reason_long_term   nvarchar(4000) NULL,
    high_spill_action             nvarchar(4000) NULL,
    enhancement_position          nvarchar(4000) NULL,
    investigation_activity        nvarchar(4000) NULL,
    improvement_activity          nvarchar(4000) NULL,
    uwwtr_investigation_status    nvarchar(4000) NULL,
    comments                      nvarchar(4000) NULL,

    -- Extra columns from some 2020 files
    permit_ref_national           nvarchar(500) NULL,
    permit_name_national          nvarchar(500) NULL,
    urn                           nvarchar(500) NULL,
    first_reporting_year          nvarchar(500) NULL,
    folio                         nvarchar(500) NULL,
    sun_ote                       nvarchar(500) NULL,
    sun_src                       nvarchar(500) NULL,

    CONSTRAINT UQ_overflow_return_source
        UNIQUE (source_file, source_sheet, source_row)
);