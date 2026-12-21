# BIA submission profile v0

**Profile identifier:** `bia-submission-v0`

This profile describes the RO-Crate metadata and file list for a BioImage Archive (BIA) submission. Base validation always runs; this optional profile adds submission-specific checks after successful parsing. Without a profile, only base validation is applied.

This document describes the current implementation and the agreed v0 choices. The [BIA data models](../../src/bia_ro_crate/models/ro_crate_models.py) define the representations of individual properties, and the [profile implementation](../../src/bia_ro_crate/validator/profiles/bia_submission_v0.py) defines the additional checks.

## Validate a submission

```shell
bia-ro-crate validate /path/to/submission --profile bia-submission-v0
bia-ro-crate validate /path/to/submission --profile bia-submission-v0 --report-json
```

In Python:

```python
from pathlib import Path
from bia_ro_crate.validator import bia_roc_validation

report = bia_roc_validation(
    Path("/path/to/submission"),
    validation_mode="report",
    profile="bia-submission-v0",
)
```

Required violations are reported as errors. Missing recommended properties are reported as warnings. The existing validation summary and report structure are used for base and profile validation. Profile-specific checks run after successful parsing; when parsing fails, the parser's findings are reported first. In the existing JSON report mode, inspect `highest_error_level` and `issues` for the outcome; the CLI retains its existing report-mode exit behaviour.

## Submission structure

A submission contains `ro-crate-metadata.json` and a TSV file named `file_list.tsv`. The metadata must describe exactly one BIA study and one BIA file list, and at least one BIA dataset apart from the study and file list. The study is the root dataset of the RO-Crate, and its `hasPart` directly references the file list and every BIA dataset.

The file list entity has `@id` `file_list.tsv` and includes the types `File`, `bia:FileList`, and `csvw:Table`. It refers to a `csvw:Schema` whose `csvw:Column` entities define the file-list columns.

Base checks apply, including the RO-Crate 1.1 checks, JSON-LD context and reference validation, model validation, and file-list reference checks. A referenced object that is required to be a particular BIA type must exist in the metadata and have an appropriate type.

Datasets, specimen imaging preparation protocols, image acquisition protocols, annotation methods and signal channels can use relative IRIs or URLs as `@id` values. Blank-node identifiers such as `_:dataset-1` are not accepted for those entities by this profile. Other entities retain the identifier rules of the existing models.

In the tables below, **required** and **recommended** refer to the corresponding checks when an entity of that type is present. Unless specified otherwise, optional properties follow the existing models. References are represented by objects such as `{"@id": "#sample-1"}`; reference collections use the forms supported by the relevant model.

## Study

The single study has `@id` `./` and includes the types `Dataset` and `bia:Study`.

| Property | Requirement | Details |
| --- | --- | --- |
| `name` | Required by the existing model | Study title. |
| `description` | Required by the existing model | Description of the study. |
| `license` | Required | Exactly `https://creativecommons.org/publicdomain/zero/1.0/` or `https://creativecommons.org/licenses/by/4.0/`. |
| `datePublished` | Required by the existing model | Uses the existing model's date validation; v0 adds no placeholder rule. |
| `accessionId` | Required by the existing model | Uses the existing model's string validation; v0 adds no placeholder or non-empty constraint. |
| `hasPart` | Required | Directly references every BIA dataset and the file list. |
| `author` | Required by the existing model | At least one object reference. |
| `relatedPublication` | Optional | Publication references. |
| `acknowledgement`, `keywords`, `funding`, `seeAlso` | Optional | Describe acknowledgements, keywords, funding and related resources. |
| `doi` | Optional | A non-null value does not receive an additional v0 warning or error. |

## Datasets

Each dataset includes the types `Dataset` and `bia:Dataset`, has a non-blank-node `@id`, and has a `name`. Its `description` is optional.

At least one dataset in the submission must provide either:

1. An `associatedAnnotationMethod` reference; or
2. All three references: `associatedBiologicalEntity`, `associatedSpecimenImagingPreparationProtocol`, and `associatedImageAcquisitionProtocol`.

Both options may be provided. There can be more than one such dataset. There can also be additional datasets referencing an `associatedProtocol` instead if the other options are not appropriate (e.g. cryo-ET tomograms). The references must point respectively to `bia:AnnotationMethod`, `bia:BioSample`, `bia:SpecimenImagingPreparationProtocol`, and `bia:ImageAcquisitionProtocol` entities in the metadata. Empty collections do not satisfy a required association.

Every dataset must be referenced by at least one row in the file list. A dataset with an `associatedImageAcquisitionProtocol` must have at least one row **in that dataset** whose type is `http://bia/Image`.

## Other metadata entities

All entities must meet their existing model requirements, including an `@id` and the relevant BIA type. The following table summarizes the submission-specific property checks.

