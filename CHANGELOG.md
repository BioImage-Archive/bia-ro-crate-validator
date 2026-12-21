## 0.5.0 (2026-12-21)

### BREAKING CHANGE

- File-path character and containment checks are disabled
by default. Pass --check-file-path-characters or check_file_path_characters=True to enable
them. The submission-profile directory-path check is also controlled by
this option.
- File-path character and containment checks are disabled by
default. Pass --check-file-paths or check_file_paths=True to enable them.
The submission-profile directory-path check is also controlled by this option.

### Feat

- **validator**: make file-path checks optional (#28)
- **validator**: make file-path checks optional

### Fix

- applied suggested changes to parameter name and tests

## 0.4.0 (2026-12-02)

### BREAKING CHANGE

- Missing-property failures now use aggregate
OntologyValidationError(ValueError) instead of KeyError. is_valid() no longer
hides unexpected inspection errors and rejects unsupported inspected
constructs rather than treating them as compatible.
- ContextTerm is immutable. Conflicting context definitions,
reserved keyword definitions and unrepresentable parser settings now raise
errors instead of silently changing or discarding their meaning.
- Study.datePublished now validates as datetime.date instead
of arbitrary text. The BIA context maps abstract to DCMI rather than
Schema.org; existing crates using the base mapping must refresh their context.

### Feat

- **models**: add study dates and protocol abstracts (#19)
- **models**: add study dates and protocol abstracts
- **validator**: add the optional `bia-submission-v0` profile on top of base validation, for validating BSS submission metadata and file lists. Base validation remains the default when no profile is selected. (#24)
- **validator**: reject empty file paths and paths containing unsupported characters. The `bia-submission-v0` profile also rejects folder paths in file lists. (#25)

### Fix

- **jsonld**: preserve context semantics (#20)
- **jsonld**: reject lossy prefix definitions and remapping bypasses
- **jsonld**: omit excluded fields from generated contexts
- **linked-data**: report ontology compatibility across model declarations
- **jsonld**: preserve immutable term and context semantics
- **ontology**: clarify inputs and require both Java reports
- **ontology**: complete BIA namespace declarations (#18)
- **ontology**: align namespace with retained ontology terms
- **ontology**: complete BIA namespace declarations
- **models**: use schema.org abstracts without context remapping
- **ontology**: correct vocabulary and literal identifier axioms

### Refactor

- **linked-data**: retain existing ontology declaration validation
- **linked-data**: remove redundant validation bookkeeping
- **bia_ontology.ttl**: Removed unused properties (#22)
- **bia_ontology.ttl**: Removed unused properties

## 0.3.1 (2026-08-24)

### Feat

- **Study**: added fundingStatement field to study model (#9)
- **BIAROCrateMetadata**: Added a function to order to_dict function  (#10)
- **BIAROCrateMetadata**: Added a function to order the dictionary when transforming BIAROCrateMetadata to dict
- **ROCrateModel**: ROCrateModel set to allow extra fields (#12)
- **ROCrateModel**: ROCrateModel set to allow extra fields

### Fix

- **ro-crate-models**: Add RO-Crate CreativeWork to registry
- **study-ro-crate-model**: Updated Study model with fundingStatement field
- **Affiliaton**: Fix typo in Affiliation class name (#11)
- **Affiliaton**: Fix typo in Affiliation class name

### Refactor

- **ro_crate_generator_utils.py**: Remove unused imports (#15)
- **ro_crate_generator_utils.py**: Remove unused imports

## 0.3.0 (2026-06-01)

### Feat

- Updated RO-Crate models to enable round-trip generation of stucturally valid ro-crate-metadata.json documents using the context.

## 0.2.1 (2026-05-22)

- Minor changes to the README

## 0.2.0 (2026-05-21)

### Feat

- Restructure README and pyproject.toml for clarity and completeness
- Update project name and license attribution for clarity
- Implement linked data context and models for BIA ROCrate

### Refactor

- **validation**: move RO-Crate metadata validation and tests in bia-ro-crate (#545)
