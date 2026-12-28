# Changelog

# [0.5.1] - 2026-12-28

- [AISP-1673] Update existing registry objects when the API returns 409. Earlier versions fail to publish or unpublish objects that already exist once the API returns 409 for them, so upgrade before then (#186)
- feat: purge the stored data of unpublished attribute group versions (#184)

# [0.5.0] - 2026-12-08

- Support formula attributes on attribute groups (#180)
- [AISP-1876] Return the predictive attribute score tier (#179)

# [0.4.13] - 2026-11-17

- Export public names via `__all__`, so type checkers no longer report `reportPrivateImportUsage` for names imported from `snowplow_signals` (#177)

# [0.4.12] - 2026-11-17

- [AISP-1831] Expose `Service.access_mode`, so a service can be made public and read without an API token; regenerate models from the latest API spec (#172)
- Use absolute URLs in README so the logo and license link render on PyPI (#171)

# [0.4.11] - 2026-10-30

- [AISP-1583] Add predictive attributes (#165)
- Support snowplow_id (#168)

# [0.4.10] - 2026-10-25

- Better typing: mutable-default fix, py.typed, ignore cleanup + mypy CI gate (#154)
- Improve project branding: PyPI summary, README logo, badges, docs link + license footer (#155)

# [0.4.9] - 2026-09-17

- Add support for calculated properties and fix event property selection in event logs (#149)

# [0.4.8] - 2026-08-27

- [AISP-1557] Add time_since aggregations (#147)

# [0.4.7] - 2026-08-10

- [AISP-1401/1402] Add dataset builder functionality (#131)
- Allow `AttributeGroupResponse` in dataset builder (#143)
- Allow snowflake execution (#144)
- Add date part updates (#145)

# [0.4.6] - 2026-07-27

- [AISP-1554] Regenerate models with per-attribute ttl override (#137)

# [0.4.5] - 2026-07-21

- Integrate event logs (agentic contexts) (#129)
- [AISP-1520] Add timestamp value type to generated models (#133)

# [0.4.4] - 2026-06-30

- Batch Engine model updates (#126)
- Add prehook to avoid snowflake timezone errors (#122)

# [0.4.3] - 2026-01-27

- Add support for new attribute aggregation types (category count, most and least frequent, approximate count distinct) and new filtering operators (is null and is not null)
- Disable BigQuery dbt cleanup

# [0.4.2] - 2025-12-01

- [AISP-828] Deprecate attribute key `key` (#113)
- [AISP-620] Add Databricks support for batch engine (#114)
- [AISP-769] Allow processing versionless events in the Batch Engine (#116)
- [AISP-917] Allow for event/entity based attribute key properties (#118)

# [0.4.1] - 2025-10-22

- [AISP-768] Update contributing with release process (#110)
- Lower minimum version for the pydantic dependency to 2.10.6 instead of 2.11.4 (#111)

# [0.4.0] - 2025-09-30

- [AISP-824] Add required HTTPX timeout for stream request
- Fix/min max batch engine (#107)
- Fix AttributeGroup.get_attributes() to also consider the fields when constructing a request to retrieve attribute values (#104)
- Update BatchSource.database regex pattern in accordance with the API changes (#106)
- [AISP-749] Fix duplicate columns (#105)
- Rename Snowplow Signals SDK to Snowplow Signals Python SDK in readme

# [0.3.3] - 2025-09-19

### Changed

- [AISP-716] Add support for sandbox auth mode (#102)

# [0.3.2] - 2025-09-17

### Changed

- [AISP-763] Remove tags and make Service.attribute_groups required (#100)

# [0.3.1] - 2025-09-09

### Changed

- [AISP-709] Timestamp changes (#98)
- Fix missing renaming for view to attribute group and entity to attribute key (#97)
- [AISP-733] Fix request to the /engines/publish endpoint after updating batch source to contain the attribute group that should be published (#96)

# [0.3.0] - 2025-09-08

### Changed

- [AISP-643] Rename Signals concepts (#94)

# [0.2.0] - 2025-09-01

### Changed

- Update models according to API 0.7 changes and add unpublish() and delete() functions (#90)
- [AISP-583] Interventions pub/sub support (#91)

# [0.1.5] - 2025-08-18

### Changed

- [AISP-685] Add PageView PagePing StructuredEvent wrappers.
- [AISP-684] Allow property wrappers for the property attribute on Attribute class.
- Fix root package export for AtomicProperty, EventProperty and EntityProperty.

# [0.1.4] - 2025-08-11

### Changed

- [AISP-571] Add new StreamView, BatchView and BatchDerivedView classes
- [AISP-532] Criterion new property classes and operator API
- [AISP-555] Typed test arguments
- [AISP-665] Add SDK version on headers
- [AISP-489] Add BigQuery autogen

## [0.1.3] - 2025-07-14

### Changed

- [AISP-566] Fix None attributes sent on API
- [AISP-566] Fix None attributes sent on API
- Remove prompts for now
- Run formatting on batch autogen files
- [AISP-396] Update function to retrieve attribute values

## [0.1.2] - 2025-06-26

### Changed

- [AISP-307] Allow custom entities
- [AISP-437] Use snowplow file (#62)
- [AISP-362] Interventions management in SDK (#64)
- [AISP-441] Filter batch views (#66)
- [AISP-525] Fix datamodel-codegen to work properly with python linters (#69)

## [0.1.1] - 2025-05-23

### Changed

- Fix entity name references in the retrieve attributes request

## [0.1.0] - 2025-05-23

### Changed

- [AISP-435] Slash API URL
- [AISP-348] Make owner required in views (#56)
- [AISP-310] Rename user and session entity to domain_userid and domain_sessionid and add user_id and network_userid (#57)
- Small fixes in the types (#60)

## [0.0.7] - 2025-05-14

### Changed

- Add unit testing for dbt transformations
- Address feedback from internal testing
- Add missing import
- Fix batch source timestamp columns
- Fix Service creation with multiple views (#58)

## [0.0.6] - 2025-04-25

### Changed

- Update models based on API version 0.2.5

## [0.0.5] - 2025-04-23

### Added

- Batch Engine with CLI support

## [0.0.4] - 2025-04-15

### Changed

- Updated README.md to reflect the current project status

## [0.0.3] - 2025-04-15

### Added

- Initial release of Snowplow Signals SDK

### Dependencies

- Python 3.11+ support