| Entity and type | Required properties | Recommended properties |
| --- | --- | --- |
| Publication, `bia:Publication` | `name` | `doi`, `pubmedId`, `authorNames` |
| Contributor, `bia:Contributor` | `name` in the existing model; also type `Person` or `Organization` | `memberOf` for a person |
| Biosample, `bia:BioSample` | `name`, `description`, `organismClassification` | `experimentalVariableDescription`, `extrinsicVariableDescription`, `intrinsicVariableDescription`, `growthProtocol` |
| Taxon, `bia:Taxon` | `scientificName` | — |
| Specimen imaging preparation protocol, `bia:SpecimenImagingPreparationProtocol` | `name`, `description` | `signalChannelInformation` |
| Signal channel, `bia:SignalChannel` | — | `channelBiologicalEntity`, `signalContrastMechanismDescription`, `channelContentDescription` |
| Image acquisition protocol, `bia:ImageAcquisitionProtocol` | `name`, `description`, `imagingInstrumentDescription`, `imagingMethodName`, `fbbiId` | — |
| Annotation method, `bia:AnnotationMethod` | `name`, `description`, `methodType` | `annotationCriteria`, `annotationCoverage`, `annotationSourceIndicator` |

The model uses `pubmedId` for a publication. `methodType`, `imagingMethodName` and `fbbiId` are lists of strings. The current profile validation doesn't do URL-format check for `fbbiId` yet. Please use NCBI taxon for `bia:Taxon` even though the current restrictions to NCBI identifier formats hasn't been implemented in the profile validation yet.

`organismClassification` references `bia:Taxon` entities. `signalChannelInformation` references `bia:SignalChannel` entities. When supplied, `growthProtocol` references a generic `bia:Protocol`; annotation, image acquisition and specimen preparation protocols are not accepted for this property. Contributor `memberOf` references an organization or `bia:Affiliation` entity.

## File list

`file_list.tsv` is tab-separated. Its first column can have any name but must have property URL `http://bia/filePath`. It must also contain `dataset` and `type` columns. Every column in the TSV, including additional columns, must have a `csvw:Column` definition linked through the file list's table schema.

| Column | Required `propertyUrl` in its column definition | Purpose |
| --- | --- | --- |
| First column (any name) | `http://bia/filePath` | Relative path or filename of the listed file. |
| `dataset` | `http://schema.org/isPartOf` | Reference to a BIA dataset in the RO-Crate metadata. |
| `type` | `http://www.w3.org/1999/02/22-rdf-syntax-ns#type` | Type of the listed file. |

The profile does not impose an allow-list on `type` values. Please use `http://bia/Image` for images and images that are annotations such as segmentation masks, `http://bia/AnnotationData` for annotation files that are not images, and `http://bia/File` for other type of files.

Base checks include uniqueness of file paths and validation of recognized references to metadata entities and other file-list rows. They check dataset references that are supplied; the additional v0 check ensures that each dataset is represented by at least one row.

Optional file-path checks can be enabled with `--check-file-path-characters` or the Python API's `check_file_path_characters=True`. They check characters and containment and, for this profile, reject directory paths ending in `/`. They do not check files on disk or resolve symlinks.

File-list columns must not use `associatedImageAcquisitionProtocol`, `associatedAnnotationMethod` or `associatedSubject`; specify those associations on the dataset instead. When a row supplies an `associatedBiologicalEntity`, `associatedImagingPreparationProtocol`, `associatedProtocol` or `associatedCreationProcess` value, its dataset must also reference that value. Source images are excluded from this dataset-membership check and are validated separately below.

For `associatedBiologicalEntity` and `associatedImagingPreparationProtocol`, if the column is present and a row's dataset has that association, the row must have a non-empty value. These checks use the columns' `propertyUrl`, irrespective of their names. A present file-list column will override the dataset value, including when a cell is empty.

### Source images and labels

If any dataset references an annotation method, the file list must have a column whose definition has `propertyUrl` `http://bia/associatedSourceImage`. The column name is not restricted.

Image Annotation files (e.g. segmentations, point annotations, ROIs) should be linked to their source image using the the source-image column which should list the path of the image that the annotation is made using. The values in the column are either: paths to source images, labels of the source images, or a square-bracket enclosed, comma separated, list of these, if there is more than one value. 
When a source-image value is supplied, the inherited reference check resolves it against file paths or labels in the file list. A missing target, or a target whose type is not `http://bia/Image`, is an error. 

If multiple files together represent a single image or should be converted into a single OME-Zarr object, the filelist must contain a label column. Label is a column with `propertyUrl` `http://schema.org/name`. Files belonging to the same image share a label. Labels must be unique within a dataset and must not be reused across datasets. 

## Scope and deferred checks

- The file list is intended to describe the files in the submission. This validator does **not** compare the list with files on disk; that comparison is performed by another component.
- `methodType` is required, but its controlled-vocabulary membership is not yet checked. `annotationSourceIndicator` is recommended, but its vocabulary membership is not yet checked. The vocabulary values will be added when available.
- The conditional recommendation for a signal-channel `identifier` in multi-channel images is deferred.
- This profile does not add a check that images are represented only in the file list, nor does it infer which annotation rows should contain a source-image value.

## Versioning

`bia-submission-v0` names this set of submission checks. Base validation is always applied, and no profile is selected by default. Future submission requirements can be introduced under a new versioned profile identifier.
