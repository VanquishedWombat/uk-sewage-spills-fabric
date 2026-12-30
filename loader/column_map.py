"""Map every heading used in the annual returns to one standard column name.

Keys are headings after clean() and lower(). Values are the column names in SQL Server.
"""

COLUMN_MAP = {
    # Identifiers
    "unique id": "unique_id",
    "old format unique id - pre-2024 annual return": "old_unique_id",
    "water company name": "company_name",

    # Site and permit
    "site name": "site_name_ea",
    "site name (ea consents database)": "site_name_ea",
    "site name (wasc operational name) [optional]": "site_name_company",
    "site name (wasc operational) [optional]": "site_name_company",

    "permit no.": "permit_ref_ea",
    "ea permit reference (ea consents database)": "permit_ref_ea",
    "wasc supplementary permit ref. [optional]": "permit_ref_company",
    "activity reference (if more than one discharge) on permit": "activity_ref",
    "activity reference on permit (if >1 discharge on permit)": "activity_ref",
    "activity reference on permit": "activity_ref",
    "storm discharge asset type": "asset_type",

    # Location and receiving water
    "outlet discharge ngr (ea consents database)": "outlet_grid_ref",
    "wfd waterbody id (cycle 2) (discharge outlet)": "waterbody_id",
    "wfd waterbody id (cycle 3) (discharge outlet)": "waterbody_id",
    "wfd waterbody catchment name (cycle 2) (discharge outlet)": "waterbody_name",
    "wfd waterbody catchment name (cycle 3) (discharge outlet)": "waterbody_name",
    "receiving water / environment (common name) (ea consents database)": "receiving_water",
    "shellfishery (only populate for storm overflows that have shellfish water edm requirements)": "shellfish_water",
    "shellfish water (only populate for storm overflow with a shellfish water edm requirement)": "shellfish_water",
    "shellfish water(s) (only populate for storm overflow with a shellfish water edm requirement)": "shellfish_water",
    "bathing beach (only populate for storm overflows that have bathing water edm requirements)": "bathing_water",
    "bathing water (only populate for storm overflow with a bathing water edm requirement)": "bathing_water",
    "bathing water(s) (only populate for storm overflow with a bathing water edm requirement)": "bathing_water",
    "treatment method (over & above storm tank settlement / screening)": "treatment_method",
    "treatment method on permit (over & above storm tank settlement / screening)": "treatment_method",

    # Spills
    "total duration (hours) of all spills prior to processing through 12-24 hour counting method": "spill_duration",
    "total duration (hrs) all spills prior to processing through 12-24h count method": "spill_duration",
    "total duration (hh:mm:ss) all spills prior to processing through 12-24h count method": "spill_duration",
    "counted spills using 12-24hr counting method": "spill_count",
    "counted spills using 12-24h count method": "spill_count",
    "long-term average spill count": "long_term_avg_spills",
    "no. full years edm data (years)": "years_of_data",
    "data start - calendar year": "data_start_year",

    # Monitor (EDM) operation
    "initial edm commission date": "edm_commission_date",
    "% of reporting period edm operational": "edm_operational_pct",
    "edm operation - % of reporting period edm operational": "edm_operational_pct",
    "edm operation - reporting % - primary reason <90%": "low_operation_reason",
    "edm operation - reporting percentage - primary reason <90%": "low_operation_reason",
    "edm operation - action taken / planned - status & timeframe": "low_operation_action",

    # High spill frequency
    "high spill frequency - operational review - primary reason": "high_spill_reason",
    "high spill frequency - operational review - single year reason": "high_spill_reason_single_year",
    "high spill frequency - operational review - long-term average reason": "high_spill_reason_long_term",
    "high spill frequency - action taken / planned - status & timeframe": "high_spill_action",
    "high spill frequeny - action taken / planned - status & timeframe": "high_spill_action",
    "high spill frequency - environmental enhancement - planning position (hydraulic capacity)": "enhancement_position",
    "investigation activity for the reporting period": "investigation_activity",
    "improvement activity for the reporting period": "improvement_activity",
    "uwwtr (soaf) investigation status": "uwwtr_investigation_status",

    "comments": "comments",

    # Extra columns found only in some 2020 files, kept to help match 2020 to later years
    "permit no. national database (best match)": "permit_ref_national",
    "permit no. national database full name": "permit_name_national",
    "urn (permit and activity reference)": "urn",
    "source site name": "site_name_ea",
    "first reporting year": "first_reporting_year",
    "folio": "folio",
    "sun ote": "sun_ote",
    "sun src": "sun_src",
}

# Headings to leave out on purpose. Empty for now, as every column is loaded.
# Any heading in neither place should raise an error in the loader.
IGNORED_HEADINGS = set()